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

## Portfolio website

`python3 tools/build_site.py` builds the public website at the repository root
(`index.html`, `models.html`, `about.html`, `models/`, `ar/`) from:

- `data/profile.json`: person, roles, credentials (shared with the CV build)
- `data/models/*.json`: one file per full model case study
- `models.json`: practice models listed without a case study yet
- `data/i18n/ar.json`: Arabic text for the Arabic home and about pages

To add a model: copy `data/models/henderson-manufacture.json`, fill it in from the
model, put its PDF printout in `files/`, rebuild, commit. Review checks marked
"flag" show as open items until fixed.
