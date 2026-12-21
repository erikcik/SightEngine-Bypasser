# PyQt GUI (optional)

An interactive desktop parameter explorer for the perturbation pipeline,
preserved from the upstream project. It is kept out of the base install so the
library, CLI, and benchmark stay headless; install the `gui` extra to use it.

It is a front-end for inspecting what each parameter does to an image (with
input/output analysis panels for FFT magnitude, GLCM/LBP, etc.). The same
education-only scope and the limits in `../../docs/limits.md` apply.

## Install and run

```bash
pip install -e ".[gui]"     # from the repo root; adds PyQt5 + matplotlib
cd integrations/gui
python run.py
```

Run it from this directory so its sibling modules (`ui_utils/`, `utils.py`)
resolve. It imports `sebp` from your environment for the actual processing.

Derived from the GUI in PurinNyova's Image-Detection-Bypass-Utility; see
`../../NOTICE`.
