"""Figure 1: system architecture of the attribution-drift early-warning pipeline."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif", "Times", "DejaVu Serif"],
                     "font.size": 8})
out = sys.argv[1] if len(sys.argv) > 1 else "figures"
os.makedirs(out, exist_ok=True)
C = {"data": "#dfe7ef", "prep": "#e8e4d8", "model": "#dbe8dc", "mon": "#efe0dc", "eval": "#e6e0ec"}
fig, ax = plt.subplots(figsize=(7.0, 4.1))
ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis("off")


def box(x, y, w, h, title, body, col):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=col, ec="#444444", lw=0.7))
    ax.text(x + w / 2, y + h - 2.0, title, ha="center", va="top", fontsize=7.6, weight="bold")
    ax.text(x + w / 2, y + h - 5.6, body, ha="center", va="top", fontsize=6.4, linespacing=1.25)


def arr(x1, y1, x2, y2):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="-|>", color="#333333", lw=0.8))


box(1, 38, 19, 20, "(a) Data sources", "OPSD hourly national load\n(ENTSO-E, 8 countries,\n2015-2020)\nERA5 2-m temperature\n(Open-Meteo, 3 cities)\nPublic-holiday calendars", C["data"])
box(23, 38, 20, 20, "(b) Pre-processing", "Day-ahead features (Eq. 1):\nlags >= end of day D-1,\ncalendar, temperature\n168-h load window\nScalers fit on 2015-2017\nSplits: train | ref 2018 |\ndeploy 2019-2020", C["prep"])
box(46, 38, 24, 20, "(c) Forecasting models", "LightGBM (tabular)\nTCN (dilated causal conv.)\nNBEATSx-style blocks\n5 seeds per country\nEarly stopping on the last\n120 days of 2017\n(Algorithm 1)", C["model"])
box(73, 38, 26, 20, "(d) Attribution engine", "TreeSHAP for LightGBM (Eq. 2)\nIntegrated Gradients for\nTCN / NBEATSx (Eq. 3)\nWindow attributions pooled\ninto 7 lag-day groups\nReference set: year 2018", C["model"])
box(46, 4, 30, 27, "(e) Label-free drift monitor", "Trailing 7-day window W(t) vs\nreference R (global or +-21 d seasonal)\nAttribution drift: AD-W (Eq. 8),\nAD-rank (Eq. 9), AD-prof (Eq. 10)\nBaselines: PSI, KS, MMD (Eqs. 4-6),\nprediction drift PD-W (Eq. 7)\nAlarm if score > q99 of 2018 (Alg. 2)", C["mon"])
box(1, 4, 40, 27, "(f) Early-warning evaluation (Algorithm 3)", "Realised daily MAPE / MASE (labels used only here)\nE7(t), F7(t), threshold tau = q95 of E7 in 2018 (Eqs. 11-13)\nAUROC of score(t) for degradation in t+1..t+7\nEvent lead time, detection delay, false alarms / 30 d\nCases: COVID-19 lockdowns 2020, seasonal variation,\nsynthetic shifts (temperature bias, level shift,\nstale feed, benign shift) injected in 2019\nPaired Wilcoxon tests, Holm correction", C["eval"])
box(79, 4, 20, 27, "(g) Outputs", "Daily drift scores\nand alarms\nAttribution profiles\nper month\nResults and\nmodels saved", C["data"])
arr(20.6, 48, 22.4, 48); arr(43.6, 48, 45.4, 48); arr(70.6, 48, 72.4, 48)
arr(86, 37.4, 70, 31.6); arr(58, 37.4, 58, 31.6)
arr(45.4, 17, 41.6, 17); arr(76.6, 17, 78.4, 17)
ax.text(33, 35.2, "realised load (delayed labels)", fontsize=6.2, style="italic", ha="center")
arr(30, 37.4, 26, 31.6)
fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(os.path.join(out, f"fig1_architecture.{ext}"), dpi=300)
