# Sources

Each link was opened between 29 and 30 December 2026. One line says what it supports. Numbers were
copied from the page; check the wording there before you quote it.

## Checking slide quality with software

- [HistoQC (Janowczyk et al., 2019)](https://pmc.ncbi.nlm.nih.gov/articles/PMC6552675): open tool that finds artefact-free regions. 450 TCGA breast slides; agreement with two experts 94% and 97%, expert against expert 96%.
- [HistoQC on kidney biopsies (Chen et al.)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8392148): 1,814 slides, about 9% unsuitable for computation. Reader agreement (Gwet's AC1) rose from 0.43-0.59 to 0.79-0.93 with the tool.
- [PathProfiler (Haghighat et al., 2022)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8943120): predicts usability, focus and stain quality; about 10-11% of slides in two prostate cohorts predicted unusable.
- [GrandQC (Weng et al., 2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11649692/): deep-learning artefact segmentation. Artefacts caused false tumour calls in 7 colorectal and 18 lung regions, and none after masking.
- [GrandQC code](https://github.com/cpath-ukk/grandqc): the tool's licence is CC BY-NC-SA 4.0, so it is not free for commercial use.

## What image defects do to algorithms

- [Quality control stress test (Schömig-Markiefka et al., 2021)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8592835): prostate cancer model. Slight blur that pathologists accept already made it miss tumour patches. The model "fails silently".
- [Stress test of three models (Wang et al., 2021)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8721870): folds, stain changes and marker lines hurt kidney segmentation most.
- [HER2 scores under blur and compression](https://pmc.ncbi.nlm.nih.gov/articles/PMC5609390): the automated HER2 score fell as blur, compression and illumination rose.
- [ConvFocus (Kohlberger et al., 2019)](https://arxiv.org/abs/1901.04619v1): a metastasis detector got steadily worse as slides went out of focus.
- [Ki-67 and JPEG2000 (Konsti et al., 2012)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3375185): strong compression hardly changed the Ki-67 result; lost resolution did. Agreement stayed above 98% up to 1:50 compression.
- [Compression and nuclei segmentation (Chen et al., 2020)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7113072/): three deep-learning tasks kept about 95% of performance at 85% compression.

## Ki-67 before the computer

- [International Ki67 Working Group (Nielsen et al.)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8487652): handling of tissue; use Ki-67 for care only at 5% or less, or 30% or more; automated scoring is still investigational.
- [Section thickness (McCampbell et al., 2019)](https://www.pubmed.gov/29084061/): thicker slices stain more strongly, which can change what counts as positive.
- [Ki-67 across 14 laboratories (Rimm et al., 2019)](https://escholarship.org/content/qt8dw0g4t1/qt8dw0g4t1.pdf): 7 scanners and 10 software platforms; reproducibility (ICC) 0.83 for average scores and 0.63 for hot-spot scores.
- [Scanner and threshold effects in QuPath (Bankhead, 2022)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9324951/): changing the threshold or the scanner can substantially change the result.

## Focus measures

- [Variants of the Laplacian and Tenengrad (Pech-Pacheco et al., 2001)](https://limnologia.net/documentos/limnetica/limnetica-20-1-p-143.pdf): compares classic focus measures.
- [Focus measures in microscopy (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12115465/): Laplacian-type measures are sensitive but weak against noise.
- [Why the popular threshold of 100 is not universal](https://pyimagesearch.com/2015/09/07/blur-detection-with-opencv/): the tutorial behind it says to tune it for each dataset.

## Stain normalization

- [Reinhard et al., 2001](https://users.cs.northwestern.edu/~bgooch/PDFs/ColorTransfer.pdf): match the mean and spread of colours to a reference.
- [Macenko et al., 2009](https://www.cs.unc.edu/~mn/sites/default/files/macenko2009.pdf): find the two stain colours, then scale each stain to a common maximum. Tested on H&E.
- [Tellez et al., 2019](https://arxiv.org/pdf/1902.06543): in training deep networks for H&E, colour augmentation matters most; the best result needed no normalization.
- [Wölflein et al.](https://arxiv.org/abs/2311.11772v4): over 10,000 training runs; leaving out normalization did not reduce performance.
- [Benchmark on slides from 66 laboratories](https://arxiv.org/html/2506.19106v1): compares normalization methods on H&E; Reinhard ranked above Macenko.
- [DAB calibration with beads (Ohnishi et al., 2023)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11090401/): an alternative for IHC. A calibrator stained next to the tissue gives a physical reference.

## Rules and products

- [CAP guideline on validating whole slide imaging (2021 update)](https://meridian.allenpress.com/aplm/article-pdf/146/4/440/3030324/i1543-2165-146-4-440.pdf): at least 60 cases per use; look into it when agreement is below 95%. It covers viewing by pathologists, not AI.
- [FDA guidance on whole slide imaging devices (2016)](https://fda.gov/media/90791/download): what makers must show about focus, colour and compression.
- [Aperio iQC DX, FDA review K253561](https://www.accessdata.fda.gov/cdrh_docs/reviews/K253561.pdf): a cleared AI tool that flags artefacts in H&E and IHC slides. Out-of-focus sensitivity 93.67%, specificity 98.44% on 924 slides.
- [ArteraAI Prostate, FDA review DEN240068](https://www.accessdata.fda.gov/cdrh_docs/reviews/DEN240068.pdf): the pathologist checks that the image is not blurry and has no defects before the AI result counts.
- [FDA class for pathology AI, 21 CFR 864.3750](https://www.federalregister.gov/documents/2023/02/02/2023-02141/medical-devices-hematology-and-pathology-devices-classification-of-the-software-algorithm-device-to): labels must say when the device may fail, for example with poor image quality.
- [AIM-NASH qualification opinion, EMA (2025)](https://www.ema.europa.eu/en/documents/other/qualification-opinion-artificial-intelligence-based-measurement-non-alcoholic-steatohepatitis-histology-liver-biopsies-determine-disease-activity-nash-mash-clinical-trials_en.pdf): one scanner model at 40x, and a pathologist confirms that the image can be evaluated.

## Data used here (all CC BY 4.0)

- [DeepLIIF](https://zenodo.org/records/4751737): Ki-67 tiles with every nucleus annotated. Ghahremani et al., Nature Machine Intelligence, 2022.
- [HistoArtifacts](https://zenodo.org/records/10809442): patches with real blur, folds, blood, bubbles and damage. Neel Kanwal; described in [this paper](https://ar5iv.labs.arxiv.org/html/2403.07743).
- [SCORPION](https://zenodo.org/records/16517924): the same tissue on five scanners. Ryu et al., 2025, [paper](https://arxiv.org/html/2507.20907v1).
- [TCGA@Focus](https://zenodo.org/record/3910757): patches labelled in focus or out of focus, some with pen marks. Hosseini and colleagues.
- [FocusPath](https://zenodo.org/records/3926181): the same place photographed at 16 focus depths. Hosseini and colleagues.

## Not found

No published study was found that measures the Ki-67 index against graded blur, or that tests Reinhard or
Macenko normalization on a Ki-67 index. This was a limited search, not proof that none exists.
