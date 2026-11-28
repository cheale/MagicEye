# MagicEye roadmap

Turn photos into magic eye images (autostereograms). If it works well, use it to shoot monuments.

## Milestone 1: proof of concept

- [x] Estimate depth with AI and render a viewable magic eye from an ordinary photo.
- [x] Remove the waviness from smooth slopes.
- [x] Try a far-away, monument-like photo (the clocktower; depth looked good).
- [x] Blob patterns with manual palettes in `palettes.json`; adjustable depth strength.
- [ ] More pattern styles (in progress; see below).
- [ ] Read the depth map from an iPhone Portrait HEIC and compare it with AI depth.

## Open decisions

- App technology: a desktop app or a Unity web build (which keeps the itch.io pipeline).
  - Decide after the proof of concept.
  - AI depth needs a model at runtime; a web build would need it to run in the browser or on a server.

## Where we left off (2026-11-28)

Paused to return to Rotato, while exploring pattern styles beyond blobs:

- Wave lines are on the `wavy-lines` branch, not wired to the command line. The owner hadn't picked between vertical-ish and mixed angles.
- Next candidates, styles like the classic posters: pink-noise marbling (research says best for depth), mosaic cells, scattered motifs, swirls.
- Open issue: random blob patterns look too similar between runs (#3).
- Pattern findings are in `Documents/Findings.md`.
