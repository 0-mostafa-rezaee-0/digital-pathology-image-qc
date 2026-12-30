# Results

Made by `scripts/summary.py` and `scripts/report.py`. Do not edit by hand.
Square brackets hold 95% bootstrap intervals that resample whole tissue regions or slides.

## 1. Untouched Ki-67 tiles (real images)

598 tiles from 47 regions. The score is off by 6.2 points on average [5.3 to 7.4], with a bias of +2.3.

| Call | Tiles | Average error, points |
|---|---|---|
| pass | 558 | 6.1 |
| review | 32 | 7.7 |
| reject | 8 | 3.9 |

The held-back tiles are not clearly worse than the passed ones. This dataset was already selected by its authors, so it holds few bad images.

## 2. Damaged Ki-67 tiles (simulated, 94 tiles)

| Defect | Amount | Average change [95%] | 90th percentile | Bias | Moved > 5 points | Nuclei found | Held back | Rejected |
|---|---|---|---|---|---|---|---|---|
| Out of focus | 0.5 (sigma, px) | 0.4 [0.3 to 0.5] | 1.1 | -0.1 | 0% | 100% | 10% | 1% |
| Out of focus | 1 (sigma, px) | 0.7 [0.6 to 0.9] | 1.6 | -0.4 | 0% | 99% | 18% | 3% |
| Out of focus | 1.5 (sigma, px) | 1.0 [0.8 to 1.2] | 2.7 | -0.4 | 0% | 97% | 26% | 4% |
| Out of focus | 2 (sigma, px) | 1.2 [1.0 to 1.4] | 3.3 | -0.5 | 1% | 95% | 71% | 7% |
| Out of focus | 3 (sigma, px) | 1.7 [1.5 to 2.0] | 3.7 | -0.4 | 4% | 89% | 100% | 95% |
| Out of focus | 4 (sigma, px) | 2.1 [1.6 to 2.5] | 4.5 | -0.6 | 7% | 83% | 100% | 100% |
| Out of focus | 6 (sigma, px) | 2.6 [2.1 to 3.0] | 5.2 | -0.7 | 14% | 72% | 100% | 100% |
| Partly out of focus | 10 (% of tile) | 0.7 [0.6 to 0.9] | 1.7 | -0.1 | 0% | 98% | 12% | 0% |
| Partly out of focus | 25 (% of tile) | 1.1 [1.0 to 1.3] | 2.3 | -0.3 | 2% | 95% | 33% | 3% |
| Partly out of focus | 50 (% of tile) | 1.7 [1.5 to 2.0] | 3.6 | -0.3 | 3% | 89% | 100% | 5% |
| Partly out of focus | 75 (% of tile) | 1.9 [1.6 to 2.3] | 4.1 | -0.2 | 5% | 84% | 100% | 57% |
| JPEG compression | 20 (100 - quality) | 0.6 [0.5 to 0.8] | 1.6 | -0.2 | 0% | 100% | 13% | 0% |
| JPEG compression | 40 (100 - quality) | 0.7 [0.6 to 0.9] | 1.6 | -0.0 | 0% | 100% | 12% | 0% |
| JPEG compression | 60 (100 - quality) | 0.9 [0.7 to 1.1] | 2.0 | -0.1 | 0% | 100% | 12% | 0% |
| JPEG compression | 80 (100 - quality) | 1.1 [0.9 to 1.4] | 2.5 | -0.1 | 2% | 100% | 13% | 0% |
| JPEG compression | 90 (100 - quality) | 1.7 [1.4 to 2.0] | 3.7 | +1.0 | 4% | 104% | 100% | 0% |
| JPEG compression | 95 (100 - quality) | 6.2 [5.0 to 7.3] | 13.6 | +5.4 | 54% | 100% | 100% | 1% |
| Stain strength | -60 (% stain change) | 6.6 [5.1 to 8.3] | 16.0 | -6.5 | 40% | 87% | 100% | 18% |
| Stain strength | -40 (% stain change) | 3.5 [2.6 to 4.4] | 8.1 | -3.1 | 20% | 92% | 79% | 2% |
| Stain strength | -20 (% stain change) | 1.7 [1.4 to 2.1] | 3.6 | -1.3 | 4% | 97% | 34% | 1% |
| Stain strength | 20 (% stain change) | 1.6 [1.3 to 1.9] | 3.5 | +1.1 | 5% | 102% | 11% | 0% |
| Stain strength | 40 (% stain change) | 2.4 [2.1 to 2.8] | 5.1 | +2.1 | 11% | 104% | 23% | 1% |
| Stain strength | 80 (% stain change) | 4.9 [4.1 to 5.8] | 9.8 | +4.7 | 34% | 106% | 69% | 3% |
| Colour cast | -20 (% colour cast) | 1.2 [0.9 to 1.6] | 3.1 | -1.1 | 3% | 100% | 7% | 0% |
| Colour cast | -10 (% colour cast) | 0.1 [0.0 to 0.1] | 0.3 | -0.0 | 0% | 100% | 10% | 0% |
| Colour cast | 10 (% colour cast) | 0.1 [0.1 to 0.2] | 0.4 | -0.0 | 0% | 100% | 10% | 0% |
| Colour cast | 20 (% colour cast) | 0.8 [0.6 to 1.2] | 2.3 | +0.7 | 2% | 100% | 10% | 0% |
| Dark scan | 10 (% darker) | 0.1 [0.0 to 0.2] | 0.3 | +0.0 | 0% | 100% | 9% | 0% |
| Dark scan | 20 (% darker) | 0.1 [0.1 to 0.2] | 0.6 | -0.0 | 0% | 100% | 10% | 0% |
| Dark scan | 40 (% darker) | 0.2 [0.1 to 0.3] | 0.6 | +0.1 | 1% | 100% | 100% | 100% |
| Pen mark | 5 (% of tile) | 1.8 [1.4 to 2.2] | 5.0 | -1.1 | 11% | 100% | 52% | 0% |
| Pen mark | 10 (% of tile) | 2.3 [1.9 to 2.7] | 5.1 | -0.7 | 12% | 94% | 100% | 0% |
| Pen mark | 25 (% of tile) | 3.6 [3.0 to 4.3] | 8.2 | -1.9 | 26% | 86% | 100% | 11% |
| Pen mark | 50 (% of tile) | 5.0 [4.0 to 6.0] | 12.8 | -4.8 | 36% | 98% | 100% | 97% |
| Tissue fold | 5 (% of tile) | 2.4 [1.9 to 3.0] | 5.8 | +1.9 | 14% | 104% | 6% | 0% |
| Tissue fold | 10 (% of tile) | 3.5 [2.8 to 4.1] | 7.2 | +3.3 | 28% | 103% | 11% | 0% |
| Tissue fold | 25 (% of tile) | 7.5 [6.2 to 8.8] | 14.3 | +7.3 | 61% | 109% | 94% | 0% |
| Tissue fold | 50 (% of tile) | 12.8 [11.1 to 14.6] | 23.2 | +12.8 | 81% | 119% | 100% | 10% |
| Air bubble | 5 (% of tile) | 1.1 [0.9 to 1.3] | 2.2 | -0.1 | 1% | 94% | 9% | 0% |
| Air bubble | 10 (% of tile) | 1.9 [1.6 to 2.3] | 4.1 | -0.4 | 4% | 89% | 11% | 0% |
| Air bubble | 25 (% of tile) | 2.9 [2.4 to 3.6] | 6.9 | -0.6 | 19% | 72% | 18% | 0% |
| Air bubble | 50 (% of tile) | 4.8 [4.0 to 5.6] | 10.6 | +0.6 | 38% | 48% | 100% | 0% |
| Missing tissue | 25 (% of tile) | 2.6 [2.1 to 3.2] | 6.1 | -1.2 | 14% | 86% | 17% | 0% |
| Missing tissue | 50 (% of tile) | 4.5 [3.7 to 5.3] | 10.0 | -1.7 | 33% | 61% | 72% | 0% |
| Missing tissue | 75 (% of tile) | 6.2 [5.0 to 7.4] | 12.9 | -1.6 | 45% | 39% | 99% | 0% |
| Missing tissue | 90 (% of tile) | 8.4 [6.6 to 10.3] | 17.6 | -2.6 | 57% | 23% | 100% | 3% |

### Does the check hold back the right images?

Damaged images only, from tiles that passed before the damage. Version 1 and version 2 were tested on different tiles from the same regions.

| | Version 1 | Version 2 |
|---|---|---|
| Untouched tiles held back | 4% | 9% |
| Index moved > 5 points: held back | 60% of 697 | 81% of 628 [77.7 to 84.3] |
| Index moved less: held back | 49% | 42% [40.1 to 44.1] |

Harmful images that version 2 let pass, by defect:

| Defect | Harmful images | Passed anyway |
|---|---|---|
| Out of focus | 25 | 0 |
| Partly out of focus | 10 | 2 |
| JPEG compression | 53 | 2 |
| Stain strength | 103 | 27 |
| Colour cast | 5 | 5 |
| Dark scan | 1 | 0 |
| Pen mark | 77 | 8 |
| Tissue fold | 164 | 40 |
| Air bubble | 57 | 19 |
| Missing tissue | 133 | 18 |

### Does leaving out the flagged cells help?

Average distance to the index of the undamaged tile, in points.

| Defect | Images | Score everything | Usable cells only | Usable cells, against the undamaged tile in the same cells | Images helped |
|---|---|---|---|---|---|
| Partly out of focus | 263 | 1.6 | 4.0 | 1.4 | 17% |
| Pen mark | 352 | 3.3 | 4.6 | 1.9 | 38% |
| Tissue fold | 229 | 9.0 | 4.9 | 4.6 | 76% |

## 3. Stain normalization on Ki-67 (94 tiles)

Average error against the annotation, in points. Reinhard and Macenko were run with three reference tiles (annotated index 6%, 15% and 35%).

| Image | No normalization | White balance | Reinhard | Macenko |
|---|---|---|---|---|
| Untouched | 6.3 [5.0 to 8.1] | 6.3 [4.9 to 8.1] | 11.2 [8.5 to 14.4] | 14.0 [10.5 to 18.0] |
| Stain 40% weaker (simulated) | 5.4 [4.0 to 7.2] | 5.4 [4.0 to 7.1] | 8.4 [6.8 to 10.7] | 13.6 [10.3 to 17.5] |
| Stain 40% stronger (simulated) | 7.4 [5.9 to 9.2] | 7.4 [5.9 to 9.2] | 12.8 [9.7 to 16.3] | 14.1 [10.5 to 18.3] |
| Colour cast 20% (simulated) | 6.6 [5.2 to 8.5] | 6.6 [5.1 to 8.4] | 9.2 [7.1 to 11.8] | 14.2 [10.7 to 18.2] |

Average index of the same untouched tiles for each reference: No normalization 20.7%; White balance 20.6%; Reinhard 15.9%, 24.9%, 32.6%; Macenko 11.5%, 29.8%, 33.6%.

## 4. Five real scanners (120 H&E fields from 24 slides, SCORPION)

Spread of the nucleus count for the same tissue on five scanners (coefficient of variation).

| Method | Fields | Spread [95%] | AT2 | DP200 | GT450 | P1000 | Philips |
|---|---|---|---|---|---|---|---|
| No normalization | 120 | 7.8% [6.6 to 9.0] | +7% | +6% | -4% | +1% | -9% |
| White balance | 120 | 7.7% [6.6 to 8.9] | +7% | +6% | -4% | +1% | -9% |
| Reinhard | 120 | 2.5% [2.2 to 2.9] | +0% | -1% | +1% | +0% | -1% |
| Macenko | 120 | 3.9% [3.2 to 4.8] | +1% | -0% | -1% | -0% | +1% |

Scanner columns: average difference from the mean of the five. No annotation exists for these images, so this shows agreement and not accuracy.

| | AT2 | DP200 | GT450 | P1000 | Philips |
|---|---|---|---|---|---|
| Fields passed | 119 of 120 | 119 of 120 | 120 of 120 | 120 of 120 | 120 of 120 |
| Raw fine detail, log10 | -2.86 | -2.94 | -3.52 | -3.18 | -3.60 |
| Focus measure used here | -1.13 | -1.14 | -1.12 | -1.12 | -1.15 |

## 5. Real defects (H&E)

A patch counts as flagged when at least half of its cells are.

| HistoArtifacts, test part | Patches | Flagged | as too dark | as blurred |
|---|---|---|---|---|
| No defect | 300 | 5% | 5% | 0% |
| Blur | 300 | 97% | 17% | 87% |
| Fold | 128 | 91% | 84% | 22% |
| Blood | 300 | 79% | 79% | 0% |
| Damaged tissue | 300 | 46% | 39% | 2% |
| Air bubble | 300 | 0% | 0% | 0% |

| TCGA@Focus | Patches | Flagged | as blurred | as ink | At least one blurred cell |
|---|---|---|---|---|---|
| In Focus | 147 | 5% | 0% | 0% | 13% |
| Out of Focus | 142 | 37% | 9% | 1% | 79% |
| Out of focus, with real pen marks | 99 from 27 slides | 84% | 0% | 51% | |

In 77% of the pen patches at least one block was called ink. 186 of 601 sampled files are entirely black in the published archive and were left out. The focus measure alone separates blurred from sharp patches with an AUC of 0.78.

FocusPath: real focus depth, 0 is sharp. These images helped to choose the focus measure, so this is not an independent test.

| Distance from focus | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 or more |
|---|---|---|---|---|---|---|---|---|
| Images | 21 | 48 | 42 | 47 | 41 | 47 | 39 | 75 |
| Called blurred | 5% | 15% | 40% | 47% | 90% | 94% | 97% | 97% |

Painted-on pen (simulated by the authors of that dataset, and seen while the ink rule was made):

| Slide | Pen cells found | Other cells called pen |
|---|---|---|
| 7KA2QF | 813 of 836 | 0 of 3684 |
| C4M9TD | 124 of 124 | 0 of 845 |
| V8R3XN | 99 of 99 | 0 of 1379 |

## 6. Experiment: a pretrained network

DINOv2-small, frozen, with a linear classifier trained on 2,400 HistoArtifacts patches. Not part of the tool.

| Recall | No defect | Blur | Blood | Air bubble | Damaged tissue | Fold | Defect or not |
|---|---|---|---|---|---|---|---|
| validation (712) | 77% | 56% | 87% | 54% | 47% | 92% | 88% |
| test (1628) | 88% | 91% | 96% | 69% | 77% | 72% | 91% |

On images from other laboratories with no known defect it raised false alarms: 36% of 300 Ki-67 crops and 14% of 240 SCORPION crops.
