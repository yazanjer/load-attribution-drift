"""Event detection at a matched false-alarm rate (evaluation-only calibration).

For every unit and detector (seasonal and global references) the alarm threshold is set, post hoc, to the
score quantile at which alarms occur on 1/30 of the calm deployment days (one false alarm per 30 calm days).
This removes differences in the q99 reference-year calibration and compares detectors at equal false-alarm
cost. Events, calm days and lead times are defined exactly as in src/attrdrift/evaluate.py.

  python scripts/matched_far.py results/main-run results/agg
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from attrdrift.evaluate import LOOK, _events  # noqa: E402

DET = ["PSI", "KS", "MMD", "PD-W", "AD-W", "AD-rank", "AD-prof"]


def main(res, out):
    rows = []
    for u in sorted(glob.glob(os.path.join(res, "*_s[0-9]"))):
        s = json.load(open(os.path.join(u, "summary.json")))
        d = pd.read_csv(os.path.join(u, "daily.csv"), parse_dates=["date"]).set_index("date").sort_index()
        d["E7"] = d["mape"].rolling("7D", min_periods=5).mean()
        tau = s["tau"]
        dep = d.loc["2019-01-08":]
        evs = _events(d["E7"], tau, pd.Timestamp("2019-01-08"))
        near = pd.Series(False, index=dep.index)
        for a, b in evs:
            near |= (dep.index >= a - pd.Timedelta(days=LOOK)) & (dep.index <= b)
        calm = ~near & ~(dep["E7"] > tau)
        for sch in ("seasonal", "global"):
            for k in DET:
                c = f"{k}|{sch}"
                thr = float(np.nanquantile(dep.loc[calm, c], 1 - 1 / 30))
                for a, b in evs:
                    win = d[c].loc[a - pd.Timedelta(days=LOOK): a + pd.Timedelta(days=LOOK)]
                    al = win[win > thr]
                    rows.append({"country": s["country"], "model": s["model"], "seed": s["seed"], "scheme": sch,
                                 "detector": k, "onset": str(a.date()),
                                 "covid": bool(pd.Timestamp("2020-02-20") <= a <= pd.Timestamp("2020-05-31")),
                                 "lead": float((a - al.index[0]).days) if len(al) else np.nan})
    E = pd.DataFrame(rows)
    E.to_csv(os.path.join(out, "events_matched_far.csv"), index=False)
    E["detected"] = E["lead"].notna()
    E["early"] = E["lead"] > 0
    T = E.groupby(["scheme", "covid", "detector"]).agg(n=("lead", "size"), det_rate=("detected", "mean"),
                                                       early_rate=("early", "mean"),
                                                       median_lead=("lead", "median")).reset_index()
    T.to_csv(os.path.join(out, "table_events_matched_far.csv"), index=False)
    print(T.to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
