#!/usr/bin/env python3
"""Build review artefacts from a rendered render: keyframe contact sheet + edit map."""
from __future__ import annotations

import argparse
import io
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FFMPEG = '/home/user/edit-recreator/.venv/bin/ffmpeg'
FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def grab(mp4: str, t: float) -> Image.Image:
    out = subprocess.run([FFMPEG, '-v', 'error', '-ss', str(t), '-i', mp4, '-frames:v', '1',
                          '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(out)).convert('RGB')


def contact_sheet(mp4: str, out: Path, times, cols=3) -> None:
    thumbs = [grab(mp4, t).resize((360, 648)) for t in times]
    rows = (len(thumbs) + cols - 1) // cols
    pad, label = 14, 34
    sheet = Image.new('RGB', (cols * (360 + pad) + pad, rows * (648 + label + pad) + pad), (12, 14, 18))
    d = ImageDraw.Draw(sheet)
    try:
        fb = ImageFont.truetype(FONT_B, 20)
        fr = ImageFont.truetype(FONT_R, 18)
    except OSError:
        fb = fr = None
    for i, (t, im) in enumerate(zip(times, thumbs)):
        x = pad + (i % cols) * (360 + pad)
        y = pad + (i // cols) * (648 + label + pad)
        sheet.paste(im, (x, y))
        d.rectangle([x, y, x + 359, y + 647], outline=(60, 70, 84), width=1)
        d.text((x + 8, y + 648 + 6), f'{t:05.2f}s', font=fb, fill=(226, 190, 138))
        d.text((x + 92, y + 648 + 9), f'frame {int(t * 30)}', font=fr, fill=(150, 162, 178))
    sheet.save(out, quality=92)
    print('wrote', out)


def edit_map(out: Path, shots, captions, cuts, duration=930, fps=30) -> None:
    W, H = 1680, 520
    img = Image.new('RGB', (W, H), (14, 17, 22))
    d = ImageDraw.Draw(img)
    try:
        fb = ImageFont.truetype(FONT_B, 18)
        fr = ImageFont.truetype(FONT_R, 16)
    except OSError:
        fb = fr = None
    x0, x1 = 60, W - 60
    sx = (x1 - x0) / duration
    # beat bands
    beats = [(0, 288, 'BEAT 1 · THE CLAIM', (58, 74, 96)), (288, 588, 'BEAT 2 · THE RECKONING', (86, 66, 48)),
             (588, 930, 'BEAT 3 · THE QUEEN', (70, 62, 84))]
    for a, b, label, col in beats:
        d.rectangle([x0 + a * sx, 20, x0 + b * sx, H - 20], fill=col)
        d.text((x0 + a * sx + 10, 28), label, font=fb, fill=(214, 196, 176))
    # shot blocks
    for i, s in enumerate(shots):
        a, b = s['from'], s['to']
        col = (214, 178, 128) if i % 2 else (150, 176, 196)
        d.rectangle([x0 + a * sx + 1, 120, x0 + b * sx - 1, 190], fill=col)
        d.text((x0 + a * sx + 6, 130), s['slot'], font=fr, fill=(10, 12, 16))
    # transitions
    for c in cuts:
        if c.get('kind') == 'blur':
            a = c['at']
            d.line([x0 + a * sx, 100, x0 + a * sx, 210], fill=(255, 255, 255), width=2)
            d.text((x0 + a * sx + 4, 214), 'blur', font=fr, fill=(255, 255, 255))
        elif c.get('kind') == 'whip':
            a = c['at']
            d.line([x0 + a * sx, 100, x0 + a * sx, 210], fill=(255, 190, 120), width=2)
            d.text((x0 + a * sx + 4, 214), 'whip', font=fr, fill=(255, 190, 120))
    # captions
    for c in captions:
        a, b = c['from'], c['to']
        d.rectangle([x0 + a * sx, 236, x0 + b * sx, 300], fill=(206, 186, 152))
        d.text((x0 + a * sx + 5, 244), ' '.join(c['lines'])[:44], font=fr, fill=(14, 16, 20))
    # ruler
    for sec in range(0, 32, 2):
        x = x0 + sec * fps * sx
        d.line([x, H - 46, x, H - 38], fill=(120, 132, 148))
        d.text((x - 16, H - 34), f'{sec}s', font=fr, fill=(150, 162, 178))
    d.text((x0, H - 34), 'edit map', font=fb, fill=(226, 190, 138))
    img.save(out, quality=92)
    print('wrote', out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('mp4')
    ap.add_argument('--outdir', default='out')
    args = ap.parse_args()
    import json
    tl = json.loads((Path(__file__).resolve().parents[1] / 'src' / 'lib' / 'timeline.json').read_text())
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    times = [0.6, 2.4, 4.6, 6.2, 8.2, 10.4, 12.6, 15.6, 17.8, 20.4, 23.4, 26.4, 29.0]
    contact_sheet(args.mp4, outdir / 'contact-sheet.jpg', times)
    edit_map(outdir / 'edit-map.png',
             [{'from': s['from'], 'to': s['to'], 'slot': s['slot']} for s in tl['shots']],
             [{'from': c['from'], 'to': c['to'], 'lines': c['lines']} for c in tl['captions']],
             tl['transitions'])


if __name__ == '__main__':
    main()
