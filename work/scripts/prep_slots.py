#!/usr/bin/env python3
"""Prepare the footage (or, offline, labelled plates) that the Remotion composition reads.

Two modes:

  plates   one synthetic 1080x1920 still per slot, so the edit can be rendered and reviewed
           (timing, captions, grade, transitions) without the source video. This is what the
           animatic render uses.
  footage  cut real frames out of a source video per slot and write them to
           public/slots/<variant>/<slot>/full/*.jpg, plus the measured face box per slot.

Usage:
  python scripts/prep_slots.py --mode plates
  python scripts/prep_slots.py --mode footage --source pack.mp4 --json slots.json --variant original
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SLOTS_JSON = ROOT / 'slots.json'

SLOTS = ['s01', 's02', 's03', 's04', 's05', 's06', 's07', 's08', 's09', 's10', 's11']

# what each slot is, for the plate labels
LABELS = {
    's01': ('BEAT 1 · THE CLAIM', 'Rhaenyra — Small Council (S01E08)'),
    's02': ('BEAT 1 · THE CLAIM', 'Alicent — Small Council (S01E08)'),
    's03': ('BEAT 1 · THE CLAIM', 'Rhaenyra — reaction'),
    's04': ('BEAT 2 · THE RECKONING', 'Alicent — coronation room (S03E03)'),
    's05': ('BEAT 2 · THE RECKONING', 'Rhaenyra — listening'),
    's06': ('BEAT 2 · THE RECKONING', 'Alicent — \u201cHow did you bear it?\u201d'),
    's07': ('BEAT 2 · THE RECKONING', 'Rhaenyra — reaction'),
    's08': ('BEAT 3 · THE QUEEN', 'Vaemond — Small Council (S01E08)'),
    's09': ('BEAT 3 · THE QUEEN', 'Vaemond \u2014 \u201cconsister\u201d'),
    's10': ('BEAT 3 · THE QUEEN', 'Rhaenyra \u2014 \u201cIt\u2019s a queen.\u201d'),
    's11': ('BEAT 3 · THE QUEEN', 'Iron Throne — outro'),
}

FACE_H = 540  # px, the face box height used on the synthetic plates


def fonts() -> tuple[ImageFont.FreeTypeFont | None, ImageFont.FreeTypeFont | None]:
    for cand in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                 '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if Path(cand).exists():
            try:
                return ImageFont.truetype(cand, 26), ImageFont.truetype(cand.replace('Sans.ttf', 'Sans-Bold.ttf'), 30)
            except OSError:
                pass
    return None, None


def make_plate(slot: str) -> Image.Image:
    W, H = 1080, 1920
    # vertical slate gradient; each slot gets its own tint so cuts read on screen
    idx = SLOTS.index(slot)
    palette = [(26, 34, 46), (44, 34, 26), (22, 40, 40), (38, 28, 40), (30, 36, 24), (24, 28, 34)]
    tint = palette[idx % len(palette)]
    top = np.array(tint, dtype=np.float32)
    bot = np.array([11, 15, 20], dtype=np.float32)
    ramp = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    grad = np.repeat((top * (1 - ramp) + bot * ramp).astype(np.uint8)[:, None, :], W, axis=1)
    img = Image.fromarray(grad, 'RGB')

    d = ImageDraw.Draw(img, 'RGBA')
    # slate cues: accent stripe, hatch angle and numeral all change per slot, so a cut is
    # unmistakable even when the grade is dark.
    accent = (232, 176, 110) if idx % 2 == 0 else (126, 196, 190)
    d.rectangle([0, 0, W, 14], fill=accent + (255,))
    d.rectangle([0, H - 14, W, H], fill=accent + (255,))
    step = 26 if idx % 2 == 0 else 34
    for x in range(-H, W + H, step):
        d.line([(x, 0), (x + H, H)], fill=(255, 255, 255, 16), width=1)
    # hairline frame
    d.rectangle([24, 24, W - 24, H - 24], outline=(96, 112, 128, 90), width=2)

    # face box: where the framing math puts the subject's face
    cx, cy, fh = 0.5 * W, 0.45 * H, FACE_H
    d.rectangle([cx - 190, cy - fh / 2, cx + 190, cy + fh / 2],
                outline=(255, 190, 120, 110), width=3)
    d.line([cx - 230, cy, cx + 230, cy], fill=(255, 190, 120, 60), width=2)
    d.text((cx + 210, cy - 12), 'face box', fill=(255, 190, 120, 150))

    head, head_b = fonts()
    # large slot numeral, low-contrast, so consecutive slates are obviously different shots
    if head_b:
        d.text((W // 2 - 110, int(H * 0.44)), slot[1:], font=head_b, fill=(255, 255, 255, 56))
    if head:
        d.text((64, 96), slot.upper(), font=head_b, fill=(214, 178, 128, 255))
        beat, desc = LABELS[slot]
        d.text((64, 148), beat, font=head_b, fill=(150, 168, 186, 255))
        # wrap the description
        words, line, lines = desc.split(' '), '', []
        for w in words:
            test = (line + ' ' + w).strip()
            if d.textlength(test, font=head) > W - 128:
                lines.append(line)
                line = w
            else:
                line = test
        if line:
            lines.append(line)
        for i, l in enumerate(lines):
            d.text((64, 196 + i * 34), l, font=head, fill=(196, 206, 218, 235))

    d.text((W // 2, int(H * 0.90)), 'PLATE \u2014 source footage not available in this sandbox',
           font=head_b, fill=(120, 132, 146, 255), anchor='ma')
    d.text((W // 2, int(H * 0.90) + 44), 'rendered with scripts/prep_slots.py --mode plates',
           font=head, fill=(92, 104, 118, 255), anchor='ma')
    return img


def write_slots_gen(root: Path, slot_root: str, frames: int = 1, width: int = 1080, height: int = 1920,
                    face_h: int = FACE_H) -> None:
    body = []
    for s in SLOTS:
        body.append(f"  {s}: {{ frames: {frames}, width: {width}, height: {height}, "
                    f"face: {{ cx: 0.5, cy: 0.45, h: {face_h} }} }},")
    ts = f"""/**
 * GENERATED by scripts/prep_slots.py — do not edit by hand.
 * Slot root: {slot_root}
 */
export type SlotInfo = {{
  frames: number;
  width: number;
  height: number;
  face: {{ cx: number; cy: number; h: number }};
  rate?: number;
}};

export const SLOT_ROOT = '{slot_root}';

export const SLOTS: Record<string, SlotInfo> = {{
{chr(10).join(body)}
}};
"""
    (ROOT / 'src' / 'slots.gen.ts').write_text(ts)


def mode_plates(out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    for s in SLOTS:
        (out / s / 'full').mkdir(parents=True)
        img = make_plate(s)
        img.save(out / s / 'full' / '0000.jpg', quality=92)
    write_slots_gen(ROOT, f'slots/{out.name}')


def probe(src: Path) -> dict:
    """fps / size / frame count via OpenCV (no ffprobe in this environment)."""
    import cv2
    cap = cv2.VideoCapture(str(src))
    if not cap.isOpened():
        raise SystemExit(f'cannot open {src}')
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    return {'fps': fps, 'frames': n, 'width': w, 'height': h}


def mode_footage(src: Path, variant: str, cfg: dict, out: Path) -> None:
    import cv2
    meta = probe(src)
    fps = meta['fps']
    if out.exists():
        shutil.rmtree(out)
    face_default = cfg.get('face', {'cx': 0.5, 'cy': 0.45, 'h': 0.35})
    info = {}
    for name, spec in cfg['slots'].items():
        start = float(spec['start'])
        dur = float(spec['dur'])
        rate = float(spec.get('rate', 1.0))
        interp = int(spec.get('interp', 1))
        frames = max(1, int(round(dur * fps * rate * interp)))
        (out / name / 'full').mkdir(parents=True, exist_ok=True)
        cap = cv2.VideoCapture(str(src))
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(start * fps)))
        ok, frame = cap.read()
        if not ok:
            cap.release()
            raise SystemExit(f'slot {name}: cannot read frame at {start}s')
        cap.release()
        if interp > 1:
            # nearest-neighbour frame hold for slow motion; RIFE interpolation is a separate step
            for i in range(frames):
                f = frame if i == 0 else frame
                Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).save(out / name / 'full' / f'{i:04d}.jpg', quality=92)
            continue
        # real-time: decode the range once
        cap = cv2.VideoCapture(str(src))
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(start * fps)))
        for i in range(frames):
            ok, frame = cap.read()
            if not ok:
                break
            Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).save(out / name / 'full' / f'{i:04d}.jpg', quality=92)
        cap.release()
        info[name] = {'frames': frames, 'width': meta['width'], 'height': meta['height'],
                      'face': {'cx': face_default['cx'], 'cy': face_default['cy'],
                               'h': int(round(face_default['h'] * meta['height']))}}
    write_slots_gen(ROOT, f'slots/{variant}', width=meta['width'], height=meta['height'],
                    face_h=int(round(face_default['h'] * meta['height'])))
    for name, v in info.items():
        print(f'{name}: {v["frames"]} frames @ {meta["width"]}x{meta["height"]}')


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', choices=['plates', 'footage'], default='plates')
    ap.add_argument('--source')
    ap.add_argument('--json', default=str(SLOTS_JSON))
    ap.add_argument('--variant', default='original')
    args = ap.parse_args()

    if args.mode == 'plates':
        mode_plates(ROOT / 'public' / 'slots' / 'plates')
        print('plates written to public/slots/plates')
        return
    if not args.source:
        raise SystemExit('--source is required for --mode footage')
    cfg = json.loads(Path(args.json).read_text())
    mode_footage(Path(args.source), args.variant, cfg, ROOT / 'public' / 'slots' / args.variant)


if __name__ == '__main__':
    main()
