# MagicEye agent instructions

Unless otherwise noted, follow [the standard rules](../STANDARDS.md).

## Project overview

- See [ROADMAP.md](ROADMAP.md) for priorities; planned work requires explicit task authorization.
- MagicEye turns photos into autostereograms (magic eye images).
  - Capture happens outside the app, on the owner's iPhone (preferred) or Pixel 6a (backup).
  - A light processor estimates or reads depth and renders the autostereogram.
- The app technology isn't chosen yet; see the roadmap.
- What we've learned so far is in [Documents/Findings.md](Documents/Findings.md).

## Prototype

- `Prototype/magiceye.py` is a Python proof of concept, not the app.
  - Run: `python Prototype/magiceye.py <photo> Prototype/out/<name>`; writes `depth.png` and `magiceye.png`.
  - Pattern options: `--palette <name>` from `Prototype/palettes.json` (2+ colors each), `--blob-size`, `--density`, `--seed`, `--depth-strength` (0–1, default 0.45); `--pattern noise` for random dots.
  - Set up a `.venv` in the repo root from `Prototype/requirements.txt`; install torch first as its header says.
  - The first run downloads the Depth Anything V2 Small model (about 100 MB) from Hugging Face.
- Share output images with the owner as files; they view them from a laptop or phone.
