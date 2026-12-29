# load-attribution-drift

Code and results of the article *Attribution Drift as a Label-Free Early Warning of Performance Degradation in Smart-Grid Load Forecasting*.

The study tests whether drift in feature attributions gives an early, label-free warning that a load-forecasting model is degrading.

## Contents

| Path | Content |
|---|---|
| `src/attrdrift/` | features, models, attributions, drift scores and evaluation |
| `scripts/` | aggregation, false-alarm matching and figures |
| `configs/main_run.env` | the 120 experimental units |
| `results/agg/` | aggregated tables and per-unit metrics |
| `docs/RESULTS.md` | trace of the reported values |

## Installation

```
pip install -r requirements.txt
```

## Data

No dataset is redistributed here. Obtain the data from the owners, under their own terms:

- Open Power System Data time series, version 2020-10-06 (https://data.open-power-system-data.org/time_series/2020-10-06/)
- ERA5 temperature from the Open-Meteo archive API (https://open-meteo.com)

## Use

```
export PYTHONPATH=src
python -m attrdrift.run --country DE --model lgbm --seed 0 --data data --out out
# repeat for the units in configs/main_run.env, then
python scripts/aggregate.py out results/agg
```

## Archive

Trained models and run outputs are held on Zenodo under the reserved DOI 10.5281/zenodo.25410289. The record is restricted until the article is published.

## Notes on provenance

This is a cleaned release of the development repository. Commit and branch identifiers in the documents and result files (for example `r/<run>`) refer to that repository, and the dates of any pre-registered plan rest on its history. Working notes, job-control scripts and upload scripts were removed, and result uploads were replaced by local storage. The methods and the reported results were not changed.

## Licence

The code is released under the MIT licence (see `LICENSE`). Datasets and third-party pretrained models keep their own licences.
