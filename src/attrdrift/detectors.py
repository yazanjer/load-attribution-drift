"""Label-free drift scores computed on a trailing window W of deployment samples against a reference
sample R (Eqs. (4)-(10) of the paper).

Input drift      : PSI (mean over features), KS (mean KS statistic over features), MMD (RBF kernel).
Prediction drift : PD-W, the 1-Wasserstein distance between prediction distributions / reference SD.
Attribution drift: AD-W (proposed), AD-rank, AD-prof.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import spearmanr

EPS = 1e-4


def _w1(a, b):
    """Exact 1-Wasserstein distance between two 1-D empirical distributions."""
    a, b = np.sort(a), np.sort(b)
    allv = np.sort(np.concatenate([a, b]))
    d = np.diff(allv)
    ca = np.searchsorted(a, allv[:-1], side="right") / len(a)
    cb = np.searchsorted(b, allv[:-1], side="right") / len(b)
    return float(np.sum(np.abs(ca - cb) * d))


def _ks(a, b):
    a, b = np.sort(a), np.sort(b)
    allv = np.concatenate([a, b])
    ca = np.searchsorted(a, allv, side="right") / len(a)
    cb = np.searchsorted(b, allv, side="right") / len(b)
    return float(np.max(np.abs(ca - cb)))


def psi(W, R):
    vals = []
    for j in range(R.shape[1]):
        edges = np.unique(np.quantile(R[:, j], np.linspace(0, 1, 11)[1:-1]))
        r = np.bincount(np.searchsorted(edges, R[:, j], side="right"), minlength=len(edges) + 1) / len(R)
        w = np.bincount(np.searchsorted(edges, W[:, j], side="right"), minlength=len(edges) + 1) / len(W)
        r, w = r + EPS, w + EPS
        vals.append(np.sum((w - r) * np.log(w / r)))
    return float(np.mean(vals))


def ks(W, R):
    return float(np.mean([_ks(W[:, j], R[:, j]) for j in range(R.shape[1])]))


def mmd(Wz, Rz, gamma):
    """Biased squared MMD with RBF kernel k(x,y)=exp(-gamma ||x-y||^2) on standardised inputs."""
    def k(A, B):
        d = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2 * A @ B.T
        return np.exp(-gamma * np.clip(d, 0, None))
    return float(k(Wz, Wz).mean() + k(Rz, Rz).mean() - 2 * k(Wz, Rz).mean())


def median_gamma(Rz, rng, n=500):
    s = Rz[rng.choice(len(Rz), min(n, len(Rz)), replace=False)]
    d = ((s[:, None, :] - s[None, :, :]) ** 2).sum(-1)
    med = np.median(d[np.triu_indices(len(s), 1)])
    return 1.0 / max(med, 1e-8)


def pred_drift(pw, pr):
    return _w1(pw, pr) / (np.std(pr) + 1e-8)


def ad_w(Aw, Ar):
    num = sum(_w1(Aw[:, j], Ar[:, j]) for j in range(Ar.shape[1]))
    return float(num / (np.abs(Ar).mean(0).sum() + 1e-12))


def ad_rank(Aw, Ar):
    rho = spearmanr(np.abs(Aw).mean(0), np.abs(Ar).mean(0)).correlation
    return float(1.0 - (rho if np.isfinite(rho) else 0.0))


def ad_prof(Aw, Ar):
    p = np.abs(Aw).mean(0)
    q = np.abs(Ar).mean(0)
    return float(0.5 * np.abs(p / p.sum() - q / q.sum()).sum())


DETECTORS = ["PSI", "KS", "MMD", "PD-W", "AD-W", "AD-rank", "AD-prof"]
FAMILY = {"PSI": "input", "KS": "input", "MMD": "input", "PD-W": "prediction",
          "AD-W": "attribution", "AD-rank": "attribution", "AD-prof": "attribution"}


def window_scores(Xw, Xr, Zw, Zr, gamma, pw, pr, Aw, Ar):
    return {"PSI": psi(Xw, Xr), "KS": ks(Xw, Xr), "MMD": mmd(Zw, Zr, gamma), "PD-W": pred_drift(pw, pr),
            "AD-W": ad_w(Aw, Ar), "AD-rank": ad_rank(Aw, Ar), "AD-prof": ad_prof(Aw, Ar)}


# ----------------------------------------------------------------------------- fast path with cached reference


def _w1_sorted(w, r_sorted):
    """Exact (to O(1/m)) 1-Wasserstein distance between window samples w (n x d or n) and a pre-sorted
    reference (m x d or m): integral of |Q_w(u) - Q_r(u)| evaluated at the m reference midpoints."""
    m, n = r_sorted.shape[0], w.shape[0]
    ws = np.sort(w, axis=0)
    idx = np.minimum(((np.arange(m) + 0.5) / m * n).astype(int), n - 1)
    return np.mean(np.abs(ws[idx] - r_sorted), axis=0)


class RefStats:
    """Pre-computed statistics of one reference set, reused for every window scored against it.
    All statistics equal the direct definitions of Eqs. (4)-(10)."""

    def __init__(self, X, Z, pred, A, sub, gamma):
        self.Xs = np.sort(X, axis=0)
        self.n = len(X)
        self.edges, self.rshare = [], []
        for j in range(X.shape[1]):
            e = np.unique(np.quantile(X[:, j], np.linspace(0, 1, 11)[1:-1]))
            self.edges.append(e)
            self.rshare.append(np.bincount(np.searchsorted(e, X[:, j], side="right"), minlength=len(e) + 1) / len(X) + EPS)
        self.Zs = Z[sub]
        self.gamma = gamma
        self.kRR = _kmean(self.Zs, self.Zs, gamma)
        self.ps = np.sort(pred)
        self.sdpred = float(np.std(pred)) + 1e-8
        self.As = np.sort(A, axis=0)
        self.Imean = np.abs(A).mean(0)


def _kmean(A, B, gamma):
    d = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2 * A @ B.T
    return float(np.exp(-gamma * np.clip(d, 0, None)).mean())


def fast_scores(Xw, Zw, pw, Aw, R: RefStats):
    d = Xw.shape[1]
    psis, kss = [], []
    n = len(Xw)
    for j in range(d):
        w = np.bincount(np.searchsorted(R.edges[j], Xw[:, j], side="right"), minlength=len(R.edges[j]) + 1) / n + EPS
        psis.append(np.sum((w - R.rshare[j]) * np.log(w / R.rshare[j])))
        xs = np.sort(Xw[:, j])
        fr_r = np.searchsorted(R.Xs[:, j], xs, side="right") / R.n
        fr_l = np.searchsorted(R.Xs[:, j], xs, side="left") / R.n
        fw_r = np.searchsorted(xs, xs, side="right") / n
        fw_l = np.searchsorted(xs, xs, side="left") / n
        kss.append(max(np.max(np.abs(fw_r - fr_r)), np.max(np.abs(fw_l - fr_l))))
    mmd2 = _kmean(Zw, Zw, R.gamma) + R.kRR - 2 * _kmean(Zw, R.Zs, R.gamma)
    pdw = float(_w1_sorted(pw, R.ps) / R.sdpred)
    adw = float(_w1_sorted(Aw, R.As).sum() / (R.Imean.sum() + 1e-12))
    Iw = np.abs(Aw).mean(0)
    rho = spearmanr(Iw, R.Imean).correlation
    adr = float(1.0 - (rho if np.isfinite(rho) else 0.0))
    adp = float(0.5 * np.abs(Iw / Iw.sum() - R.Imean / R.Imean.sum()).sum())
    return {"PSI": float(np.mean(psis)), "KS": float(np.mean(kss)), "MMD": float(mmd2), "PD-W": pdw,
            "AD-W": adw, "AD-rank": adr, "AD-prof": adp}
