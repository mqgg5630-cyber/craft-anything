"""Delivery checks for 第三套 (21–29 delivered; 30 pending regeneration)."""
import json
import sys
from pathlib import Path

from PIL import Image

H = Path(__file__).parent
man = json.loads((H / "output-manifest.json").read_text(encoding="utf-8"))
errs = []
n = man["count"]
if n < 9:
    errs.append(f"only {n} stickers")
for it in man["items"]:
    for key, size in (("std_1600", 1600), ("fill_1600", 1600), ("k4_4096", 4096)):
        p = H / it[key]
        if not p.exists():
            errs.append(f"missing {p.name}")
            continue
        with Image.open(p) as im:
            if im.size != (size, size):
                errs.append(f"{p.name} {im.size}")
    if it["sr_backend"] != "RealESR-AnimeVideo-v3_x4_ONNX":
        errs.append(f"{it['name']} not neural SR: {it['sr_backend']}")
G = H / "小文小感-双人合体动态GIF-第三套"
rep = json.loads((G / "report.json").read_text(encoding="utf-8"))
if rep.get("pack_issues"):
    errs.append(f"pack_issues {rep['pack_issues']}")
for plat, (size, limit) in {"generic": (320, 1_000_000), "wechat": (240, 500_000)}.items():
    gifs = sorted((G / plat).glob("*.gif"))
    if len(gifs) != n:
        errs.append(f"{plat}: {len(gifs)} gifs != {n}")
    for g in gifs:
        im = Image.open(g)
        if im.size != (size, size) or g.stat().st_size > limit or im.n_frames < 2 or im.info.get("loop") != 0:
            errs.append(f"{plat}/{g.name} bad: {im.size} {g.stat().st_size}B {im.n_frames}f")
for k, v in rep["stickers"].items():
    for plat, r in v["by_platform"].items():
        if not r["ok"]:
            errs.append(f"#{k} {plat} {r['issues']}")
print("\n".join(errs) if errs else f"PASS: {n} stickers x (1600 std, 1600 fill, 4096 4K) + {n} GIFs x 2 platforms")
sys.exit(1 if errs else 0)
