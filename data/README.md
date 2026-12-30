# data

No images are stored here. The eight demo images are in [web/samples](../web/samples). The studies need the
full datasets, which are free downloads under CC BY 4.0. Put them in `data/full/` (ignored by git), or set
`SLIDEQC_DATA` to another folder.

| Folder in `data/full/` | Source | What was used |
|---|---|---|
| `DeepLIIF_Testing_Set/` | [Zenodo 4751737](https://zenodo.org/records/4751737) | all 598 tiles from 47 regions |
| `DeepLIIF_Training_Set/` | same record | 220 original tiles from 21 other regions, to set rules. The files whose names end in extra numbers, `neg` or `empty` are altered copies and were left out |
| `SCORPION_dataset/` | [Zenodo 16517924](https://zenodo.org/records/16517924) | slides 1-24 to set rules, 25-48 to test |
| `histoartifacts/` | [Zenodo 10809442](https://zenodo.org/records/10809442) | from the 40x part: up to 400 patches per class for training, 120 for validation, 300 for test. Files are renamed `split__class__original.png` |
| `focuspath/`, `focuspath_info.xlsx` | [Zenodo 3926181](https://zenodo.org/records/3926181) | 45 places on 9 slides, every second focus depth |
| `tcga_focus/` | [Zenodo 3910757](https://zenodo.org/records/3910757) | one random patch from 200 in-focus and 200 out-of-focus slides, plus 42 out-of-focus slides with pen marks. The path is kept in the file name with `__` for `/` |
| `tcga_marker/` | same record | up to 4 patches from each of the 42 slides with pen marks |
| `painted/` | [Hugging Face umich-fatml](https://huggingface.co/datasets/umich-fatml/wsi-artifact-tiling-data), TCGA open-access terms | 3 slides with **painted-on** pen, folds and blur |
| `dinov2s.onnx` | [Hugging Face Xenova/dinov2-small](https://huggingface.co/Xenova/dinov2-small), Apache 2.0 | only for `scripts/deep_features.py` |

The large zip files on Zenodo do not have to be downloaded whole: the site answers HTTP range requests, so
single files can be read from the archive.

None of these datasets holds patient names or other direct identifiers.
