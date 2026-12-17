# Admin guide

The browser-based admin login has been **disabled** on the public site.

A static GitHub Pages site cannot keep a password secret: every visitor can read the
JavaScript that checks it. The old password and recovery email were removed from the
code for that reason. If you used that password anywhere else, change it there.

## How to update the site now

Edit content in this repository and open a pull request:

- **Profile, roles, CV and resume:** `data/profile.json` (built by `tools/build.py`).
- **Models:** `models.json`.

Changes go live when the pull request is merged into `main`.
