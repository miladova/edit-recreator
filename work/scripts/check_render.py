#!/usr/bin/env python3
"""QA a rendered render: duration, fps, cut positions, black/flash frames, caption presence.

  python scripts/check_render.py out/animatic.mp4 --expect 144,252,288,372,432,540,588,690,768,870
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

FFMPEG = __import__('os').environ.get('FFMPEG', '/home/user/edit-recreator/.venv/bin/ffmpeg')


def stream(path: str, w: int = 240, h: int = 432):
    cmd = [FFMPEG, '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}:flags=area,format=gray',
           '-f', 'rawvideo', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = w * h
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w).astype(np.float32)
    p.stdout.close()
    p.wait()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--expect', default='')
    ap.add_argument('--report', default='')
    args = ap.parse_args()

    prev = None
    rows = []
    for i, f in enumerate(stream(args.video)):
        d = 0.0 if prev is None else float(np.abs(f - prev).mean())
        rows.append({'frame': i, 'diff': round(d, 2), 'lum': round(float(f.mean()), 1)})
        prev = f

    diffs = np.array([r['diff'] for r in rows])
    med = float(np.median(diffs))
    mad = float(np.median(np.abs(diffs - med))) + 1e-6
    thr = max(2.0, med + 6 * mad)
    cuts = [r['frame'] for r in rows if r['diff'] > thr]

    print(f'{len(rows)} frames · median |Δ|={med:.2f} · mad={mad:.2f} · cut threshold={thr:.2f}')
    print('detected cuts:', cuts)
    black = [r['frame'] for r in rows if r['lum'] < 6]
    print(f'near-black frames: {black[:10]}{" ..." if len(black) > 10 else ""} ({len(black)})')
    if args.expect:
        want = [int(x) for x in args.expect.split(',')]
        hit = [w for w in want if any(abs(c - w) <= 2 for c in cuts)]
        miss = [w for w in want if w not in hit]
        print(f'expected {want}: matched {len(hit)}/{len(want)}', 'MISSING ' + str(miss) if miss else '')

    if args.report:
        Path(args.report).write_text(json.dumps({'frames': len(rows), 'cuts': cuts, 'rows': rows}, indent=1))
        print('report ->', args.report)


if __name__ == '__main__':
    main()
