# One place to update everything

All career facts live in `data/profile.json`. The CV, one-page resume and LinkedIn text are generated from it, for every target role.

## To update
1. Edit `data/profile.json` (a new role, a new certificate, a new bullet).
2. Run `python3 tools/build.py` (or `python3 tools/build.py fpa` for one role).
3. Commit and push. The site then serves the new files.

## What you get, per role in `cv/<role>/`
- `cv.pdf` / `cv.html`: full two-page CV
- `resume.pdf` / `resume.html`: one-page resume
- `linkedin.md`: headline, About, experience entries and Featured links to paste into LinkedIn

`cv/Tarig_Salah_CV.pdf` and `cv/Tarig_Salah_Resume.pdf` always hold the default role (`default_target` in the profile), so a link to them never changes.

Roles available: financial-modeler, fpa, financial-analyst, cost-analyst, budget-specialist, credit-risk, finance-controller. Add one by copying a block under `targets`.

## Hidden items
Anything marked `"hidden": true` stays out of every output until you fill it in and remove that line. ALFAILAQ CO, AFM Instructing and the CFM candidacy are hidden for now.

## Adding a model
Add an entry to `models.json` (name, PDF, video, slides, infographic). The portfolio count and names in the CV update on the next build.

## Portfolio website (site/)

`python3 tools/build_site.py` builds the website into `site/` from `data/profile.json`,
`data/models/*.json` (full case studies) and `models.json` (practice models).
To add a model case study, copy `data/models/henderson-manufacture.json`, fill it in
from the model, and rebuild. Review checks marked "flag" show as open items until fixed.
