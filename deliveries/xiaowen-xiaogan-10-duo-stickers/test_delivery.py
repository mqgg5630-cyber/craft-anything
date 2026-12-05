#!/usr/bin/env python3
"""Self-check for the 10 duo stickers + GIFs delivery. Exit 0 = pass."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
PACK = ROOT / "小文小感-10张双人合体表情包"
GIFD = ROOT / "小文小感-10张双人合体动态GIF"

failures: list[str] = []

pngs = sorted(PACK.glob("0[1-9]*.png")) + sorted(PACK.glob("10*.png"))
if len(pngs) != 10:
    failures.append(f"expected 10 static PNGs, found {len(pngs)}")
for p in pngs:
    im = Image.open(p)
    if im.size != (1600, 1600):
        failures.append(f"{p.name} size {im.size} != 1600x1600")

gifs = sorted(GIFD.glob("*.gif"))
if len(gifs) != 21:
    failures.append(f"expected 21 GIFs (10x480 + 10x240 + overview), found {len(gifs)}")
for p in gifs:
    im = Image.open(p)
    n = getattr(im, "n_frames", 1)
    if n < 10:
        failures.append(f"{p.name} only {n} frames")
    if p.name.endswith("-240.gif") and im.size != (240, 240):
        failures.append(f"{p.name} size {im.size} != 240x240")
    if p.name.endswith(".gif") and not p.name.endswith("-240.gif") and "总览" not in p.name and im.size != (480, 480):
        failures.append(f"{p.name} size {im.size} != 480x480")

overview = PACK / "00-10张双人合体表情包总览.jpg"
if not overview.exists():
    failures.append("static overview missing")

if failures:
    print("FAIL:")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print(f"PASS: 10x 1600x1600 PNG + {len(gifs)} GIFs + overview OK")
