# Study results and traceability

All reported numbers come from one run (32-vCPU machine), code commit
`6a7e593` (main), configuration `configs/main_run.env`, seeds 0-4, 8 countries (DE FR IT ES GB NL BE AT),
3 models (LightGBM, TCN, NBEATSx-style) = 120 units, all finished with exit code 0 at 2026-12-19T10:47:19Z.
Raw per-unit outputs: branch `r/main-run` (commit 30917c0), copied to `results/main-run/`
(`<CC>_<model>_s<seed>/summary.json, daily.csv, injections.csv, attr_profiles.json`;
`data_sha256.txt` = SHA-256 of the downloaded OPSD and Open-Meteo files).

## How tables and figures were produced
```
python scripts/aggregate.py results/main-run results/agg          # TABLES.md, table_*.csv, tests_*.csv
python scripts/matched_far.py results/main-run results/agg        # events_matched_far.csv, table_events_matched_far.csv
python paper/make_blocks.py                                       # paper/blocks/TABLE2-6.md
python scripts/figures.py results/main-run results/agg paper/figures   # Figs 2-6
python scripts/fig_architecture.py paper/figures                  # Fig 1
python paper/render.py && python paper/build_docx.py paper/manuscript_rendered.md paper/out/SP17_AttributionDrift_IJIES.docx
```

| Paper item | Source file |
|---|---|
| Table 2 (data) | results/main-run/_data/data_stats.json |
| Table 3 (MAPE) | results/agg/table_accuracy.csv |
| Table 4 (AUROC, Wilcoxon-Holm) | results/agg/table_auroc*.csv, tests_auroc_adw_vs_baselines.csv |
| Table 5 (false alarms, matched-FAR events) | results/agg/table_far30.csv, table_events_matched_far.csv |
| Table 6 (injections) | results/agg/table_injections.csv, table_injection_error_ratio.csv, tests_injection_segauc.csv |
| Sec. 4.4 COVID alarms / error onsets | results/agg/table_covid.csv, covid_error_onsets.csv |
| Fig. 4 numbers | results/main-run/IT_{lgbm,tcn}_s0/attr_profiles.json |

## Headline numbers (seasonal reference; mean ± SD over 40 country-seed units per model)
- MAPE mean over countries, 2018 / 2019 / 15 Mar-15 May 2020: LightGBM 2.09 / 2.31 / 4.84; TCN 2.16 / 2.54 / 6.19; NBEATSx 2.09 / 2.41 / 6.33.
- AUROC for Y = 1[F7 > tau], AD-W: LightGBM 0.800 ± 0.088, TCN 0.795 ± 0.072, NBEATSx 0.809 ± 0.072 (best score for all three).
  AD-W > every baseline for TCN and NBEATSx (Holm p <= 0.00025); LightGBM AD-W vs MMD +0.009, p_Holm = 0.059 (n.s.).
- Global (whole-2018) reference: AD-W pooled 0.642; no advantage (TCN: AD-W < MMD, p_Holm = 5.2e-6).
- False alarms / 30 calm days (q99 of 2018): PSI 9.31, KS 7.29, MMD 3.12, PD-W 2.14, AD-W 1.77, AD-rank 1.31, AD-prof 2.88.
- Matched 1 FA / 30 d: AD-W detects 42% of 547 non-COVID and 87% of 119 COVID events; median lead -1 d and -3 d (after onset).
- Injections, segment AUROC AD-W (LGBM/TCN/NBEATSx): level shift 0.89/0.90/0.90; temperature bias 0.59/0.71/0.64;
  stale feed 0.56/0.59/0.62 (all detectors 0.53-0.62); benign shift 0.54/0.76/0.69 (error ratio 1.09/1.65/1.39; MMD 0.96).

## Caveats
- q99 thresholds are in-sample on 2018 (seasonal window overlaps the scored window) and inflate absolute false-alarm
  counts, mostly for PSI/KS; the matched-FAR analysis is the fair comparison.
- BE, GB and NL exceeded tau already in early Feb 2020 (38-50 d before lockdown), so COVID lead times use 5 countries.
- Temperatures are ERA5 reanalysis (perfect-forecast assumption).
- Three earlier starts of the same run (commits 316190e, 0e814c4, 89067af) were stopped before finishing; none of their
  outputs are reported.

Figure numbering in the INASS-template version (`paper/ijies/`, SP17_AttributionDrift_IJIES_INASS.docx): figures are
numbered in order of first mention, so the file -> figure mapping there is fig2_data_samples = Fig. 1,
fig1_architecture = Fig. 2, fig5_auroc = Fig. 3, fig3_covid_timelines = Fig. 4, fig4_attribution_profiles = Fig. 5,
fig6_synthetic_shifts = Fig. 6 (the "Fig. 4 numbers" row above is Fig. 5 there). Numbers and files are unchanged.
