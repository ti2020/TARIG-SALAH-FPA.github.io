# Tarig Salah: financial modelling portfolio

Live site: https://ti2020.github.io/TARIG-SALAH-FPA.github.io/

Financial model case studies by Tarig Salah, Advanced Financial Modeler (FMI) and CMA, Riyadh.
Each model is presented the way a reviewer checks it: the question it answers, the model
map, key assumptions, scenario outputs, and the integrity checks it passes.

## How this repository works

One source feeds everything:

| Source | Builds |
| --- | --- |
| `data/profile.json` | CV, one-page resume and LinkedIn text for each target role (`tools/build.py` -> `cv/`) and the website's about and experience sections |
| `data/models/*.json` | One case-study page per model (`tools/build_site.py` -> `models/`) |
| `data/i18n/ar.json` | Arabic pages (`ar/`) |

```
python3 tools/build.py        # CVs and resumes
python3 tools/build_site.py   # website
```

See `PROFILE_GUIDE.md` for editing details.
