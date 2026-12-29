## Forecast accuracy (MAPE %, mean ± SD over seeds)

| Country | Model | 2018 (ref) | 2019 | 15 Mar-15 May 2020 | tau | prevalence | n |
|---|---|---|---|---|---|---|---|
| AT | LightGBM | 2.35 ± 0.03 | 2.32 ± 0.02 | 4.28 ± 0.06 | 3.84 | 0.095 | 5 |
| AT | NBEATSx | 2.10 ± 0.10 | 2.26 ± 0.11 | 4.75 ± 0.20 | 3.27 | 0.149 | 5 |
| AT | TCN | 2.38 ± 0.17 | 2.54 ± 0.18 | 5.57 ± 0.81 | 3.45 | 0.168 | 5 |
| BE | LightGBM | 1.77 ± 0.01 | 2.08 ± 0.01 | 3.93 ± 0.04 | 2.61 | 0.268 | 5 |
| BE | NBEATSx | 1.80 ± 0.07 | 2.15 ± 0.04 | 3.86 ± 0.55 | 2.63 | 0.274 | 5 |
| BE | TCN | 1.83 ± 0.05 | 2.27 ± 0.06 | 4.38 ± 0.31 | 2.40 | 0.530 | 5 |
| DE | LightGBM | 1.93 ± 0.01 | 1.99 ± 0.01 | 2.83 ± 0.04 | 4.03 | 0.046 | 5 |
| DE | NBEATSx | 1.97 ± 0.10 | 2.00 ± 0.10 | 3.37 ± 0.15 | 3.71 | 0.099 | 5 |
| DE | TCN | 1.97 ± 0.05 | 2.03 ± 0.07 | 3.18 ± 0.25 | 3.14 | 0.139 | 5 |
| ES | LightGBM | 1.54 ± 0.01 | 1.58 ± 0.01 | 4.41 ± 0.11 | 3.10 | 0.130 | 5 |
| ES | NBEATSx | 1.43 ± 0.04 | 1.48 ± 0.02 | 7.56 ± 1.38 | 2.36 | 0.214 | 5 |
| ES | TCN | 1.53 ± 0.03 | 1.66 ± 0.02 | 5.92 ± 0.62 | 2.73 | 0.179 | 5 |
| FR | LightGBM | 1.71 ± 0.01 | 1.71 ± 0.01 | 4.37 ± 0.07 | 3.09 | 0.087 | 5 |
| FR | NBEATSx | 1.53 ± 0.02 | 1.62 ± 0.03 | 4.75 ± 0.37 | 2.66 | 0.147 | 5 |
| FR | TCN | 1.53 ± 0.02 | 1.73 ± 0.03 | 4.91 ± 0.43 | 2.58 | 0.159 | 5 |
| GB | LightGBM | 3.03 ± 0.01 | 4.02 ± 0.02 | 6.55 ± 0.05 | 4.97 | 0.384 | 5 |
| GB | NBEATSx | 3.33 ± 0.12 | 4.15 ± 0.09 | 8.64 ± 1.00 | 5.15 | 0.423 | 5 |
| GB | TCN | 3.34 ± 0.17 | 4.09 ± 0.15 | 6.63 ± 0.54 | 4.98 | 0.397 | 5 |
| IT | LightGBM | 2.19 ± 0.02 | 2.12 ± 0.03 | 8.25 ± 0.31 | 4.59 | 0.122 | 5 |
| IT | NBEATSx | 2.11 ± 0.07 | 2.11 ± 0.07 | 6.37 ± 0.56 | 3.71 | 0.176 | 5 |
| IT | TCN | 2.26 ± 0.11 | 2.24 ± 0.10 | 9.07 ± 0.89 | 4.35 | 0.167 | 5 |
| NL | LightGBM | 2.19 ± 0.01 | 2.65 ± 0.02 | 4.06 ± 0.07 | 3.36 | 0.331 | 5 |
| NL | NBEATSx | 2.43 ± 0.04 | 3.51 ± 0.17 | 11.32 ± 1.19 | 3.57 | 0.595 | 5 |
| NL | TCN | 2.48 ± 0.06 | 3.74 ± 0.05 | 9.87 ± 0.48 | 3.70 | 0.609 | 5 |

## AUROC for degradation in the next 7 days (mean ± SD over country x seed units)

| Scheme | Model | PSI | KS | MMD | PD-W | AD-W | AD-rank | AD-prof |
|---|---|---|---|---|---|---|---|---|
| seasonal | LightGBM | 0.718 ± 0.098 | 0.730 ± 0.084 | 0.791 ± 0.094 | 0.766 ± 0.080 | 0.800 ± 0.088 | 0.616 ± 0.109 | 0.774 ± 0.114 |
| seasonal | TCN | 0.730 ± 0.086 | 0.729 ± 0.079 | 0.766 ± 0.084 | 0.748 ± 0.078 | 0.795 ± 0.072 | 0.715 ± 0.080 | 0.731 ± 0.095 |
| seasonal | NBEATSx | 0.723 ± 0.092 | 0.726 ± 0.091 | 0.776 ± 0.092 | 0.737 ± 0.082 | 0.809 ± 0.072 | 0.687 ± 0.065 | 0.764 ± 0.094 |
| global | LightGBM | 0.586 ± 0.172 | 0.583 ± 0.189 | 0.641 ± 0.131 | 0.598 ± 0.194 | 0.647 ± 0.152 | 0.545 ± 0.076 | 0.715 ± 0.076 |
| global | TCN | 0.618 ± 0.137 | 0.623 ± 0.157 | 0.662 ± 0.126 | 0.632 ± 0.156 | 0.623 ± 0.146 | 0.689 ± 0.084 | 0.682 ± 0.072 |
| global | NBEATSx | 0.606 ± 0.157 | 0.602 ± 0.168 | 0.662 ± 0.134 | 0.612 ± 0.152 | 0.657 ± 0.135 | 0.634 ± 0.074 | 0.725 ± 0.072 |

## AUROC restricted to currently non-degraded days (onset prediction) (mean ± SD over country x seed units)

| Scheme | Model | PSI | KS | MMD | PD-W | AD-W | AD-rank | AD-prof |
|---|---|---|---|---|---|---|---|---|
| seasonal | LightGBM | 0.616 ± 0.083 | 0.606 ± 0.075 | 0.663 ± 0.092 | 0.639 ± 0.080 | 0.675 ± 0.082 | 0.598 ± 0.103 | 0.707 ± 0.131 |
| seasonal | TCN | 0.566 ± 0.080 | 0.544 ± 0.074 | 0.603 ± 0.058 | 0.598 ± 0.076 | 0.646 ± 0.066 | 0.638 ± 0.107 | 0.620 ± 0.078 |
| seasonal | NBEATSx | 0.538 ± 0.067 | 0.528 ± 0.064 | 0.601 ± 0.082 | 0.575 ± 0.099 | 0.630 ± 0.104 | 0.611 ± 0.076 | 0.626 ± 0.104 |
| global | LightGBM | 0.510 ± 0.135 | 0.488 ± 0.138 | 0.519 ± 0.128 | 0.517 ± 0.102 | 0.533 ± 0.106 | 0.410 ± 0.093 | 0.556 ± 0.099 |
| global | TCN | 0.470 ± 0.122 | 0.471 ± 0.147 | 0.482 ± 0.141 | 0.492 ± 0.107 | 0.477 ± 0.138 | 0.583 ± 0.093 | 0.575 ± 0.075 |
| global | NBEATSx | 0.484 ± 0.124 | 0.468 ± 0.139 | 0.507 ± 0.114 | 0.467 ± 0.127 | 0.511 ± 0.135 | 0.525 ± 0.095 | 0.582 ± 0.117 |

## AUROC on deployment days before 2020-02-01 (no COVID-19) (mean ± SD over country x seed units)

| Scheme | Model | PSI | KS | MMD | PD-W | AD-W | AD-rank | AD-prof |
|---|---|---|---|---|---|---|---|---|
| seasonal | LightGBM | 0.598 ± 0.136 | 0.606 ± 0.125 | 0.689 ± 0.129 | 0.652 ± 0.148 | 0.690 ± 0.160 | 0.595 ± 0.112 | 0.721 ± 0.179 |
| seasonal | TCN | 0.559 ± 0.091 | 0.548 ± 0.081 | 0.630 ± 0.101 | 0.645 ± 0.071 | 0.685 ± 0.106 | 0.647 ± 0.099 | 0.642 ± 0.113 |
| seasonal | NBEATSx | 0.580 ± 0.080 | 0.573 ± 0.086 | 0.658 ± 0.109 | 0.642 ± 0.104 | 0.695 ± 0.133 | 0.674 ± 0.113 | 0.665 ± 0.139 |
| global | LightGBM | 0.517 ± 0.127 | 0.493 ± 0.095 | 0.519 ± 0.107 | 0.487 ± 0.136 | 0.571 ± 0.136 | 0.539 ± 0.118 | 0.625 ± 0.136 |
| global | TCN | 0.467 ± 0.082 | 0.480 ± 0.107 | 0.494 ± 0.114 | 0.506 ± 0.127 | 0.543 ± 0.131 | 0.617 ± 0.087 | 0.602 ± 0.088 |
| global | NBEATSx | 0.517 ± 0.090 | 0.503 ± 0.098 | 0.541 ± 0.108 | 0.498 ± 0.120 | 0.600 ± 0.141 | 0.624 ± 0.116 | 0.622 ± 0.146 |

## Spearman correlation of score(t) with F7(t) (mean ± SD over country x seed units)

| Scheme | Model | PSI | KS | MMD | PD-W | AD-W | AD-rank | AD-prof |
|---|---|---|---|---|---|---|---|---|
| seasonal | LightGBM | 0.336 ± 0.057 | 0.337 ± 0.045 | 0.431 ± 0.093 | 0.431 ± 0.089 | 0.477 ± 0.114 | 0.229 ± 0.157 | 0.420 ± 0.142 |
| seasonal | TCN | 0.380 ± 0.108 | 0.367 ± 0.108 | 0.410 ± 0.111 | 0.411 ± 0.139 | 0.471 ± 0.083 | 0.338 ± 0.103 | 0.368 ± 0.081 |
| seasonal | NBEATSx | 0.383 ± 0.112 | 0.370 ± 0.106 | 0.441 ± 0.092 | 0.400 ± 0.097 | 0.522 ± 0.088 | 0.307 ± 0.104 | 0.437 ± 0.118 |
| global | LightGBM | 0.167 ± 0.200 | 0.146 ± 0.248 | 0.207 ± 0.178 | 0.194 ± 0.215 | 0.244 ± 0.215 | 0.077 ± 0.188 | 0.343 ± 0.146 |
| global | TCN | 0.246 ± 0.190 | 0.246 ± 0.210 | 0.274 ± 0.186 | 0.249 ± 0.184 | 0.230 ± 0.190 | 0.308 ± 0.097 | 0.305 ± 0.121 |
| global | NBEATSx | 0.230 ± 0.208 | 0.213 ± 0.229 | 0.269 ± 0.180 | 0.220 ± 0.172 | 0.282 ± 0.179 | 0.209 ± 0.113 | 0.390 ± 0.135 |

## False alarms per 30 calm days (mean ± SD over country x seed units)

| Scheme | Model | PSI | KS | MMD | PD-W | AD-W | AD-rank | AD-prof |
|---|---|---|---|---|---|---|---|---|
| seasonal | LightGBM | 10.17 ± 3.06 | 8.08 ± 2.87 | 3.69 ± 2.61 | 3.33 ± 2.80 | 2.16 ± 1.62 | 1.31 ± 1.03 | 0.90 ± 1.05 |
| seasonal | TCN | 8.82 ± 2.58 | 6.73 ± 2.06 | 2.75 ± 1.92 | 1.29 ± 1.39 | 1.35 ± 0.94 | 1.62 ± 1.77 | 4.04 ± 2.36 |
| seasonal | NBEATSx | 8.94 ± 3.01 | 7.07 ± 2.67 | 2.94 ± 2.59 | 1.81 ± 2.26 | 1.79 ± 2.38 | 1.02 ± 0.91 | 3.70 ± 3.59 |
| global | LightGBM | 1.20 ± 0.85 | 1.27 ± 0.85 | 0.31 ± 0.54 | 1.45 ± 1.50 | 1.01 ± 0.79 | 0.29 ± 0.59 | 0.34 ± 0.61 |
| global | TCN | 0.76 ± 0.72 | 0.72 ± 0.68 | 0.19 ± 0.44 | 0.43 ± 0.60 | 0.16 ± 0.31 | 0.39 ± 0.47 | 0.52 ± 0.85 |
| global | NBEATSx | 0.70 ± 0.79 | 0.79 ± 0.88 | 0.22 ± 0.53 | 0.49 ± 0.72 | 0.30 ± 0.51 | 0.23 ± 0.32 | 0.61 ± 0.97 |

## Paired Wilcoxon tests, AUROC of AD-W minus baseline (Holm over all rows)

| Model | Scheme | Baseline | n | mean diff | median diff | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| LightGBM | seasonal | PSI | 40 | +0.083 | +0.069 | 2.7e-09 | 7.6e-08 |
| LightGBM | seasonal | KS | 40 | +0.071 | +0.057 | 2.5e-10 | 7.7e-09 |
| LightGBM | seasonal | MMD | 40 | +0.009 | +0.011 | 0.0053 | 0.059 |
| LightGBM | seasonal | PD-W | 40 | +0.035 | +0.014 | 1.2e-06 | 2.4e-05 |
| LightGBM | seasonal | AD-rank | 40 | +0.184 | +0.187 | 1.8e-12 | 6.5e-11 |
| LightGBM | seasonal | AD-prof | 40 | +0.026 | +0.040 | 0.0012 | 0.014 |
| LightGBM | global | PSI | 40 | +0.060 | +0.038 | 3.3e-05 | 0.00046 |
| LightGBM | global | KS | 40 | +0.063 | +0.040 | 2.5e-10 | 7.7e-09 |
| LightGBM | global | MMD | 40 | +0.005 | +0.004 | 0.38 | 1 |
| LightGBM | global | PD-W | 40 | +0.049 | +0.036 | 4.3e-07 | 9.5e-06 |
| LightGBM | global | AD-rank | 40 | +0.102 | +0.136 | 3.5e-06 | 6.6e-05 |
| LightGBM | global | AD-prof | 40 | -0.068 | +0.016 | 0.79 | 1 |
| TCN | seasonal | PSI | 40 | +0.065 | +0.060 | 8.2e-08 | 2e-06 |
| TCN | seasonal | KS | 40 | +0.067 | +0.073 | 3.9e-08 | 9.9e-07 |
| TCN | seasonal | MMD | 40 | +0.029 | +0.019 | 1.7e-06 | 3.4e-05 |
| TCN | seasonal | PD-W | 40 | +0.047 | +0.040 | 1.2e-05 | 0.00021 |
| TCN | seasonal | AD-rank | 40 | +0.081 | +0.084 | 1.8e-12 | 6.5e-11 |
| TCN | seasonal | AD-prof | 40 | +0.064 | +0.052 | 5.5e-12 | 1.8e-10 |
| TCN | global | PSI | 40 | +0.005 | +0.002 | 0.62 | 1 |
| TCN | global | KS | 40 | +0.001 | -0.006 | 0.84 | 1 |
| TCN | global | MMD | 40 | -0.039 | -0.032 | 2.3e-07 | 5.2e-06 |
| TCN | global | PD-W | 40 | -0.008 | -0.009 | 0.17 | 1 |
| TCN | global | AD-rank | 40 | -0.066 | -0.022 | 0.06 | 0.48 |
| TCN | global | AD-prof | 40 | -0.059 | -0.035 | 0.012 | 0.1 |
| NBEATSx | seasonal | PSI | 40 | +0.085 | +0.083 | 1.6e-08 | 4.1e-07 |
| NBEATSx | seasonal | KS | 40 | +0.083 | +0.086 | 6.8e-09 | 1.8e-07 |
| NBEATSx | seasonal | MMD | 40 | +0.033 | +0.027 | 1.7e-05 | 0.00025 |
| NBEATSx | seasonal | PD-W | 40 | +0.072 | +0.071 | 1.8e-12 | 6.5e-11 |
| NBEATSx | seasonal | AD-rank | 40 | +0.121 | +0.119 | 1e-10 | 3.2e-09 |
| NBEATSx | seasonal | AD-prof | 40 | +0.044 | +0.040 | 3.8e-10 | 1.1e-08 |
| NBEATSx | global | PSI | 40 | +0.051 | +0.037 | 0.0079 | 0.079 |
| NBEATSx | global | KS | 40 | +0.055 | +0.043 | 8.2e-06 | 0.00015 |
| NBEATSx | global | MMD | 40 | -0.005 | -0.014 | 0.26 | 1 |
| NBEATSx | global | PD-W | 40 | +0.045 | +0.041 | 1.5e-05 | 0.00025 |
| NBEATSx | global | AD-rank | 40 | +0.023 | +0.038 | 0.33 | 1 |
| NBEATSx | global | AD-prof | 40 | -0.068 | -0.042 | 0.00064 | 0.0083 |

## Degradation events: detection within +-14 d, share alarmed before onset, median lead (d)

| Scheme | COVID event | Detector | n events | detected | alarmed before onset | median lead |
|---|---|---|---|---|---|---|
| global | False | AD-W | 547 | 0.16 | 0.07 | -2.0 |
| global | False | AD-prof | 547 | 0.24 | 0.10 | -3.0 |
| global | False | AD-rank | 547 | 0.18 | 0.07 | -1.0 |
| global | False | KS | 547 | 0.25 | 0.11 | -4.0 |
| global | False | MMD | 547 | 0.05 | 0.03 | 3.0 |
| global | False | PD-W | 547 | 0.21 | 0.10 | 0.5 |
| global | False | PSI | 547 | 0.23 | 0.13 | 1.0 |
| global | True | AD-W | 119 | 0.14 | 0.04 | -9.0 |
| global | True | AD-prof | 119 | 0.18 | 0.07 | -7.5 |
| global | True | AD-rank | 119 | 0.04 | 0.03 | 14.0 |
| global | True | KS | 119 | 0.29 | 0.00 | -9.0 |
| global | True | MMD | 119 | 0.21 | 0.00 | -9.0 |
| global | True | PD-W | 119 | 0.26 | 0.08 | -12.0 |
| global | True | PSI | 119 | 0.25 | 0.00 | -9.0 |
| seasonal | False | AD-W | 547 | 0.51 | 0.23 | -1.0 |
| seasonal | False | AD-prof | 547 | 0.61 | 0.31 | 1.0 |
| seasonal | False | AD-rank | 547 | 0.35 | 0.17 | 0.0 |
| seasonal | False | KS | 547 | 0.76 | 0.46 | 7.0 |
| seasonal | False | MMD | 547 | 0.56 | 0.30 | 3.0 |
| seasonal | False | PD-W | 547 | 0.52 | 0.21 | -1.0 |
| seasonal | False | PSI | 547 | 0.91 | 0.64 | 9.0 |
| seasonal | True | AD-W | 119 | 0.78 | 0.29 | -2.0 |
| seasonal | True | AD-prof | 119 | 0.75 | 0.57 | 11.0 |
| seasonal | True | AD-rank | 119 | 0.45 | 0.29 | 5.5 |
| seasonal | True | KS | 119 | 1.00 | 0.79 | 14.0 |
| seasonal | True | MMD | 119 | 0.90 | 0.39 | -3.0 |
| seasonal | True | PD-W | 119 | 0.63 | 0.24 | -3.0 |
| seasonal | True | PSI | 119 | 1.00 | 1.00 | 14.0 |

## Synthetic injections: error ratio post/pre (AD-W rows, seasonal), mean ± SD

| Type | Model | ratio | n |
|---|---|---|---|
| benign_shift | LightGBM | 1.09 ± 0.32 | 240 |
| benign_shift | NBEATSx | 1.39 ± 0.51 | 240 |
| benign_shift | TCN | 1.65 ± 0.72 | 240 |
| level_shift | LightGBM | 2.06 ± 0.69 | 240 |
| level_shift | NBEATSx | 1.89 ± 0.62 | 240 |
| level_shift | TCN | 1.81 ± 0.54 | 240 |
| stale_feed | LightGBM | 1.95 ± 0.97 | 240 |
| stale_feed | NBEATSx | 2.06 ± 1.19 | 240 |
| stale_feed | TCN | 1.97 ± 1.10 | 240 |
| temp_bias | LightGBM | 1.26 ± 0.36 | 239 |
| temp_bias | NBEATSx | 1.30 ± 0.42 | 239 |
| temp_bias | TCN | 1.26 ± 0.34 | 239 |

## Synthetic injections: detection within 28 d, median delay (d), pre-onset false alarms (/14 d), segment AUROC

| Scheme | Type | Detector | n | detected | median delay | pre-onset FA | seg AUROC | post alarm rate |
|---|---|---|---|---|---|---|---|---|
| global | benign_shift | AD-W | 720 | 0.04 | 10.5 | 0.15 | 0.493 | 0.01 |
| global | benign_shift | AD-prof | 720 | 0.18 | 12.0 | 0.34 | 0.582 | 0.04 |
| global | benign_shift | AD-rank | 720 | 0.40 | 9.0 | 0.19 | 0.801 | 0.13 |
| global | benign_shift | KS | 720 | 0.17 | 11.0 | 0.38 | 0.596 | 0.05 |
| global | benign_shift | MMD | 720 | 0.17 | 6.0 | 0.20 | 0.867 | 0.07 |
| global | benign_shift | PD-W | 720 | 0.06 | 8.0 | 0.30 | 0.396 | 0.01 |
| global | benign_shift | PSI | 720 | 0.22 | 9.0 | 0.24 | 0.638 | 0.05 |
| global | level_shift | AD-W | 720 | 0.28 | 10.0 | 0.05 | 0.816 | 0.13 |
| global | level_shift | AD-prof | 720 | 0.28 | 7.0 | 0.31 | 0.711 | 0.10 |
| global | level_shift | AD-rank | 720 | 0.12 | 9.0 | 0.20 | 0.610 | 0.02 |
| global | level_shift | KS | 720 | 0.46 | 12.0 | 0.17 | 0.788 | 0.21 |
| global | level_shift | MMD | 720 | 0.12 | 10.0 | 0.04 | 0.822 | 0.05 |
| global | level_shift | PD-W | 720 | 0.36 | 7.0 | 0.15 | 0.784 | 0.17 |
| global | level_shift | PSI | 720 | 0.52 | 12.0 | 0.10 | 0.772 | 0.23 |
| global | stale_feed | AD-W | 720 | 0.01 | 18.5 | 0.02 | 0.478 | 0.00 |
| global | stale_feed | AD-prof | 720 | 0.08 | 12.5 | 0.20 | 0.539 | 0.01 |
| global | stale_feed | AD-rank | 720 | 0.09 | 12.0 | 0.22 | 0.534 | 0.01 |
| global | stale_feed | KS | 720 | 0.03 | 18.0 | 0.11 | 0.445 | 0.01 |
| global | stale_feed | MMD | 720 | 0.01 | 9.0 | 0.02 | 0.431 | 0.00 |
| global | stale_feed | PD-W | 720 | 0.03 | 5.0 | 0.10 | 0.447 | 0.00 |
| global | stale_feed | PSI | 720 | 0.01 | 10.0 | 0.02 | 0.480 | 0.00 |
| global | temp_bias | AD-W | 720 | 0.03 | 6.0 | 0.06 | 0.432 | 0.01 |
| global | temp_bias | AD-prof | 720 | 0.13 | 9.0 | 0.16 | 0.606 | 0.04 |
| global | temp_bias | AD-rank | 720 | 0.19 | 10.0 | 0.14 | 0.648 | 0.04 |
| global | temp_bias | KS | 720 | 0.10 | 12.0 | 0.17 | 0.409 | 0.03 |
| global | temp_bias | MMD | 720 | 0.05 | 5.0 | 0.06 | 0.432 | 0.03 |
| global | temp_bias | PD-W | 720 | 0.04 | 5.0 | 0.07 | 0.382 | 0.01 |
| global | temp_bias | PSI | 720 | 0.11 | 7.0 | 0.12 | 0.452 | 0.03 |
| seasonal | benign_shift | AD-W | 720 | 0.29 | 10.5 | 0.37 | 0.663 | 0.07 |
| seasonal | benign_shift | AD-prof | 720 | 0.42 | 9.0 | 0.90 | 0.648 | 0.14 |
| seasonal | benign_shift | AD-rank | 720 | 0.60 | 6.0 | 0.48 | 0.816 | 0.30 |
| seasonal | benign_shift | KS | 720 | 0.80 | 6.0 | 2.12 | 0.698 | 0.37 |
| seasonal | benign_shift | MMD | 720 | 1.00 | 4.0 | 0.65 | 0.960 | 0.83 |
| seasonal | benign_shift | PD-W | 720 | 0.17 | 9.0 | 0.40 | 0.524 | 0.05 |
| seasonal | benign_shift | PSI | 720 | 0.87 | 6.0 | 3.10 | 0.644 | 0.39 |
| seasonal | level_shift | AD-W | 720 | 0.80 | 6.0 | 0.57 | 0.898 | 0.50 |
| seasonal | level_shift | AD-prof | 720 | 0.66 | 5.0 | 1.39 | 0.780 | 0.37 |
| seasonal | level_shift | AD-rank | 720 | 0.39 | 9.0 | 0.75 | 0.666 | 0.11 |
| seasonal | level_shift | KS | 720 | 0.98 | 6.0 | 2.61 | 0.850 | 0.70 |
| seasonal | level_shift | MMD | 720 | 0.83 | 6.0 | 1.11 | 0.870 | 0.52 |
| seasonal | level_shift | PD-W | 720 | 0.68 | 6.0 | 0.70 | 0.870 | 0.41 |
| seasonal | level_shift | PSI | 720 | 0.99 | 5.0 | 3.60 | 0.846 | 0.78 |
| seasonal | stale_feed | AD-W | 720 | 0.17 | 10.0 | 0.43 | 0.592 | 0.04 |
| seasonal | stale_feed | AD-prof | 720 | 0.27 | 6.0 | 1.11 | 0.564 | 0.08 |
| seasonal | stale_feed | AD-rank | 720 | 0.27 | 12.0 | 0.56 | 0.556 | 0.05 |
| seasonal | stale_feed | KS | 720 | 0.50 | 10.0 | 1.83 | 0.549 | 0.15 |
| seasonal | stale_feed | MMD | 720 | 0.18 | 3.5 | 0.71 | 0.542 | 0.05 |
| seasonal | stale_feed | PD-W | 720 | 0.13 | 8.0 | 0.53 | 0.534 | 0.03 |
| seasonal | stale_feed | PSI | 720 | 0.70 | 7.0 | 2.88 | 0.540 | 0.24 |
| seasonal | temp_bias | AD-W | 720 | 0.26 | 6.0 | 0.38 | 0.645 | 0.08 |
| seasonal | temp_bias | AD-prof | 720 | 0.39 | 4.0 | 1.23 | 0.619 | 0.14 |
| seasonal | temp_bias | AD-rank | 720 | 0.40 | 8.0 | 0.60 | 0.635 | 0.10 |
| seasonal | temp_bias | KS | 720 | 0.77 | 5.0 | 2.77 | 0.658 | 0.37 |
| seasonal | temp_bias | MMD | 720 | 0.61 | 6.0 | 1.23 | 0.698 | 0.23 |
| seasonal | temp_bias | PD-W | 720 | 0.18 | 4.0 | 0.74 | 0.511 | 0.06 |
| seasonal | temp_bias | PSI | 720 | 0.90 | 5.0 | 3.66 | 0.644 | 0.43 |

## COVID-19: first alarm relative to the lockdown date (days, median over models x seeds), seasonal scheme

| Country | lockdown | PSI | KS | MMD | PD-W | AD-W | AD-rank | AD-prof |
|---|---|---|---|---|---|---|---|---|
| AT | 2020-03-16 | -21 (1.00) | -21 (1.00) | +5 (1.00) | +27 (0.67) | +28 (0.93) | +4 (0.80) | +16 (0.27) |
| BE | 2020-03-18 | -21 (1.00) | -21 (1.00) | -21 (1.00) | -21 (1.00) | -21 (1.00) | -3 (0.93) | -21 (1.00) |
| DE | 2020-03-22 | -16 (1.00) | +10 (1.00) | +23 (1.00) | +22 (1.00) | +22 (1.00) | +4 (0.80) | -4 (1.00) |
| ES | 2020-03-15 | -21 (1.00) | -21 (1.00) | -21 (1.00) | -17 (1.00) | +4 (1.00) | +33 (0.80) | -21 (1.00) |
| FR | 2020-03-17 | -21 (1.00) | -21 (1.00) | -21 (1.00) | -21 (1.00) | +4 (1.00) | +34 (0.87) | -2 (1.00) |
| GB | 2020-03-24 | -19 (1.00) | -11 (1.00) | +15 (1.00) | +12 (1.00) | +5 (1.00) | +17 (0.87) | -11 (1.00) |
| IT | 2020-03-10 | -21 (1.00) | -21 (1.00) | +10 (1.00) | +25 (1.00) | +14 (1.00) | +30 (0.53) | +7 (1.00) |
| NL | 2020-03-16 | -21 (1.00) | -21 (1.00) | -21 (1.00) | +25 (1.00) | +8 (1.00) | +15 (1.00) | -4 (1.00) |
