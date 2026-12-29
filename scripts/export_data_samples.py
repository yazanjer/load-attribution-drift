"""Small descriptive extracts of the real data for the paper's data figure and dataset table.
  python scripts/export_data_samples.py DATA_DIR OUT_DIR
Writes daily_load_temp.csv (daily mean load and temperature per country), hourly_weeks.csv
(two sample weeks of hourly load per country) and data_stats.json (coverage, missing share)."""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from attrdrift import data as D  # noqa: E402

data_dir, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
daily, weeks, stats = [], [], {}
for c in D.COUNTRIES:
    df = D.load_country(data_dir, c)
    loc = df.tz_convert(D.COUNTRIES[c][1])
    g = loc.groupby(loc.index.date).agg(load=("load", "mean"), temp=("temp", "mean"))
    g["country"] = c
    daily.append(g)
    for a, b, lab in (("2019-01-14", "2019-01-20", "winter2019"), ("2020-03-30", "2020-04-05", "lockdown2020"),
                      ("2019-04-01", "2019-04-07", "spring2019")):
        w = loc.loc[a:b + " 23:00"].copy()
        w["country"], w["week"] = c, lab
        weeks.append(w.reset_index().rename(columns={w.index.name or "index": "local_time"}))
    stats[c] = {"n_hours": int(len(df)), "missing_load_share": float(df["load"].isna().mean()),
                "missing_temp_share": float(df["temp"].isna().mean()),
                "mean_load_MW": float(df["load"].mean()), "max_load_MW": float(df["load"].max()),
                "min_load_MW": float(df["load"].min()), "mean_temp_C": float(df["temp"].mean()),
                "start": str(df.index.min()), "end": str(df.index.max()),
                "n_flagged_load_hours": int(D.build_features(df, c).attrs["n_flagged"]),
                "corr_daily_load_temp": float(np.corrcoef(g.dropna()["load"], g.dropna()["temp"])[0, 1])}
pd.concat(daily).rename_axis("date").to_csv(os.path.join(out, "daily_load_temp.csv"), float_format="%.2f")
pd.concat(weeks).to_csv(os.path.join(out, "hourly_weeks.csv"), index=False, float_format="%.2f")
with open(os.path.join(out, "data_stats.json"), "w") as fh:
    json.dump(stats, fh, indent=1)
print("data samples exported")
