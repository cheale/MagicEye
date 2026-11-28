# MagicEye roadmap

Turn photos into magic eye images (autostereograms). If it works well, use it to shoot monuments.

## Milestone 1: proof of concept

- [x] Estimate depth with AI and render a viewable magic eye from an ordinary photo.
- [x] Remove the waviness from smooth slopes.
- [ ] Custom patterns: let the owner pick the repeating pattern instead of random dots.
- [ ] Read the depth map from an iPhone Portrait HEIC and compare it with AI depth.
- [ ] Try a far-away, monument-like photo.

## Open decisions

- App technology: a desktop app or a Unity web build (which keeps the itch.io pipeline).
  - Decide after the proof of concept.
  - AI depth needs a model at runtime; a web build would need it to run in the browser or on a server.
