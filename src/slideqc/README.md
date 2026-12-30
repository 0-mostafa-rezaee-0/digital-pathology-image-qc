# slideqc

| File | What it does |
|---|---|
| `features.py` | Cuts the image into 128 px cells and measures each one |
| `decide.py` | Turns measurements into pass, review or reject, with reasons |
| `thresholds.json` | Every limit in one place, separate for Ki-67 and H&E |
| `run.py` | Checks a Ki-67 tile, scores it, and scores it again without the flagged cells |
| `degrade.py` | Ten ways to damage an image by a known amount |
| `normalize.py` | White balance, Reinhard and Macenko |
| `nuclei_he.py` | Counts nuclei in H&E, for the scanner study |
| `overlay.py` | Draws the flagged cells |
| `ground_truth.py` | Reads the DeepLIIF annotations |
| [`ki67/`](ki67) | The Ki-67 score |
| `__main__.py` | Command line |
