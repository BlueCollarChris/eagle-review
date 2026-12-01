# eagle-review

Status images for the 🦅 eagle code review notes posted on pull requests: one stepper per review
state, and a progress bar per step and time left. GitHub caches images by URL, so each state,
step and time is its own file.

Rebuild: `python3 scripts/build.py svg`

## Preview

| State | Image |
|---|---|
| Reviewing | ![](svg/reviewing.svg) ![](svg/progress-2-15.svg) |
| Approved | ![](svg/approved.svg) |
| To address | ![](svg/address-3.svg) |
| Commented | ![](svg/commented.svg) |
| Head moved | ![](svg/head-moved.svg) |
| Merged first | ![](svg/merged-first.svg) |
| Skipped | ![](svg/skipped.svg) |
| Seal | ![](svg/eagle.svg) |
