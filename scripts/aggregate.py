"""Aggregate per-unit outputs into the paper's tables (CSV + Markdown) and statistics.

  python scripts/aggregate.py RESULTS_DIR OUT_DIR

RESULTS_DIR holds one folder per unit (<country>_<model>_s<seed>) with summary.json, daily.csv,
injections.csv. Every number in the paper's tables is written by this script to OUT_DIR.
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

DET = ["PSI", "KS", "MMD", "PD-W", "AD-W", "AD-rank", "AD-prof"]
MODELS = ["lgbm", "tcn", "nbeatsx"]
MNAME = {"lgbm": "LightGBM", "tcn": "TCN", "nbeatsx": "NBEATSx"}
SCH = ["seasonal", "global"]


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    run = 0.0
    m = len(p)
    for r, i in enumerate(order):
        run = max(run, (m - r) * p[i])
        adj[i] = min(1.0, run)
    return adj


def ms(x, d=3):
    x = pd.Series(x).dropna()
    return f"{x.mean():.{d}f} ± {x.std(ddof=1):.{d}f}" if len(x) > 1 else (f"{x.mean():.{d}f}" if len(x) else "n/a")


def main(res, out):
    os.makedirs(out, exist_ok=True)
    units = sorted(glob.glob(os.path.join(res, "*_s[0-9]")))
    S, rows, inj, ev = [], [], [], []
    for u in units:
        p = os.path.join(u, "summary.json")
        if not os.path.exists(p):
            continue
        s = json.load(open(p))
        S.append(s)
        for sch in SCH:
            for k in DET:
                c = f"{k}|{sch}"
                rows.append({"country": s["country"], "model": s["model"], "seed": s["seed"], "scheme": sch,
                             "detector": k, "auroc": s["auroc"][c], "auroc_onset": s["auroc_onset"][c],
                             "auroc_nocovid": s.get("auroc_nocovid", {}).get(c),
                             "spearman": s["spearman"][c], "far30": s["far30"][c],
                             "covid_alarm_vs_lockdown": s["covid"][f"alarm_vs_lockdown|{c}"],
                             "covid_lead_vs_error": s["covid"][f"lead_vs_error|{c}"]})
        for e in s["events"]:
            for sch in SCH:
                for k in DET:
                    ev.append({"country": s["country"], "model": s["model"], "seed": s["seed"], "scheme": sch,
                               "detector": k, "onset": e["onset"], "covid": e["covid"],
                               "lead": e[f"lead|{k}|{sch}"]})
        ip = os.path.join(u, "injections.csv")
        if os.path.exists(ip):
            d = pd.read_csv(ip)
            for _, r in d.iterrows():
                for sch in SCH:
                    for k in DET:
                        c = f"{k}|{sch}"
                        inj.append({"country": s["country"], "model": s["model"], "seed": s["seed"],
                                    "type": r["type"], "onset": r["onset"], "scheme": sch, "detector": k,
                                    "mape_pre": r["mape_pre"], "mape_post": r["mape_post"],
                                    "mape_post7": r["mape_post7"], "delay": r[f"delay|{c}"],
                                    "prefa": r[f"prefa|{c}"], "post_rate": r[f"post_rate|{c}"],
                                    "seg_auc": r[f"auc|{c}"]})
    R, EV, INJ = pd.DataFrame(rows), pd.DataFrame(ev), pd.DataFrame(inj)
    R.to_csv(os.path.join(out, "unit_detector_metrics.csv"), index=False)
    EV.to_csv(os.path.join(out, "events_long.csv"), index=False)
    INJ.to_csv(os.path.join(out, "injections_long.csv"), index=False)
    md = []
    # ---- Table: forecast accuracy
    A = pd.DataFrame([{k: s[k] for k in ("country", "model", "seed", "ref_mape", "deploy2019_mape", "covid_mape",
                                         "tau", "prevalence", "n_train", "n_ref", "n_deploy", "train_seconds",
                                         "total_seconds", "benign_feature", "git_commit")} for s in S])
    A.to_csv(os.path.join(out, "units.csv"), index=False)
    acc = A.groupby(["country", "model"]).agg(ref=("ref_mape", "mean"), ref_sd=("ref_mape", "std"),
                                               d19=("deploy2019_mape", "mean"), d19_sd=("deploy2019_mape", "std"),
                                               cv=("covid_mape", "mean"), cv_sd=("covid_mape", "std"),
                                               tau=("tau", "mean"), prev=("prevalence", "mean"),
                                               n=("seed", "count")).reset_index()
    acc.to_csv(os.path.join(out, "table_accuracy.csv"), index=False)
    md.append("## Forecast accuracy (MAPE %, mean ± SD over seeds)\n")
    md.append("| Country | Model | 2018 (ref) | 2019 | 15 Mar-15 May 2020 | tau | prevalence | n |\n|---|---|---|---|---|---|---|---|")
    for _, r in acc.iterrows():
        md.append(f"| {r.country} | {MNAME[r.model]} | {r.ref:.2f} ± {r.ref_sd:.2f} | {r.d19:.2f} ± {r.d19_sd:.2f} | "
                  f"{r.cv:.2f} ± {r.cv_sd:.2f} | {r.tau:.2f} | {r.prev:.3f} | {r.n} |")
    # ---- Table: AUROC + tests (AD-W vs each baseline), per model and scheme
    tests = []
    for m in MODELS:
        for sch in SCH:
            sub = R[(R.model == m) & (R.scheme == sch)]
            piv = sub.pivot_table(index=["country", "seed"], columns="detector", values="auroc")
            for k in DET:
                if k == "AD-W" or k not in piv:
                    continue
                pr = piv[["AD-W", k]].dropna()
                if len(pr) < 5:
                    continue
                st = wilcoxon(pr["AD-W"], pr[k])
                tests.append({"model": m, "scheme": sch, "baseline": k, "n": len(pr),
                              "mean_diff": float((pr["AD-W"] - pr[k]).mean()),
                              "median_diff": float((pr["AD-W"] - pr[k]).median()), "W": float(st.statistic),
                              "p": float(st.pvalue)})
    T = pd.DataFrame(tests)
    if len(T):
        T["p_holm"] = holm(T["p"].values)
    T.to_csv(os.path.join(out, "tests_auroc_adw_vs_baselines.csv"), index=False)
    for metric, title in (("auroc", "AUROC for degradation in the next 7 days"),
                          ("auroc_onset", "AUROC restricted to currently non-degraded days (onset prediction)"),
                          ("auroc_nocovid", "AUROC on deployment days before 2020-02-01 (no COVID-19)"),
                          ("spearman", "Spearman correlation of score(t) with F7(t)"),
                          ("far30", "False alarms per 30 calm days")):
        tab = R.groupby(["scheme", "model", "detector"])[metric].agg(["mean", "std", "count"]).reset_index()
        tab.to_csv(os.path.join(out, f"table_{metric}.csv"), index=False)
        md.append(f"\n## {title} (mean ± SD over country x seed units)\n")
        md.append("| Scheme | Model | " + " | ".join(DET) + " |\n|---|---|" + "---|" * len(DET))
        for sch in SCH:
            for m in MODELS:
                cells = []
                for k in DET:
                    v = R[(R.scheme == sch) & (R.model == m) & (R.detector == k)][metric]
                    cells.append(ms(v, 3 if metric != "far30" else 2))
                md.append(f"| {sch} | {MNAME[m]} | " + " | ".join(cells) + " |")
    md.append("\n## Paired Wilcoxon tests, AUROC of AD-W minus baseline (Holm over all rows)\n")
    md.append("| Model | Scheme | Baseline | n | mean diff | median diff | p | p (Holm) |\n|---|---|---|---|---|---|---|---|")
    for _, r in T.iterrows():
        md.append(f"| {MNAME[r.model]} | {r.scheme} | {r.baseline} | {r.n} | {r.mean_diff:+.3f} | {r.median_diff:+.3f} | "
                  f"{r.p:.2g} | {r.p_holm:.2g} |")
    # ---- events
    if len(EV):
        EV["detected"] = EV["lead"].notna()
        EV["early"] = EV["lead"] > 0
        e = EV.groupby(["scheme", "covid", "detector"]).agg(n=("lead", "size"), det_rate=("detected", "mean"),
                                                            early_rate=("early", "mean"),
                                                            median_lead=("lead", "median")).reset_index()
        e.to_csv(os.path.join(out, "table_events.csv"), index=False)
        md.append("\n## Degradation events: detection within +-14 d, share alarmed before onset, median lead (d)\n")
        md.append("| Scheme | COVID event | Detector | n events | detected | alarmed before onset | median lead |\n|---|---|---|---|---|---|---|")
        for _, r in e.iterrows():
            md.append(f"| {r.scheme} | {r.covid} | {r.detector} | {r.n} | {r.det_rate:.2f} | {r.early_rate:.2f} | {r.median_lead} |")
    # ---- injections
    if len(INJ):
        INJ["detected"] = INJ["delay"].notna()
        INJ["err_ratio"] = INJ["mape_post"] / INJ["mape_pre"]
        er = INJ[(INJ.detector == "AD-W") & (INJ.scheme == "seasonal")].groupby(["type", "model"])["err_ratio"].agg(
            ["mean", "std", "count"]).reset_index()
        er.to_csv(os.path.join(out, "table_injection_error_ratio.csv"), index=False)
        it = INJ.groupby(["scheme", "type", "detector"]).agg(n=("delay", "size"), det_rate=("detected", "mean"),
                                                             median_delay=("delay", "median"),
                                                             prefa=("prefa", "mean"), seg_auc=("seg_auc", "mean"),
                                                             post_rate=("post_rate", "mean")).reset_index()
        it.to_csv(os.path.join(out, "table_injections.csv"), index=False)
        md.append("\n## Synthetic injections: error ratio post/pre (AD-W rows, seasonal), mean ± SD\n")
        md.append("| Type | Model | ratio | n |\n|---|---|---|---|")
        for _, r in er.iterrows():
            md.append(f"| {r.type} | {MNAME[r.model]} | {r['mean']:.2f} ± {r['std']:.2f} | {r['count']} |")
        md.append("\n## Synthetic injections: detection within 28 d, median delay (d), pre-onset false alarms (/14 d), "
                  "segment AUROC\n")
        md.append("| Scheme | Type | Detector | n | detected | median delay | pre-onset FA | seg AUROC | post alarm rate |\n|---|---|---|---|---|---|---|---|---|")
        for _, r in it.iterrows():
            md.append(f"| {r.scheme} | {r.type} | {r.detector} | {r.n} | {r.det_rate:.2f} | {r.median_delay} | "
                      f"{r.prefa:.2f} | {r.seg_auc:.3f} | {r.post_rate:.2f} |")
        # paired test on segment AUROC per injection: AD-W vs baselines
        tt = []
        for sch in SCH:
            for typ in INJ.type.unique():
                sub = INJ[(INJ.scheme == sch) & (INJ.type == typ)]
                piv = sub.pivot_table(index=["country", "model", "seed", "onset"], columns="detector", values="seg_auc")
                for k in DET:
                    if k == "AD-W":
                        continue
                    pr = piv[["AD-W", k]].dropna()
                    if len(pr) >= 5 and (pr["AD-W"] - pr[k]).abs().sum() > 0:
                        st = wilcoxon(pr["AD-W"], pr[k])
                        tt.append({"scheme": sch, "type": typ, "baseline": k, "n": len(pr),
                                   "mean_diff": float((pr["AD-W"] - pr[k]).mean()), "p": float(st.pvalue)})
        TT = pd.DataFrame(tt)
        if len(TT):
            TT["p_holm"] = holm(TT["p"].values)
        TT.to_csv(os.path.join(out, "tests_injection_segauc.csv"), index=False)
    # ---- COVID per country
    cv = R.groupby(["scheme", "country", "detector"]).agg(
        alarm_vs_lockdown_median=("covid_alarm_vs_lockdown", "median"),
        detected_share=("covid_alarm_vs_lockdown", lambda x: x.notna().mean()),
        lead_vs_error_median=("covid_lead_vs_error", "median")).reset_index()
    cv.to_csv(os.path.join(out, "table_covid.csv"), index=False)
    onset = pd.DataFrame([{"country": s["country"], "model": s["model"], "seed": s["seed"],
                           "lockdown": s["covid"]["lockdown"], "error_onset": s["covid"]["error_onset"],
                           "peak_E7": s["covid"]["peak_E7"]} for s in S])
    onset.to_csv(os.path.join(out, "covid_error_onsets.csv"), index=False)
    md.append("\n## COVID-19: first alarm relative to the lockdown date (days, median over models x seeds), seasonal scheme\n")
    md.append("| Country | lockdown | " + " | ".join(DET) + " |\n|---|---|" + "---|" * len(DET))
    for c in sorted(cv.country.unique()):
        ld = onset[onset.country == c]["lockdown"].iloc[0]
        cells = []
        for k in DET:
            r = cv[(cv.scheme == "seasonal") & (cv.country == c) & (cv.detector == k)].iloc[0]
            cells.append(f"{r.alarm_vs_lockdown_median:+.0f} ({r.detected_share:.2f})" if pd.notna(r.alarm_vs_lockdown_median) else "none")
        md.append(f"| {c} | {ld} | " + " | ".join(cells) + " |")
    with open(os.path.join(out, "TABLES.md"), "w") as fh:
        fh.write("\n".join(md) + "\n")
    print(f"aggregated {len(S)} units -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
