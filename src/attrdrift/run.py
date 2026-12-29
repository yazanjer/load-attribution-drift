"""One experimental unit: (country, model, seed).

  python -m attrdrift.run --country DE --model lgbm --seed 0 --data data --out out [--synthetic]

Steps (Algorithms 1-3 of the paper):
  1. build leakage-free features; fit scalers on the training period (2015-01-08 .. 2017-12-31);
     the last 120 days of the training period are the early-stopping validation set.
  2. train the model; predict and attribute every hour of the reference year (2018) and of the
     deployment period (2019-01-01 .. 2020-09-30).
  3. daily label-free drift scores on a trailing 7-day window against (a) the whole reference year
     ("global") and (b) the reference days within +-21 days of the same day of year ("seasonal");
     alarm thresholds = 99th percentile of each score over the reference year.
  4. daily realised error (MAPE, MASE), degradation labels, AUROC/lead time/false-alarm metrics,
     the COVID-19 case, and synthetic shift injections (four types, six onsets) in 2019.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np
import pandas as pd

from . import data as D
from . import detectors as det
from .evaluate import evaluate_unit, injection_eval
from .models import MODELS, attr_names

WIN = 7          # days in the trailing scoring window
SEAS = 21        # +- days for the seasonal reference
INJ_TYPES = ["temp_bias", "level_shift", "stale_feed", "benign_shift"]
N_ONSETS = 6


class Unit:
    def __init__(self, country, model, seed, data_dir, synthetic=False):
        self.country, self.model_name, self.seed = country, model, seed
        raw = D.synthetic_frame(country, seed) if synthetic else D.load_country(data_dir, country)
        self.raw = raw
        self.df = D.build_features(raw, country)
        masks = D.split_masks(self.df)
        load_arr = self.df["load_f"].to_numpy(dtype=float)
        ok = D.valid_rows(self.df, load_arr)
        self.idx = {k: np.where(m.values & ok)[0] for k, m in masks.items()}
        Xtr, Etr, Str, ytr = D.make_arrays(self.df, self.idx["train"], load_arr)
        self.xs = D.Scaler().fit(Xtr)
        self.es = D.Scaler().fit(Etr)
        self.mu, self.sd = float(np.nanmean(ytr)), float(np.nanstd(ytr))
        # MASE scale: mean absolute weekly-seasonal naive error on the training period
        tr = self.df.iloc[self.idx["train"]]
        self.mase_scale = float(np.nanmean(np.abs(tr["target"] - tr["load_lag168"])))

    # -- arrays in model space
    def arrays(self, df, idx):
        X, E, S, y = D.make_arrays(df, idx, df["load_f"].to_numpy(dtype=float))
        return {"X": X, "Xz": self.xs(X), "Ez": self.es(E), "Sz": (S - self.mu) / self.sd, "y": y,
                "yz": (y - self.mu) / self.sd, "date": df["date"].values[idx]}

    def train(self):
        tr = self.idx["train"]
        dates = self.df["date"].values[tr]
        cut = dates.max() - np.timedelta64(120, "D")
        a = self.arrays(self.df, tr)
        fit_m, val_m = dates <= cut, dates > cut
        self.model = MODELS[self.model_name](self.seed)
        t0 = time.time()
        if self.model_name == "lgbm":
            self.model.fit(a["X"][fit_m], a["yz"][fit_m], a["X"][val_m], a["yz"][val_m])
        else:
            self.model.fit(a["Sz"][fit_m], a["Ez"][fit_m], a["yz"][fit_m],
                           a["Sz"][val_m], a["Ez"][val_m], a["yz"][val_m])
        self.train_seconds = time.time() - t0

    def predict_attr(self, a, steps=32):
        if self.model_name == "lgbm":
            p = self.model.predict(a["X"])
            A = self.model.attribute(a["X"])
        else:
            p = self.model.predict(a["Sz"], a["Ez"])
            A = self.model.attribute(a["Sz"], a["Ez"], steps=steps)
        return p * self.sd + self.mu, A


def daily_scores(unit, blocks, ref, rng, gamma):
    """blocks: dict with X, Xz, pred, A, date for the rows to be scored (ref + deploy or segment).
    ref: dict with X, Xz, pred, A, date of the reference year. Returns DataFrame (day x detector x scheme).
    Reference statistics are cached on the unit (global once, seasonal once per day of year)."""
    if not hasattr(unit, "ref_cache"):
        unit.ref_cache = {}
        rd = pd.to_datetime(ref["date"])
        unit.ref_doy = rd.day_of_year.values
        sub = np.random.default_rng(7).choice(len(ref["X"]), min(500, len(ref["X"])), replace=False)
        unit.ref_cache["global"] = det.RefStats(ref["X"], ref["Xz"], ref["pred"], ref["A"], sub, gamma)
    days = np.unique(blocks["date"])
    rows = []
    bdates = blocks["date"]
    for d in days:
        lo = d - np.timedelta64(WIN - 1, "D")
        w = (bdates >= lo) & (bdates <= d)
        if w.sum() < 24 * (WIN - 1):
            continue
        Xw, Zw, pw, Aw = blocks["X"][w], blocks["Xz"][w], blocks["pred"][w], blocks["A"][w]
        rec = {"date": pd.Timestamp(d)}
        s = det.fast_scores(Xw, Zw, pw, Aw, unit.ref_cache["global"])
        rec.update({f"{k}|global": v for k, v in s.items()})
        doy = min(pd.Timestamp(d).day_of_year, 365)
        key = f"s{doy}"
        if key not in unit.ref_cache:
            diff = np.abs(unit.ref_doy - doy)
            sm = np.minimum(diff, 365 - diff) <= SEAS
            idx_s = np.where(sm)[0]
            sub_s = np.random.default_rng(doy).choice(len(idx_s), min(500, len(idx_s)), replace=False)
            unit.ref_cache[key] = det.RefStats(ref["X"][sm], ref["Xz"][sm], ref["pred"][sm], ref["A"][sm], sub_s, gamma)
        s = det.fast_scores(Xw, Zw, pw, Aw, unit.ref_cache[key])
        rec.update({f"{k}|seasonal": v for k, v in s.items()})
        rows.append(rec)
    return pd.DataFrame(rows).set_index("date")


def daily_errors(dates, y, p, scale):
    df = pd.DataFrame({"date": pd.to_datetime(dates), "ape": np.abs(y - p) / np.abs(y) * 100,
                       "ae": np.abs(y - p) / scale})
    g = df.groupby("date").agg(mape=("ape", "mean"), mase=("ae", "mean"), n=("ape", "size"))
    return g[g["n"] >= 20]


def inject(unit, kind, onset, rng_feat):
    """Return (segment arrays dict, info) for a synthetic shift starting at local date `onset`."""
    seg_lo, seg_hi = onset - pd.Timedelta(days=21), onset + pd.Timedelta(days=27)
    raw = unit.raw.copy()
    tz = D.COUNTRIES[unit.country][1]
    loc_date = raw.index.tz_convert(tz).normalize().tz_localize(None)
    after = loc_date >= onset
    info = {"type": kind, "onset": str(onset.date())}
    if kind == "temp_bias":
        raw.loc[after, "temp"] += 4.0
    elif kind == "level_shift":
        raw.loc[after, "load"] *= 0.90
    df = D.build_features(raw, unit.country)
    if kind == "stale_feed":
        # from the onset the load feed delivers values one week old: every load-derived input
        # (tabular lags and the 168-h window) is replaced by its value 168 h earlier; target unchanged
        m = (df["date"] >= onset).values
        for c in D.TAB_FEATURES:
            if c.startswith(("load_", "last_obs", "dmean", "dmax", "dmin")):
                df.loc[m, c] = df[c].shift(168).values[m]
        se = df["seq_end"].values.copy()
        se[m] -= 168
        df["seq_end"] = se
    sel = (df["date"] >= seg_lo) & (df["date"] <= seg_hi)
    ok = D.valid_rows(df, df["load_f"].to_numpy(dtype=float))
    idx = np.where(sel.values & ok)[0]
    a = unit.arrays(df, idx)
    if kind == "benign_shift":
        j = unit.benign_feature
        after_rows = pd.to_datetime(a["date"]) >= onset
        sd = unit.xs.sd[D.TAB_FEATURES.index(j)]
        a["X"][after_rows, D.TAB_FEATURES.index(j)] += 3 * sd
        a["Xz"][after_rows, D.TAB_FEATURES.index(j)] += 3.0
        if j in D.EXOG_FEATURES:
            a["Ez"][after_rows, D.EXOG_FEATURES.index(j)] += 3.0
        info["feature"] = j
    return a, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--country", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--data", default="data")
    ap.add_argument("--out", default="out")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--ig-steps", type=int, default=32)
    ap.add_argument("--n-onsets", type=int, default=N_ONSETS)
    a = ap.parse_args()
    import torch
    torch.set_num_threads(int(os.environ.get("NTHREADS", 2)))
    t0 = time.time()
    tag = f"{a.country}_{a.model}_s{a.seed}"
    out = os.path.join(a.out, tag)
    os.makedirs(out, exist_ok=True)
    rng = np.random.default_rng(1000 + a.seed)
    U = Unit(a.country, a.model, a.seed, a.data, a.synthetic)
    U.train()
    names = attr_names(a.model)
    blocks = {}
    for k in ("ref", "deploy"):
        arr = U.arrays(U.df, U.idx[k])
        p, A = U.predict_attr(arr, a.ig_steps)
        arr.update({"pred": p, "A": A})
        blocks[k] = arr
    ref = blocks["ref"]
    gamma = det.median_gamma(ref["Xz"], rng)
    # least important non-binary exogenous feature (reference attributions) for the benign control
    imp = np.abs(ref["A"]).mean(0)
    cand = ["temp", "temp_dmean", "temp_lag24", "hdd", "cdd"]  # weather inputs only
    U.benign_feature = min(cand, key=lambda f: imp[names.index(f)])
    allb = {k: np.concatenate([blocks["ref"][k], blocks["deploy"][k]]) for k in ("X", "Xz", "pred", "A", "date")}
    scores = daily_scores(U, allb, ref, rng, gamma)
    errs = daily_errors(np.concatenate([ref["date"], blocks["deploy"]["date"]]),
                        np.concatenate([ref["y"], blocks["deploy"]["y"]]), allb["pred"], U.mase_scale)
    daily = errs.join(scores, how="left")
    daily.to_csv(os.path.join(out, "daily.csv"))
    summ = evaluate_unit(daily, a.country)
    # attribution profiles: reference and per month of deployment (mean |phi|)
    prof = {"ref": dict(zip(names, imp.tolist()))}
    dep = blocks["deploy"]
    months = pd.to_datetime(dep["date"]).to_period("M").astype(str)
    for m in np.unique(months):
        prof[m] = dict(zip(names, np.abs(dep["A"][months == m]).mean(0).tolist()))
    with open(os.path.join(out, "attr_profiles.json"), "w") as fh:
        json.dump(prof, fh)
    if a.seed == 0:
        pd.DataFrame({"date": dep["date"], "hour": U.df["hour"].values[U.idx["deploy"]],
                      "y": dep["y"], "pred": dep["pred"]}).to_csv(os.path.join(out, "preds_deploy.csv.gz"),
                                                                  index=False, float_format="%.1f")
    # synthetic injections in 2019 (before the COVID-19 period)
    thr = summ["thresholds"]
    days19 = pd.date_range("2019-02-01", "2019-11-30", freq="D")
    inj_rows = []
    for kind in INJ_TYPES:
        onsets = rng.choice(len(days19), a.n_onsets, replace=False)
        for o in sorted(onsets):
            onset = days19[o]
            seg, info = inject(U, kind, onset, rng)
            p, A = U.predict_attr(seg, max(16, a.ig_steps // 2))
            seg.update({"pred": p, "A": A})
            sc = daily_scores(U, seg, ref, rng, gamma)
            er = daily_errors(seg["date"], seg["y"], p, U.mase_scale)
            inj_rows.append(injection_eval(sc.join(er, how="left"), onset, thr, info))
    pd.DataFrame(inj_rows).to_csv(os.path.join(out, "injections.csv"), index=False)
    summ.update({"country": a.country, "model": a.model, "seed": a.seed, "benign_feature": U.benign_feature,
                 "n_train": int(len(U.idx["train"])), "n_flagged_load": int(U.df.attrs.get("n_flagged", -1)), "n_ref": int(len(U.idx["ref"])),
                 "n_deploy": int(len(U.idx["deploy"])), "train_seconds": U.train_seconds,
                 "ref_mape": float(errs.loc[:"2018-12-31", "mape"].mean()),
                 "deploy2019_mape": float(errs.loc["2019-01-01":"2019-12-31", "mape"].mean()),
                 "covid_mape": float(errs.loc["2020-03-15":"2020-05-15", "mape"].mean()),
                 "total_seconds": time.time() - t0, "git_commit": os.environ.get("GIT_COMMIT", "local"),
                 "synthetic": bool(a.synthetic)})
    with open(os.path.join(out, "summary.json"), "w") as fh:
        json.dump(summ, fh, indent=1, default=float)
    # model archive
    mdir = os.path.join(os.environ.get("MODEL_DIR", os.path.join(a.out, "_models")))
    os.makedirs(mdir, exist_ok=True)
    if a.model == "lgbm":
        U.model.m.booster_.save_model(os.path.join(mdir, f"{tag}.txt"))
    else:
        torch.save(U.model.net.state_dict(), os.path.join(mdir, f"{tag}.pt"))
    print(f"[run] {tag} done in {time.time() - t0:.0f}s ref_mape={summ['ref_mape']:.2f}", flush=True)


if __name__ == "__main__":
    main()
