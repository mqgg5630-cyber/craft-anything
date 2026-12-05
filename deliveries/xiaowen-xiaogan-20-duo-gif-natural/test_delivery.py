#!/usr/bin/env python3
from pathlib import Path
import sys
from PIL import Image

H = Path(__file__).resolve().parent
G = H / "小文小感-20张双人合体自然动态GIF"
S2 = H.parent / "xiaowen-xiaogan-10-duo-stickers-2"
fail = []
for d in (S2 / "小文小感-10张双人合体表情包-第二套", S2 / "小文小感-10张双人合体表情包-第二套-铺满版"):
    pngs = list(d.glob("*.png"))
    if len(pngs) != 10 or any(Image.open(p).size != (1600, 1600) for p in pngs):
        fail.append(f"{d.name}: need 10x 1600x1600 PNG")
hd = [p for p in G.glob("[0-2][0-9]-*.gif") if not p.name.endswith("-240.gif") and not p.name.startswith("00")]
wx = list(G.glob("*-240.gif"))
if len(hd) != 20 or len(wx) != 20:
    fail.append(f"expected 20+20 GIFs, got {len(hd)}+{len(wx)}")
for p in hd + wx:
    im = Image.open(p)
    want = (240, 240) if p.name.endswith("-240.gif") else (480, 480)
    if im.size != want or im.n_frames != 24:
        fail.append(f"{p.name}: {im.size} {im.n_frames}f")
    if p in wx and p.stat().st_size >= 1_000_000:
        fail.append(f"{p.name} >= 1MB")
if not (G / "00-20张双人合体自然动态总览.gif").exists():
    fail.append("overview missing")
if fail:
    print("FAIL", *fail, sep="\n - ")
    sys.exit(1)
print("PASS: 2x10 PNG 1600 + 20x480 + 20x240(<1MB) GIF + overview")
