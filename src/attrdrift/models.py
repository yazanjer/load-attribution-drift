"""Forecasting models and their feature attributions.

LightGBM  : tabular features (data.TAB_FEATURES); attributions = TreeSHAP (pred_contrib), Eq. (2).
TCN       : 168-h load window + exogenous vector; attributions = Integrated Gradients, Eq. (3).
NBEATSx   : N-BEATS generic blocks with exogenous input (Oreshkin et al. 2020; Olivares et al. 2023);
            attributions = Integrated Gradients.
For the sequence models the 168 window attributions are summed into 7 day groups (D-1 .. D-7), so
that every model has a low-dimensional attribution vector (data.EXOG_FEATURES + 7 lag-day groups).
Targets are standardised with training-period statistics; attributions are in standardised units.
"""
from __future__ import annotations

import numpy as np

from .data import EXOG_FEATURES, SEQ_LEN, TAB_FEATURES


def attr_names(model: str):
    if model == "lgbm":
        return list(TAB_FEATURES)
    return list(EXOG_FEATURES) + [f"load_day-{k}" for k in range(1, 8)]


# ----------------------------------------------------------------------------- LightGBM
class LGBM:
    name = "lgbm"

    def __init__(self, seed):
        self.seed = seed

    def fit(self, Xtr, ytr, Xva, yva, **_):
        import lightgbm as lgb
        self.m = lgb.LGBMRegressor(n_estimators=2000, learning_rate=0.03, num_leaves=63, min_child_samples=40,
                                   subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=1.0,
                                   random_state=self.seed, n_jobs=int(__import__("os").environ.get("NTHREADS", 4)),
                                   verbose=-1)
        self.m.fit(Xtr, ytr, eval_set=[(Xva, yva)],
                   callbacks=[lgb.early_stopping(100, verbose=False)])
        return self

    def predict(self, X, **_):
        return self.m.predict(X)

    def attribute(self, X, **_):
        c = self.m.predict(X, pred_contrib=True)
        return c[:, :-1]


# ----------------------------------------------------------------------------- torch models
def _torch():
    import torch
    return torch


class _SeqModelBase:
    """Shared fit / predict / Integrated Gradients for the two sequence models."""

    epochs = int(__import__("os").environ.get("EPOCHS", 40))
    lr = 1e-3
    batch = 256

    def __init__(self, seed):
        self.seed = seed

    def _net(self, n_exog):
        raise NotImplementedError

    def fit(self, Str, Etr, ytr, Sva, Eva, yva):
        torch = _torch()
        torch.manual_seed(self.seed)
        np.random.seed(self.seed)
        self.net = self._net(Etr.shape[1])
        opt = torch.optim.AdamW(self.net.parameters(), lr=self.lr, weight_decay=1e-4)
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, self.epochs)
        St, Et, yt = (torch.tensor(a, dtype=torch.float32) for a in (Str, Etr, ytr))
        Sv, Ev, yv = (torch.tensor(a, dtype=torch.float32) for a in (Sva, Eva, yva))
        g = torch.Generator().manual_seed(self.seed)
        best, best_state, bad = np.inf, None, 0
        for ep in range(self.epochs):
            self.net.train()
            perm = torch.randperm(len(yt), generator=g)
            for i in range(0, len(perm), self.batch):
                b = perm[i:i + self.batch]
                opt.zero_grad()
                loss = torch.nn.functional.mse_loss(self.net(St[b], Et[b]), yt[b])
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.net.parameters(), 1.0)
                opt.step()
            sched.step()
            self.net.eval()
            with torch.no_grad():
                v = torch.nn.functional.mse_loss(self.net(Sv, Ev), yv).item()
            if v < best - 1e-5:
                best, bad = v, 0
                best_state = {k: t.clone() for k, t in self.net.state_dict().items()}
            else:
                bad += 1
                if bad >= 8:
                    break
        self.net.load_state_dict(best_state)
        self.net.eval()
        self.best_val = best
        return self

    def predict(self, S, E):
        torch = _torch()
        out = []
        with torch.no_grad():
            for i in range(0, len(S), 4096):
                out.append(self.net(torch.tensor(S[i:i + 4096], dtype=torch.float32),
                                    torch.tensor(E[i:i + 4096], dtype=torch.float32)).numpy())
        return np.concatenate(out) if out else np.zeros(0)

    def attribute(self, S, E, steps=32, batch=512):
        """Integrated Gradients with an all-zero (training-mean) baseline, Riemann midpoint rule.
        Returns [exog attributions | 7 day-group sums of the window attributions]."""
        torch = _torch()
        alphas = (torch.arange(steps, dtype=torch.float32) + 0.5) / steps
        res = []
        for i in range(0, len(S), batch):
            s = torch.tensor(S[i:i + batch], dtype=torch.float32)
            e = torch.tensor(E[i:i + batch], dtype=torch.float32)
            gs, ge = torch.zeros_like(s), torch.zeros_like(e)
            for a in alphas:
                si, ei = (a * s).requires_grad_(True), (a * e).requires_grad_(True)
                out = self.net(si, ei).sum()
                g1, g2 = torch.autograd.grad(out, [si, ei])
                gs += g1
                ge += g2
            a_s = (s * gs / steps).numpy()
            a_e = (e * ge / steps).numpy()
            days = a_s.reshape(len(a_s), 7, 24)[:, ::-1, :].sum(axis=2)  # day D-1 first
            res.append(np.concatenate([a_e, days], axis=1))
        return np.concatenate(res)


class TCN(_SeqModelBase):
    name = "tcn"

    def _net(self, n_exog):
        torch = _torch()
        nn = torch.nn

        class Block(nn.Module):
            def __init__(self, c_in, c, d):
                super().__init__()
                self.c1 = nn.Conv1d(c_in, c, 3, dilation=d, padding=2 * d)
                self.c2 = nn.Conv1d(c, c, 3, dilation=d, padding=2 * d)
                self.res = nn.Conv1d(c_in, c, 1) if c_in != c else nn.Identity()
                self.d = d

            def forward(self, x):
                L = x.shape[-1]
                h = torch.relu(self.c1(x)[..., :L])
                h = torch.relu(self.c2(h)[..., :L])
                return torch.relu(h + self.res(x))

        class Net(nn.Module):
            def __init__(self):
                super().__init__()
                ch = 32
                self.blocks = nn.Sequential(*[Block(1 if i == 0 else ch, ch, 2 ** i) for i in range(6)])
                self.head = nn.Sequential(nn.Linear(ch * 2 + n_exog, 128), nn.ReLU(), nn.Linear(128, 64),
                                          nn.ReLU(), nn.Linear(64, 1))

            def forward(self, s, e):
                h = self.blocks(s.unsqueeze(1))
                z = torch.cat([h[..., -1], h.mean(-1), e], dim=1)
                return self.head(z).squeeze(-1)

        return Net()


class NBEATSx(_SeqModelBase):
    name = "nbeatsx"

    def _net(self, n_exog):
        torch = _torch()
        nn = torch.nn

        class Block(nn.Module):
            def __init__(self, width=256):
                super().__init__()
                self.fc = nn.Sequential(nn.Linear(SEQ_LEN + n_exog, width), nn.ReLU(), nn.Linear(width, width),
                                        nn.ReLU(), nn.Linear(width, width), nn.ReLU(), nn.Linear(width, width),
                                        nn.ReLU())
                self.back = nn.Linear(width, SEQ_LEN)
                self.fore = nn.Linear(width, 1)

            def forward(self, x, e):
                h = self.fc(torch.cat([x, e], dim=1))
                return self.back(h), self.fore(h).squeeze(-1)

        class Net(nn.Module):
            def __init__(self):
                super().__init__()
                self.blocks = nn.ModuleList([Block() for _ in range(4)])

            def forward(self, s, e):
                res, f = s, 0.0
                for b in self.blocks:
                    bc, fc = b(res, e)
                    res = res - bc
                    f = f + fc
                return f

        return Net()


MODELS = {"lgbm": LGBM, "tcn": TCN, "nbeatsx": NBEATSx}
