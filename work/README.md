# Rhaenyra edit — Remotion recreation

Recreation of https://www.tiktok.com/@scarletevax/video/7660125785851759890
(31 s, 1080×1920, 30 fps) built on the supplied *House of the Dragon* Rhaenyra scenepack
(https://youtu.be/FCYSmX96wF8).

## Status — read this first

The reference video and the scenepack could not be downloaded from this sandbox:

* outbound egress is limited to `github.com`, `codeload.github.com`, `api.github.com`,
  `registry.npmjs.org`, `pypi.org`, `files.pythonhosted.org`; YouTube, TikTok and their CDNs
  reset every connection (`curl` exit 35 / `000`), and `fetch_page` returns page metadata only.
* `torch` is not installed, so RIFE frame interpolation (used for slow motion) is unavailable;
  all shots therefore play at 1×.

Consequences for this build:

1. **Footage.** `public/slots/plates/` holds labelled synthetic slates, one per shot, so the
   composition can be rendered and reviewed. They are not the scenepack. Run
   `python scripts/prep_slots.py --mode footage --source pack.mp4 --json slots.json` (with
   `slots.json` filled in from the cut list below) to overwrite them with real frames; the
   Remotion source does not change.
2. **Cut list.** Shot boundaries are derived from the reference's six caption lines and the
   scenepack's dialogue order (see `src/lib/timeline.json`), not from frame measurements of the
   reference. They are working values, documented line by line.
3. **Audio.** The reference's music ("Miles Away", credited in the caption) is not available
   here; the render is silent. Drop the file at `public/audio/music.mp3` and uncomment the
   `<Audio>` line in `src/Edit.tsx` to score it.

Everything else — timing structure, caption typography and placement, grade, transitions,
camera moves, flash accents — is implemented in the composition and renders today.

## Render

```bash
npm install
python scripts/prep_slots.py --mode plates          # (re)generate the slates
npm run render                                      # out/edit.mp4
```

Rendering needs Chromium (Remotion's renderer). In this sandbox:

```bash
LD_LIBRARY_PATH=/tmp/al2023/lib/lib FONTCONFIG_PATH=/home/user/fonts \
  node_modules/.bin/remotion render Edit out/animatic.mp4 --codec=h264 --crf=18 \
  --browser-executable=/tmp/chromium
```

`out/animatic.mp4` is the current render (slates + captions + grade + transitions);
`out/animatic-teaser.webp` is a 6.5 s animated loop (22.5–29 s, the "It's a queen" beat) that
GitHub renders inline. Both are committed on the branch and linked from the release.
`out/contact-sheet.jpg` samples it; `out/edit-map.png` is the timeline; `out/shot-list.csv`
is the per-shot table (in/out timecodes, face height, push, transition, caption).

## Structure

| frames | sec | slot | content |
|---|---|---|---|
| 0–144 | 0.0–4.8 | s01 | Rhaenyra, Small Council — "Which authority will sit in judgment…" |
| 144–252 | 4.8–8.4 | s02 | Alicent — "…on his own inheritance?" / "That'll be mine." |
| 252–294 | 8.4–9.8 | s03 | Rhaenyra reaction (overlaps the next beat) |
| 282–372 | 9.4–12.4 | s04 | Alicent, S03E03 — "You ruled this realm…" |
| 372–432 | 12.4–14.4 | s05 | Rhaenyra listening |
| 432–540 | 14.4–18.0 | s06 | Alicent — "How did you bear it?" |
| 540–588 | 18.0–19.6 | s07 | Rhaenyra reaction |
| 588–690 | 19.6–23.0 | s08 | Vaemond — "It's not the king…" |
| 690–768 | 23.0–25.6 | s09 | Vaemond — "…these days, consister." |
| 768–870 | 25.6–29.0 | s10 | Rhaenyra — "It's a queen." |
| 870–930 | 29.0–31.0 | s11 | Iron Throne wide, pull-back, fade out |

Transitions: hard cuts except a 12-frame defocus crossfade into beat 2 (frame 288) and a
12-frame whip into beat 3 (frame 588). A warm flash peaks on "It's a queen." (frame 770).

## Notes on the reconstruction

* **Framing.** Each slot is placed by face box (`face: {x, y, h}`) rather than by raw crop, so
  the same slot can be re-pointed at a tighter or wider take without touching the timeline.
  The face targets follow the reference's vertical-crop logic: faces sit slightly above centre,
  and the punchline cut is the tightest (h ≈ 560 px).
* **Captions.** Burned-in, lower third, italic Garamond, one line-change per dialogue beat,
  revealed with a 12-frame rise. The closing line is larger, warmer and flashed.
* **Grade.** Warm screen-wash in the highlights, cool multiply in the shadows, radial falloff,
  and a four-tile grain cycle — the "brightness adjusted" look the caption credits.

## Re-measuring the reference

```bash
python scripts/measure_ref.py ref.mp4 --out work/ref/cuts.csv
```

prints the cut list and luminance curve; feed those numbers into `src/lib/timeline.json`.
