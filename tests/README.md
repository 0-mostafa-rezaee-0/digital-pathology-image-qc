# tests

Run `pytest` in the project folder. The tests draw their own images, so they need no downloads.

| File | Checks |
|---|---|
| `test_features.py` | the measurements react to blur, ink and compression, and not to stain strength |
| `test_degrade.py` | the defects cover the area they promise |
| `test_decide.py` | calls, reasons, command line, normalization |
| `test_web_parity.py` | the browser code gives the same numbers and calls as Python (needs Node.js) |
| `test_web_page.py` | the page, its script and its files fit together; quoted numbers match the results |
| `test_results.py` | the numbers in the README and the lesson match `results/metrics.json` |
| `helpers.py`, `run_web.mjs`, `page_stub.mjs` | used by the tests |
