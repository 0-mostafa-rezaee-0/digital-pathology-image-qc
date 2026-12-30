# scripts

| Script | What it does | Time on 4 cores |
|---|---|---|
| `study_ki67.py` | 598 tiles as they are, then 94 tiles with 46 kinds of damage | about 15 min |
| `study_real_defects.py` | real blur, folds, blood, bubbles, damage and pen marks | about 3 min |
| `study_normalization.py` | stain normalization on Ki-67 tiles and on five scanners | about 15 min |
| `deep_features.py` | the same defects with a pretrained network | about 6 min |
| `summary.py` | `results/raw` to `results/metrics.json` | seconds |
| `report.py` | `results/metrics.json` to `results/metrics.md` and the figures | seconds |
| `build_web.py` | settings, sample images and study numbers for the web demo | seconds |

The first four need the datasets in [data](../data/README.md) and `pip install -e ".[study]"`. The last three run
on the raw results in this repository. `report.py` also needs matplotlib, which the `study` extra installs.
