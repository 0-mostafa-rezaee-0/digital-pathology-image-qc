# Status

Last updated: 30 December 2026

## Done

- Quality check for Ki-67 and H&E image tiles: pass, review or reject, with reasons and flagged cells.
- Ten simulated defects, tested on 94 Ki-67 tiles that were not used to set the rules.
- Tests on real defects from two datasets and on five real scanners.
- Stain normalization study.
- Web demo that gives the same measurements and calls as the Python code.
- Lesson, sources, deploy instructions and automatic tests.

## Not tested

- **The page has not been opened in a real browser.** Its logic was run against a small stand-in: choosing
  an image, moving the slider, changing the defect and the stain. The layout, dark mode, the phone view, the
  browser's JPEG encoder and the Vercel security policy still need a look by eye.
- Deployed at https://digital-pathology-image-qc.vercel.app.
- Whole slides, other laboratories for Ki-67, and other markers. The Ki-67 regions seem to come from very few slides.
- Real folds, bubbles or blur in **Ki-67** tiles. The real defects used here are all in H&E.
- No pathologist has looked at the results.

## Known weak points

- Air bubbles and red pen marks are not detected. Mild or patchy blur is often missed.
- The rules were revised once after a first test. The second test used new tiles, but from the same tissue regions.
- The two versions are therefore not a fully independent comparison.

## Good next steps

1. Open the page on a computer and a phone, then deploy.
2. Score whole slides, where leaving out bad areas should help more than in small tiles.
3. Add a small trained detector for bubbles and damage, and test it on images from another hospital.
4. Compare with HistoQC, the best-known open tool, on the same images.
