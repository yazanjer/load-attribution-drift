"""Data loading and feature construction for day-ahead national load forecasting.

Sources (downloaded, never committed):
  * Open Power System Data (OPSD), time_series 60-min single-index, release 2020-10-06
    (ENTSO-E Transparency actual load per country, 2015-01-01 .. 2020-09-30).
  * Hourly 2-m air temperature from the Open-Meteo historical archive (ERA5 reanalysis),
    averaged over the three largest cities of each country (a population-weighted proxy).

Forecast protocol: forecasts for every hour of local day D are issued at the end of day D-1,
so every load feature uses only observations up to 23:00 of D-1. Temperature at the target hour
is the reanalysis value (a perfect-forecast proxy, stated as a limitation).
"""
from __future__ import annotations

import os
import time

import numpy as np
import pandas as pd

OPSD_URL = "https://data.open-power-system-data.org/time_series/2020-10-06/time_series_60min_singleindex.csv"
METEO_URL = ("https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}"
             "&start_date=2015-01-01&end_date=2020-09-30&hourly=temperature_2m&timezone=UTC")

COUNTRIES = {
    # code: (OPSD column prefix, time zone, holidays code, [(lat, lon) of three largest cities])
    "DE": ("DE", "Europe/Berlin", "DE", [(52.52, 13.41), (53.55, 9.99), (48.14, 11.58)]),
    "FR": ("FR", "Europe/Paris", "FR", [(48.86, 2.35), (43.30, 5.37), (45.76, 4.84)]),
    "IT": ("IT", "Europe/Rome", "IT", [(41.90, 12.50), (45.46, 9.19), (40.85, 14.27)]),
    "ES": ("ES", "Europe/Madrid", "ES", [(40.42, -3.70), (41.39, 2.17), (39.47, -0.38)]),
    "GB": ("GB_GBN", "Europe/London", "GB", [(51.51, -0.13), (52.49, -1.89), (53.48, -2.24)]),
    "NL": ("NL", "Europe/Amsterdam", "NL", [(52.37, 4.90), (51.92, 4.48), (52.08, 4.30)]),
    "BE": ("BE", "Europe/Brussels", "BE", [(50.85, 4.35), (51.22, 4.40), (51.05, 3.72)]),
    "AT": ("AT", "Europe/Vienna", "AT", [(48.21, 16.37), (47.07, 15.44), (48.31, 14.29)]),
}

# Lockdown start dates (stay-at-home / national closure orders, OxCGRT, Hale et al. 2021)
LOCKDOWN = {"IT": "2020-03-10", "ES": "2020-03-15", "FR": "2020-03-17", "GB": "2020-03-24",
            "BE": "2020-03-18", "AT": "2020-03-16", "DE": "2020-03-22", "NL": "2020-03-16"}

PERIODS = {"train": ("2015-01-08", "2017-12-31"), "ref": ("2018-01-01", "2018-12-31"),
           "deploy": ("2019-01-01", "2020-09-30")}

TAB_FEATURES = ["hour_sin", "hour_cos", "dow_sin", "dow_cos", "doy_sin", "doy_cos", "weekend", "holiday",
                "temp", "temp_dmean", "temp_lag24", "hdd", "cdd",
                "load_lag24", "load_lag48", "load_lag168", "load_lag336", "last_obs",
                "dmean_lag1", "dmax_lag1", "dmin_lag1", "dmean_lag7"]
EXOG_FEATURES = ["hour_sin", "hour_cos", "dow_sin", "dow_cos", "doy_sin", "doy_cos", "weekend", "holiday",
                 "temp", "temp_dmean", "temp_lag24", "hdd", "cdd"]
SEQ_LEN = 168


def _get(url, path, tries=5):
    import requests
    for a in range(tries):
        try:
            r = requests.get(url, timeout=600)
            if r.status_code == 200:
                with open(path, "wb") as fh:
                    fh.write(r.content)
                return path
            print(f"[data] GET {url[:60]} -> {r.status_code}", flush=True)
        except Exception as e:  # network hiccup
            print(f"[data] GET error {type(e).__name__}", flush=True)
        time.sleep(15 * (a + 1))
    raise RuntimeError(f"download failed: {url}")


def download(data_dir: str) -> None:
    os.makedirs(data_dir, exist_ok=True)
    ts = os.path.join(data_dir, "time_series_60min_singleindex.csv")
    if not os.path.exists(ts):
        _get(OPSD_URL, ts)
    for c, (_, _, _, cities) in COUNTRIES.items():
        for i, (lat, lon) in enumerate(cities):
            p = os.path.join(data_dir, f"meteo_{c}_{i}.json")
            if not os.path.exists(p):
                _get(METEO_URL.format(lat=lat, lon=lon), p)
                time.sleep(2)


def load_country(data_dir: str, country: str) -> pd.DataFrame:
    """Hourly frame indexed by UTC with columns load (MW) and temp (deg C)."""
    import json
    prefix = COUNTRIES[country][0]
    col = f"{prefix}_load_actual_entsoe_transparency"
    ts = pd.read_csv(os.path.join(data_dir, "time_series_60min_singleindex.csv"),
                     usecols=["utc_timestamp", col], parse_dates=["utc_timestamp"])
    ts = ts.set_index("utc_timestamp").rename(columns={col: "load"})
    ts.index = ts.index.tz_convert("UTC") if ts.index.tz is not None else ts.index.tz_localize("UTC")
    temps = []
    for i in range(3):
        with open(os.path.join(data_dir, f"meteo_{country}_{i}.json")) as fh:
            j = json.load(fh)["hourly"]
        s = pd.Series(j["temperature_2m"], index=pd.to_datetime(j["time"]).tz_localize("UTC"), dtype=float)
        temps.append(s)
    temp = pd.concat(temps, axis=1).mean(axis=1)
    df = ts.join(temp.rename("temp"), how="left")
    df = df.loc["2015-01-01":"2020-09-30 23:00"]
    return df


def build_features(df: pd.DataFrame, country: str) -> pd.DataFrame:
    """Leakage-free day-ahead features. Missing load is linearly interpolated over gaps <= 3 h
    (used only for constructing lags); samples whose target is missing are dropped."""
    import holidays
    tz, hcode = COUNTRIES[country][1], COUNTRIES[country][2]
    df = df.copy()
    full = pd.date_range(df.index.min(), df.index.max(), freq="h", tz="UTC")
    df = df.reindex(full)
    # obvious recording errors (spikes or drop-outs): load outside [0.5, 1.5] x the median of the same hour of
    # the week over +-4 weeks, on days that are not public holidays, is set to missing (before any use)
    loc0 = df.index.tz_convert(tz)
    hol0 = holidays.country_holidays(hcode, years=range(2014, 2021))
    is_hol = np.array([d.date() in hol0 for d in loc0.normalize()])
    med = pd.concat([df["load"].shift(168 * k) for k in range(-4, 5) if k], axis=1).median(axis=1)
    ratio = df["load"] / med
    bad = ((ratio > 1.5) | (ratio < 0.5)) & ~is_hol
    df.attrs["n_flagged"] = int(bad.sum())
    df.loc[bad.values, "load"] = np.nan
    df["target"] = df["load"]
    df["load_f"] = df["load"].interpolate(limit=3)
    df["temp"] = df["temp"].interpolate(limit=6)
    loc = df.index.tz_convert(tz)
    df["date"] = loc.normalize().tz_localize(None)
    df["hour"] = loc.hour
    hol = holidays.country_holidays(hcode, years=range(2014, 2021))
    df["holiday"] = np.array([d.date() in hol for d in df["date"]], dtype=float)
    dow = loc.dayofweek
    doy = loc.dayofyear
    df["hour_sin"], df["hour_cos"] = np.sin(2 * np.pi * df["hour"] / 24), np.cos(2 * np.pi * df["hour"] / 24)
    df["dow_sin"], df["dow_cos"] = np.sin(2 * np.pi * dow / 7), np.cos(2 * np.pi * dow / 7)
    df["doy_sin"], df["doy_cos"] = np.sin(2 * np.pi * doy / 365.25), np.cos(2 * np.pi * doy / 365.25)
    df["weekend"] = (dow >= 5).astype(float)
    daily = df.groupby("date").agg(dmean=("load_f", "mean"), dmax=("load_f", "max"), dmin=("load_f", "min"),
                                   dlast=("load_f", "last"), tmean=("temp", "mean"))
    prev = daily.shift(1, freq="D")
    wk = daily.shift(7, freq="D")
    df["dmean_lag1"] = df["date"].map(prev["dmean"])
    df["dmax_lag1"] = df["date"].map(prev["dmax"])
    df["dmin_lag1"] = df["date"].map(prev["dmin"])
    df["last_obs"] = df["date"].map(prev["dlast"])
    df["dmean_lag7"] = df["date"].map(wk["dmean"])
    df["temp_dmean"] = df["date"].map(daily["tmean"])
    for L in (24, 48, 168, 336):
        df[f"load_lag{L}"] = df["load_f"].shift(L)
    df["temp_lag24"] = df["temp"].shift(24)
    df["hdd"] = np.clip(15.5 - df["temp"], 0, None)
    df["cdd"] = np.clip(df["temp"] - 22.0, 0, None)
    # index (position) of local midnight of day D in the hourly array, for the 168-h input window
    df["pos"] = np.arange(len(df))
    df["seq_end"] = df["pos"] - df["hour"]
    return df


def split_masks(df: pd.DataFrame) -> dict:
    out = {}
    for k, (a, b) in PERIODS.items():
        out[k] = (df["date"] >= pd.Timestamp(a)) & (df["date"] <= pd.Timestamp(b))
    return out


def valid_rows(df: pd.DataFrame, load_arr: np.ndarray) -> np.ndarray:
    ok = df[TAB_FEATURES + ["target"]].notna().all(axis=1).to_numpy().copy()
    ends = df["seq_end"].to_numpy().astype(int)
    ok &= ends - SEQ_LEN >= 0
    # windows must be complete
    cs = np.concatenate([[0], np.cumsum(np.isnan(load_arr))])
    e = np.clip(ends, SEQ_LEN, None)
    ok &= (cs[e] - cs[e - SEQ_LEN]) == 0
    return ok


class Scaler:
    """Standardisation fitted on the training period only."""

    def fit(self, X):
        self.mu = np.nanmean(X, axis=0)
        self.sd = np.nanstd(X, axis=0) + 1e-8
        return self

    def __call__(self, X):
        return (X - self.mu) / self.sd


def make_arrays(df: pd.DataFrame, idx: np.ndarray, load_arr: np.ndarray):
    """Tabular matrix, exogenous matrix, 168-h load window (raw MW) and target for row positions idx."""
    X = df[TAB_FEATURES].values[idx].astype(np.float64)
    E = df[EXOG_FEATURES].values[idx].astype(np.float64)
    ends = df["seq_end"].to_numpy().astype(int)[idx]
    S = np.stack([load_arr[e - SEQ_LEN:e] for e in ends]) if len(idx) else np.zeros((0, SEQ_LEN))
    y = df["target"].values[idx].astype(np.float64)
    return X, E, S, y


def synthetic_frame(country: str = "DE", seed: int = 0) -> pd.DataFrame:
    """Tiny synthetic stand-in with the real schema, for CPU smoke tests only (never reported)."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2015-01-01", "2020-09-30 23:00", freq="h", tz="UTC")
    t = np.arange(len(idx))
    temp = 10 + 10 * np.sin(2 * np.pi * (t / 8766 - 0.3)) + 4 * np.sin(2 * np.pi * t / 24) + rng.normal(0, 2, len(t))
    load = 50000 + 8000 * np.sin(2 * np.pi * (t % 24) / 24 - 1.5) - 300 * temp + rng.normal(0, 1500, len(t))
    load[(idx >= "2020-03-15") & (idx <= "2020-05-15")] *= 0.85
    load[rng.random(len(t)) < 0.002] = np.nan
    return pd.DataFrame({"load": load, "temp": temp}, index=idx)
