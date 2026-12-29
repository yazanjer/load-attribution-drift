"""Early-warning evaluation of daily drift scores against realised forecast error (Eqs. (11)-(15)).

E7(t)  = mean daily MAPE over days t-6..t (realised, backward-looking);
F7(t)  = mean daily MAPE over days t+1..t+7 (future);
tau    = 95th percentile of E7 over the reference year 2018;
Y(t)   = 1[F7(t) > tau]   (degradation within the next week);
alarm  = score(t) > q99 of the score over the reference year.
Events: runs of >= 3 consecutive deployment days with E7 > tau, preceded by >= 7 calm days.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from scipy.stats import spearmanr

from .data import LOCKDOWN
from .detectors import DETECTORS

SCHEMES = ["global", "seasonal"]
H = 7
LOOK = 14


def _events(e7, tau, start):
    above = (e7 > tau).values
    dates = e7.index
    ev, i = [], 0
    while i < len(above):
        if above[i] and dates[i] >= start:
            j = i
            while j + 1 < len(above) and above[j + 1]:
                j += 1
            calm = i >= 7 and not above[max(0, i - 7):i].any()
            if j - i + 1 >= 3 and calm:
                ev.append((dates[i], dates[j]))
            i = j + 1
        else:
            i += 1
    return ev


def evaluate_unit(daily: pd.DataFrame, country: str) -> dict:
    d = daily.sort_index().copy()
    d["E7"] = d["mape"].rolling("7D", min_periods=5).mean()
    fut = d["mape"][::-1].rolling(7, min_periods=5).mean()[::-1].shift(-1)
    d["F7"] = fut
    ref = d.loc[:"2018-12-31"]
    dep = d.loc["2019-01-08":]
    tau = float(np.nanquantile(ref["E7"].loc["2018-01-07":], 0.95))
    res = {"tau": tau, "thresholds": {}, "auroc": {}, "auroc_onset": {}, "auroc_nocovid": {}, "spearman": {},
           "far30": {},
           "events": [], "covid": {}}
    y = (dep["F7"] > tau)
    valid = dep["F7"].notna()
    onset_mask = valid & (dep["E7"] <= tau)
    res["prevalence"] = float(y[valid].mean())
    evs = _events(d["E7"], tau, pd.Timestamp("2019-01-08"))
    near = pd.Series(False, index=dep.index)
    for s, e in evs:
        near |= (dep.index >= s - pd.Timedelta(days=LOOK)) & (dep.index <= e)
    calm = ~near & ~(dep["E7"] > tau)
    for sch in SCHEMES:
        for k in DETECTORS:
            c = f"{k}|{sch}"
            thr = float(np.nanquantile(ref[c], 0.99))
            res["thresholds"][c] = thr
            sc = dep[c]
            m = valid & sc.notna()
            yy = y[m]
            res["auroc"][c] = float(roc_auc_score(yy, sc[m])) if 0 < yy.mean() < 1 else None
            mo = onset_mask & sc.notna()
            yo = y[mo]
            res["auroc_onset"][c] = float(roc_auc_score(yo, sc[mo])) if 0 < yo.mean() < 1 else None
            mn = m & (dep.index < pd.Timestamp("2020-02-01"))
            yn = y[mn]
            res["auroc_nocovid"][c] = float(roc_auc_score(yn, sc[mn])) if 0 < yn.mean() < 1 else None
            res["spearman"][c] = float(spearmanr(sc[m], dep["F7"][m]).correlation)
            alarms = sc > thr
            res["far30"][c] = float(alarms[calm].mean() * 30) if calm.sum() else None
    for s, e in evs:
        rec = {"onset": str(s.date()), "end": str(e.date()), "peak_E7": float(d["E7"].loc[s:e].max()),
               "covid": bool(pd.Timestamp("2020-02-20") <= s <= pd.Timestamp("2020-05-31"))}
        for sch in SCHEMES:
            for k in DETECTORS:
                c = f"{k}|{sch}"
                win = d[c].loc[s - pd.Timedelta(days=LOOK): s + pd.Timedelta(days=LOOK)]
                al = win[win > res["thresholds"][c]]
                rec[f"lead|{c}"] = float((s - al.index[0]).days) if len(al) else None
        res["events"].append(rec)
    # COVID-19: first alarm day relative to the lockdown date, and error onset
    ld = pd.Timestamp(LOCKDOWN[country])
    cv = d.loc["2020-02-01":"2020-06-30"]
    on = cv.index[(cv["E7"] > tau).values]
    res["covid"]["lockdown"] = str(ld.date())
    res["covid"]["error_onset"] = str(on[0].date()) if len(on) else None
    res["covid"]["peak_E7"] = float(cv["E7"].max())
    for sch in SCHEMES:
        for k in DETECTORS:
            c = f"{k}|{sch}"
            al = cv.index[(cv[c] > res["thresholds"][c]).values & (cv.index >= ld - pd.Timedelta(days=21))]
            res["covid"][f"alarm_vs_lockdown|{c}"] = float((al[0] - ld).days) if len(al) else None
            res["covid"][f"lead_vs_error|{c}"] = float((on[0] - al[0]).days) if (len(al) and len(on)) else None
    return res


def injection_eval(seg: pd.DataFrame, onset, thr: dict, info: dict) -> dict:
    seg = seg.sort_index()
    pre = seg.loc[onset - pd.Timedelta(days=14): onset - pd.Timedelta(days=1)]
    post = seg.loc[onset: onset + pd.Timedelta(days=27)]
    rec = dict(info)
    rec["mape_pre"] = float(pre["mape"].mean())
    rec["mape_post"] = float(post["mape"].mean())
    rec["mape_post7"] = float(seg.loc[onset: onset + pd.Timedelta(days=6), "mape"].mean())
    for c, t in thr.items():
        if c not in seg:
            continue
        a_post = post.index[(post[c] > t).values]
        rec[f"delay|{c}"] = float((a_post[0] - onset).days) if len(a_post) else None
        rec[f"prefa|{c}"] = int((pre[c] > t).sum())
        rec[f"post_rate|{c}"] = float((post[c] > t).mean())
        rec[f"auc|{c}"] = _seg_auc(pre[c], post[c])
    return rec


def _seg_auc(a, b):
    a, b = a.dropna(), b.dropna()
    if len(a) == 0 or len(b) == 0:
        return None
    y = np.r_[np.zeros(len(a)), np.ones(len(b))]
    return float(roc_auc_score(y, np.r_[a.values, b.values]))
