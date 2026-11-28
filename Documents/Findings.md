# Findings

What the proof of concept has taught us so far (2026-11-28).

## Depth sources

- **iPhone Portrait mode** stores a depth map inside the HEIC file (from LiDAR on Pro models, otherwise from the two cameras).
  - It only measures well within a few meters. A monument 20m+ away comes out almost flat, and Portrait mode may not engage.
- **AI depth estimation** (Depth Anything V2 Small) works on any ordinary photo at any distance.
  - It gives relative depth (near vs far), which is all a magic eye needs.
  - On a close tabletop photo it separated the jars, tile, lid, and books cleanly from the table.
  - It runs in a few seconds on this machine's RTX 4070 SUPER.
  - It's the likely choice for monuments.
- **Pixel 6a** has no LiDAR. Pixel Portrait photos may embed depth; unverified.

## Getting files off the iPhone

- Sharing, pasting into chat, or uploading to OneDrive from the phone converts to JPEG and drops the depth map.
- The iOS share sheet's **All Photos Data** option didn't stick in our test.
- Untested but expected to work: icloud.com > select photo > **Download** > **Unmodified Original** keeps the HEIC.

## Rendering the magic eye

- The algorithm: tile a pattern once, then each pixel copies the pixel one pattern-width to its left, with that distance shortened by the depth (closer = shorter).
- **Waviness came from rounding**, not the approach:
  - Rounding each shift to a whole pixel turned smooth slopes into visible steps. Rendering at 16x width and scaling down fixed it (4x helped; 16x looked good).
  - Saving depth as an 8-bit image limited it to 256 levels; keep it full precision until rendering.
- Current settings: 1200px wide output, pattern width 1/9 of the image, max depth shift 30% of the pattern width, 2px blur on the depth map.
- Viewing: wall-eyed (look through the screen). The owner could see every object in the tabletop test.

## Patterns

- **Blobs** (overlapping sharp circles) look far better than random dots and still view well.
  - Blob size 4–10 and density 1–3 all looked fine on the clocktower, so unset values are random in those ranges. Runs look similar to each other (#3).
  - Soft blob edges weren't useful; patterns stay sharp.
- **Depth strength** 0.45 (nearest point shifts 45% of the pattern width) popped more than 0.3 and was still easy to view.
- **Palettes stay manual** in `palettes.json`. Extracting them from the photo didn't look good, even after adding variety (one color per hue family) and color-wheel harmony; palette design is a separate problem from magic eyes (#4).
- **Straight vertical stripes** work in 3D but give the shape away: every row matches, so objects show as visible kinks in the stripes. Lines running left to right give the eyes nothing to match.
- **Wavy lines** (short sine waves, mostly vertical or at mixed angles) avoid the giveaway; not yet judged.
- **Classic posters** used busy, colorful textures, often themed to the hidden object (leaves, flowers, marbling, mosaics, swirls). Research found 1/f (pink) noise is the best base for fast lock-in and fine depth: [Depth Perception in Autostereograms: 1/f-Noise is Best](https://arxiv.org/pdf/1506.05036).
