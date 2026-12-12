#!/usr/bin/env python3
"""Measure a reference edit: cut list, flash frames, motion profile.

Usage:
  python scripts/measure_ref.py reference.mp4 --out work/ref/cuts.csv
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
import cv2


def frames(path: str, step: int = 1):
    cap = cv2.VideoCapture(path)
    i = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i % step == 0:
            yield i, cv2.cvtColor(cv2.resize(f, (320, 568)), cv2.COLOR_BGR2GRAY)
        i += 1
    cap.release()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--out', default='work/ref/cuts.csv')
    ap.add_argument('--threshold', type=float, default=6.0, help='mean |Δ| above which a frame is a cut')
    args = ap.parse_args()

    prev = None
    rows = []
    for i, g in frames(args.video):
        if prev is not None:
            d = float(np.abs(g.astype(np.float32) - prev).mean())
            lum = float(g.mean())
            rows.append((i, d, lum))
        prev = g

    diffs = np.array([r[1] for r in rows])
    med = float(np.median(diffs))
    mad = float(np.median(np.abs(diffs - med))) + 1e-6
    cuts = [r for r in rows if r[1] > max(args.threshold, med + 8 * mad)]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['frame', 'mean_abs_diff', 'luminance'])
        w.writerows(rows)
    print(f'{len(rows)} frames measured · median |Δ|={med:.2f} · mad={mad:.2f}')
    print(f'{len(cuts)} candidate cuts:')
    for c in cuts:
        print(f'  frame {c[0]:5d}  t={c[0] / 30:.3f}s  |Δ|={c[1]:6.2f}  lum={c[2]:5.1f}')


if __name__ == '__main__':
    main()
