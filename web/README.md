# web

The demo. Static files, no build step and no server: everything runs in the visitor's browser.

| File | What it does |
|---|---|
| `index.html`, `style.css`, `app.mjs` | the page |
| `controls.mjs` | names, ranges and explanations of the defects |
| `chart.mjs` | the study chart |
| `worker.mjs` | runs the slow steps in the background |
| `qc.mjs`, `degrade.mjs`, `ihc.mjs` | the Python steps in JavaScript |
| `thresholds.json`, `params.json`, `study.json` | made by `scripts/build_web.py`, do not edit |
| `vercel.json` | security headers |

Try it: `python -m http.server 8000 --directory web`, then open http://localhost:8000.
