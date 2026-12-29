"""Paper figures 2-8 from collected results.

  python scripts/figures.py RESULTS_DIR AGG_DIR OUT_DIR

RESULTS_DIR: per-unit folders + _data/ (exported real-data extracts); AGG_DIR: output of aggregate.py.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
                     "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 6.5,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.linewidth": 0.6, "lines.linewidth": 0.9,
                     "axes.spines.top": False, "axes.spines.right": False})
PAL = {"PSI": "#8c8c8c", "KS": "#b8a07e", "MMD": "#6f8fae", "PD-W": "#9a7fb0", "AD-W": "#b5523b",
       "AD-rank": "#d49a6a", "AD-prof": "#7a9a6a"}
CPAL = ["#4e6e8e", "#b5523b", "#7a9a6a", "#9a7fb0", "#c49a3a", "#5f9ea0", "#8c6d5a", "#7f7f7f"]
DET = ["PSI", "KS", "MMD", "PD-W", "AD-W", "AD-rank", "AD-prof"]
MNAME = {"lgbm": "LightGBM", "tcn": "TCN", "nbeatsx": "NBEATSx"}
LOCK = {"IT": "2020-03-10", "ES": "2020-03-15", "FR": "2020-03-17", "GB": "2020-03-24", "BE": "2020-03-18",
        "AT": "2020-03-16", "DE": "2020-03-22", "NL": "2020-03-16"}


def save(fig, out, name):
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out, f"{name}.{ext}"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig_data(res, out):
    d = pd.read_csv(os.path.join(res, "_data", "daily_load_temp.csv"), parse_dates=["date"])
    w = pd.read_csv(os.path.join(res, "_data", "hourly_weeks.csv"))
    fig = plt.figure(figsize=(7.0, 4.6))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 1], hspace=0.45, wspace=0.35)
    ax = fig.add_subplot(gs[0, :])
    for i, (c, g) in enumerate(d.groupby("country")):
        g = g.set_index("date")["load"]
        ref = g.loc["2018"].mean()
        wk = (g / ref).resample("W").mean()
        ax.plot(wk.index, wk.values, color=CPAL[i % 8], lw=0.8, label=c)
    for a, b, lab, col in (("2015-01-01", "2017-12-31", "training", "#f2f2f2"), ("2018-01-01", "2018-12-31", "reference", "#e3ebf2"),
                           ("2019-01-01", "2020-09-30", "deployment", "#f6ece6")):
        ax.axvspan(pd.Timestamp(a), pd.Timestamp(b), color=col, zorder=0)
        ax.text(pd.Timestamp(a) + (pd.Timestamp(b) - pd.Timestamp(a)) / 2, 1.44, lab, ha="center", fontsize=7)
    ax.axvline(pd.Timestamp("2020-03-10"), color="k", ls="--", lw=0.6)
    ax.text(pd.Timestamp("2020-03-14"), 0.66, "first national\nlockdown (IT)", fontsize=6.5, va="bottom")
    ax.set_ylim(0.6, 1.5)
    ax.set_ylabel("weekly mean load /\n2018 mean")
    ax.legend(ncol=8, loc="lower left", frameon=False, bbox_to_anchor=(0, -0.02), handlelength=1.2, columnspacing=0.8)
    ax.set_title("(a) Weekly national load, OPSD/ENTSO-E, 2015 - Sep 2020", loc="left")
    ax2 = fig.add_subplot(gs[1, 0])
    for i, c in enumerate(["DE", "FR", "ES"]):
        g = d[(d.country == c) & (d.date.dt.year <= 2019)]
        ax2.scatter(g["temp"], g["load"] / 1000, s=1.0, alpha=0.35, color=CPAL[i], label=c, rasterized=True)
    ax2.set_xlabel("daily mean temperature (°C)")
    ax2.set_ylabel("daily mean load (GW)")
    ax2.legend(frameon=False, markerscale=6, loc="upper right")
    ax2.set_title("(b) Load vs temperature, 2015-2019", loc="left")
    for k, c in enumerate(["IT", "FR"]):
        ax3 = fig.add_subplot(gs[1, 1 + k])
        for lab, col, ls in (("winter2019", "#4e6e8e", "-"), ("spring2019", "#7a9a6a", "-"), ("lockdown2020", "#b5523b", "-")):
            g = w[(w.country == c) & (w.week == lab)]
            ax3.plot(np.arange(len(g)) / 24, g["load"].values / 1000, color=col, ls=ls, lw=0.8,
                     label={"winter2019": "14-20 Jan 2019", "spring2019": "1-7 Apr 2019", "lockdown2020": "30 Mar-5 Apr 2020"}[lab])
        ax3.set_xlabel("day of week (Mon = 0)")
        ax3.set_ylabel("hourly load (GW)")
        ax3.set_title(f"({'cd'[k]}) Hourly load, {c}", loc="left")
        if k == 0:
            ax3.legend(frameon=True, framealpha=0.9, edgecolor="none", loc="lower left", fontsize=5.5)
    save(fig, out, "fig2_data_samples")


def _alarm_panel(ax, dd, sch, dets, thr, start=None):
    for k in dets:
        c = f"{k}|{sch}"
        r = dd[c] / thr[c]
        ax.plot(r.index, r.values, color=PAL[k], lw=1.0 if k == "AD-W" else 0.8, label=k)
        al = r[(r > 1) & (r.index >= start)] if start is not None else r[r > 1]
        if len(al):
            ax.plot(al.index[0], al.values[0], marker="v", color=PAL[k], ms=5, mec="k", mew=0.4)
    ax.axhline(1, color="k", lw=0.5, ls=":")
    ax.set_yscale("log")


def fig_covid(res, out, model="lgbm", seed=0, countries=("IT", "ES", "FR", "DE")):
    fig, axes = plt.subplots(2, len(countries), figsize=(7.0, 3.9), sharex=True, gridspec_kw={"hspace": 0.12, "wspace": 0.38})
    for j, c in enumerate(countries):
        u = os.path.join(res, f"{c}_{model}_s{seed}")
        dd = pd.read_csv(os.path.join(u, "daily.csv"), parse_dates=["date"]).set_index("date")
        s = json.load(open(os.path.join(u, "summary.json")))
        dd["E7"] = dd["mape"].rolling("7D", min_periods=5).mean()
        win = dd.loc["2020-01-15":"2020-05-31"]
        a0 = axes[0, j]
        a0.bar(win.index, win["mape"], color="#c9c9c9", width=0.9, label="daily MAPE")
        a0.plot(win.index, win["E7"], color="k", lw=0.9, label="E7")
        a0.axhline(s["tau"], color="#b5523b", lw=0.7, ls="--", label="τ")
        ld = pd.Timestamp(LOCK[c])
        for a in axes[:, j]:
            a.axvline(ld, color="#4e6e8e", lw=0.7, ls="--")
        a0.set_title(f"{c} ({MNAME[model]}, seed {seed})", loc="left")
        if j == 0:
            a0.set_ylabel("MAPE (%)")
            a0.legend(frameon=True, framealpha=0.9, edgecolor="none", loc="upper left", fontsize=6)
        a1 = axes[1, j]
        _alarm_panel(a1, win, "seasonal", ["PSI", "MMD", "PD-W", "AD-W", "AD-prof"], s["thresholds"],
                     start=ld - pd.Timedelta(days=21))
        if j == 0:
            a1.set_ylabel("score / alarm threshold")
            h, l = a1.get_legend_handles_labels()
            fig.legend(h, l, loc="lower center", ncol=5, frameon=False, fontsize=7, bbox_to_anchor=(0.5, -0.04))
        a1.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
        a1.xaxis.set_major_locator(mdates.MonthLocator())
        for lab in a1.get_xticklabels():
            lab.set_rotation(45)
    save(fig, out, "fig3_covid_timelines")


def fig_pred(res, out, c="IT", model="lgbm"):
    p = pd.read_csv(os.path.join(res, f"{c}_{model}_s0", "preds_deploy.csv.gz"), parse_dates=["date"])
    p["ts"] = p["date"] + pd.to_timedelta(p["hour"], unit="h")
    w = p[(p.ts >= "2020-02-24") & (p.ts < "2020-04-06")]
    fig, ax = plt.subplots(2, 1, figsize=(3.4, 3.2), sharex=True, gridspec_kw={"height_ratios": [2, 1], "hspace": 0.1})
    ax[0].plot(w.ts, w.y / 1000, color="k", lw=0.6, label="actual")
    ax[0].plot(w.ts, w.pred / 1000, color="#b5523b", lw=0.6, label="day-ahead forecast")
    ax[0].axvline(pd.Timestamp(LOCK[c]), color="#4e6e8e", ls="--", lw=0.7)
    ax[0].set_ylabel("load (GW)")
    ax[0].legend(frameon=False, fontsize=6, loc="lower left")
    ax[0].set_title(f"{c}, {MNAME[model]} seed 0", loc="left")
    ape = (w.pred - w.y).abs() / w.y * 100
    ax[1].plot(w.ts, ape, color="#7f7f7f", lw=0.5)
    ax[1].set_ylabel("APE (%)")
    ax[1].axvline(pd.Timestamp(LOCK[c]), color="#4e6e8e", ls="--", lw=0.7)
    ax[1].xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    for lab in ax[1].get_xticklabels():
        lab.set_rotation(45)
    save(fig, out, "fig4_forecast_lockdown")


def fig_profiles(res, out, c="IT"):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.6), gridspec_kw={"wspace": 0.55, "width_ratios": [1, 1]})
    for ax, model in zip(axes, ["lgbm", "tcn"]):
        pr = json.load(open(os.path.join(res, f"{c}_{model}_s0", "attr_profiles.json")))
        names = list(pr["ref"].keys())
        ref = np.array([pr["ref"][n] for n in names])
        rows = [("2018 (reference)", ref)]
        for m, lab in (("2019-04", "Apr 2019"), ("2020-04", "Apr 2020")):
            if m in pr:
                rows.append((lab, np.array([pr[m][n] for n in names])))
        order = np.argsort(ref)[::-1][:12]
        y = np.arange(len(order))
        h = 0.8 / len(rows)
        for k, (lab, v) in enumerate(rows):
            ax.barh(y + k * h, v[order] / ref.sum(), height=h, color=["#8c8c8c", "#6f8fae", "#b5523b"][k], label=lab)
        ax.set_yticks(y + h)
        ax.set_yticklabels([names[i] for i in order], fontsize=6.5)
        ax.invert_yaxis()
        ax.set_xlabel("mean |attribution| / reference total")
        ax.set_title(f"({'ab'[model != 'lgbm']}) {c}, {MNAME[model]} ({'TreeSHAP' if model == 'lgbm' else 'Integrated Gradients'})",
                     loc="left")
        ax.legend(frameon=False, fontsize=6, loc="lower right")
    save(fig, out, "fig4_attribution_profiles")


def fig_auroc(agg, out):
    R = pd.read_csv(os.path.join(agg, "unit_detector_metrics.csv"))
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.5), sharey=True, gridspec_kw={"wspace": 0.08})
    for ax, (metric, title) in zip(axes, (("auroc", "(a) all deployment days"),
                                          ("auroc_nocovid", "(b) 2019 only (no COVID-19)"),
                                          ("auroc_onset", "(c) non-degraded days (onset)"))):
        sub = R[R.scheme == "seasonal"]
        pos = []
        for i, k in enumerate(DET):
            for j, m in enumerate(["lgbm", "tcn", "nbeatsx"]):
                v = sub[(sub.detector == k) & (sub.model == m)][metric].dropna().values
                x = i + (j - 1) * 0.26
                bp = ax.boxplot(v, positions=[x], widths=0.22, patch_artist=True, showfliers=False,
                                medianprops=dict(color="k", lw=0.7), whiskerprops=dict(lw=0.5), capprops=dict(lw=0.5),
                                boxprops=dict(lw=0.5))
                bp["boxes"][0].set_facecolor(["#c9c9c9", "#9fb5c8", "#d9a895"][j])
        ax.axhline(0.5, color="k", ls=":", lw=0.5)
        ax.set_xticks(range(len(DET)))
        ax.set_xticklabels(DET, rotation=45, fontsize=6.5)
        ax.set_title(title, loc="left")
    axes[0].set_ylabel("AUROC, Y(t) = 1[F7(t) > τ]")
    from matplotlib.patches import Patch
    axes[2].legend([Patch(fc=c, ec="k", lw=0.4) for c in ["#c9c9c9", "#9fb5c8", "#d9a895"]], ["LightGBM", "TCN", "NBEATSx"],
                   frameon=False, fontsize=6, loc="lower right")
    save(fig, out, "fig5_auroc")


def fig_inj(agg, out):
    I = pd.read_csv(os.path.join(agg, "injections_long.csv"))
    I = I[I.scheme == "seasonal"]
    I["detected"] = I["delay"].notna()
    types = ["temp_bias", "level_shift", "stale_feed", "benign_shift"]
    tl = {"temp_bias": "temperature bias", "level_shift": "level shift -10%", "stale_feed": "stale load feed",
          "benign_shift": "benign shift (control)"}
    fig, axes = plt.subplots(1, 4, figsize=(7.0, 2.4), sharey=True, gridspec_kw={"wspace": 0.08})
    for ax, t in zip(axes, types):
        sub = I[I.type == t]
        aw = sub[sub.detector == "AD-W"]
        er = "/".join(f"{(aw[aw.model == m].mape_post / aw[aw.model == m].mape_pre).mean():.2f}" for m in ["lgbm", "tcn", "nbeatsx"])
        rate = [sub[sub.detector == k]["detected"].mean() for k in DET]
        auc = [sub[sub.detector == k]["seg_auc"].mean() for k in DET]
        x = np.arange(len(DET))
        ax.bar(x - 0.2, rate, 0.4, color=[PAL[k] for k in DET], edgecolor="k", lw=0.3)
        ax.bar(x + 0.2, auc, 0.4, color="white", edgecolor=[PAL[k] for k in DET], lw=0.9, hatch="////")
        ax.set_xticks(x)
        ax.set_xticklabels(DET, rotation=45, fontsize=6.5)
        ax.set_title(f"{tl[t]}\nerror ratio {er}", loc="left", fontsize=7)
        ax.set_ylim(0, 1.05)
    axes[0].set_ylabel("detection rate (solid) /\nsegment AUROC (hatched)")
    save(fig, out, "fig6_synthetic_shifts")


if __name__ == "__main__":
    res, agg, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    for f in (fig_data, fig_covid, fig_profiles):
        try:
            f(res, out)
        except Exception as e:  # report and continue so one missing unit does not block the others
            print(f"[fig] {f.__name__} failed: {type(e).__name__}: {e}")
    for f in (fig_auroc, fig_inj):
        try:
            f(agg, out)
        except Exception as e:
            print(f"[fig] {f.__name__} failed: {type(e).__name__}: {e}")
    print("figures done")
