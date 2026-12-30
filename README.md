# slide-qc

**Live demo:** https://digital-pathology-image-qc.vercel.app

Checks a pathology image before a computer scores it: **pass**, **review** or **reject**, with reasons.
Then measures how far a Ki-67 score moves when the image is damaged by a known amount.

> **Research demo, not a diagnostic tool.** Not validated. Do not use it for patient care.

![One Ki-67 tile four ways. Orange cells are flagged as too dark, pink as blurred, blue as pen ink](results/example.png)

## Start here

| You want to | Go to |
|---|---|
| Learn the topic from zero | [docs/lesson.md](docs/lesson.md) |
| See every number | [results/metrics.md](results/metrics.md) |
| Put the web demo online | [DEPLOY.md](DEPLOY.md) |
| Check the source links | [docs/sources.md](docs/sources.md) |
| See what is done and what is not | [STATUS.md](STATUS.md) |

## What we found

**1. Ugly is not the same as harmful.** On 94 tiles with simulated damage, a 20% colour cast moved the Ki-67 index by
0.8 points. A tissue fold over a quarter of the tile moved it by 7.5 points.

![Average change of the index for ten defects](results/defects.png)

**2. The check helps, but it is not reliable.** It held back 81% of the damaged tiles whose index moved by more than 5
points, 42% of those whose index moved less, and 9% of the untouched ones. The first version of the rules managed 60% and 49%.

**3. Do not normalize the stain before a Ki-67 score.** Macenko normalization raised the average error from 6.3 to 14.0 points.
The same tiles got an average index of 12% or 34%, depending on the reference image.

![Average index of the same tiles with different reference images](results/normalization.png)

**4. On real defects** (H&E patches from one hospital) it flags most blur and folds, about half of the damaged tissue, and no air bubbles.

![Share of real defects flagged](results/real_defects.png)

**5. Five real scanners** gave nucleus counts that differed by 8% for the same H&E tissue. Reinhard normalization cut that to 2% and Macenko to 4%, so normalization suits H&E.

## Which results come from real defects?

| Result | Images | Defect |
|---|---|---|
| Score shift and warning rates | 94 Ki-67 tiles, 46 versions each | **simulated** |
| Stain normalization on Ki-67 | the same kind of tiles, untouched and with simulated stain change | mostly **simulated** |
| Blur, fold, blood, damage, bubble | 1,628 patches (HistoArtifacts) | **real** |
| Out of focus, pen marks | 388 patches (TCGA@Focus) | **real** |
| Scanner differences | 120 fields on five scanners (SCORPION) | **real** |

## Limits

- The Ki-67 score itself is off by 6.2 points on average on 598 untouched tiles. That is more than most of the defects change it.
- Small tiles from one Ki-67 dataset. Its file names suggest that the 47 test regions are places on very few slides, so the
  results may not hold for other patients. No whole slides. No pathologist has reviewed the results.
- Air bubbles and red pen are not detected. Mild or patchy blur is often missed.
- Limits for "too pale" and "too dark" fit this dataset and must be set again for another laboratory.

## Run it

Needs Python 3.10 or newer. Node.js is used by one group of tests, which is skipped without it.

```bash
pip install -e ".[dev]"
python -m slideqc web/samples/ki67_15.png --overlay checked.png
python -m slideqc web/samples/real_blur.png --stain he
pytest
```

Web demo on your computer:

```bash
python -m http.server 8000 --directory web
```

Then open http://localhost:8000.

To repeat the study, get the data as described in [data/README.md](data/README.md) and follow [scripts/README.md](scripts/README.md).

## Folders

| Folder | Content |
|---|---|
| [docs](docs) | Lesson and sources |
| [src](src) | The Python package `slideqc` |
| [web](web) | The web demo. Static files, runs in the browser |
| [scripts](scripts) | The studies |
| [data](data) | Where the public datasets come from |
| [results](results) | Numbers and figures made by the scripts |
| [tests](tests) | Automatic tests |

## Data and credit

Images are CC BY 4.0: [DeepLIIF](https://zenodo.org/records/4751737) (Ghahremani et al., 2022),
[HistoArtifacts](https://zenodo.org/records/10809442) (Kanwal, 2024), [SCORPION](https://zenodo.org/records/16517924) (Ryu et al., 2025),
[TCGA@Focus](https://zenodo.org/records/3910757) and [FocusPath](https://zenodo.org/records/3926181) (Hosseini and colleagues).
The Ki-67 score in `src/slideqc/ki67` comes from [digital-pathology-ki67](https://github.com/0-mostafa-rezaee-0/digital-pathology-ki67). No patient-identifying data is included.

## Part of a series

One of eight research demos on digital scores in cancer pathology. All of them are on [one page](https://digital-pathology-score.vercel.app).
