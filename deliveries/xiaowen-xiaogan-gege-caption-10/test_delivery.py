"""Delivery checks: 10 daily captioned stickers (≤4 chars) — 1600 PNG + 4K JPG + GIF x2 platforms."""
import json
import sys
from pathlib import Path

from PIL import Image

H = Path(__file__).parent
man = json.loads((H / "output-manifest.json").read_text(encoding="utf-8"))
errs = []
if man["count"] != 10:
    errs.append(f"count {man['count']}")
for it in man["items"]:
    if not 1 <= len(it["caption"]) <= 4:
        errs.append(f"{it['id']} caption length {len(it['caption'])}")
    for key, size in (("png_1600", 1600), ("jpg_4k", 4096)):
        p = H / it[key]
        if not p.exists():
            errs.append(f"missing {p}")
            continue
        with Image.open(p) as im:
            if im.size != (size, size):
                errs.append(f"{p.name} {im.size}")
G = H / "小文小感-哥哥篇带字动态GIF"
rep = json.loads((G / "report.json").read_text(encoding="utf-8"))
if rep.get("pack_issues"):
    errs.append(f"pack_issues {rep['pack_issues']}")
caps = {it["caption"] for it in man["items"]}
for k, v in rep["stickers"].items():
    if v["text"] not in caps:
        errs.append(f"GIF #{k} caption {v['text']!r} not in static set")
    for plat, r in v["by_platform"].items():
        if not r["ok"]:
            errs.append(f"#{k} {plat} {r['issues']}")
for plat, (size, limit) in {"generic": (320, 1_000_000), "wechat": (240, 500_000)}.items():
    gifs = sorted((G / plat).glob("*.gif"))
    if len(gifs) != 10:
        errs.append(f"{plat}: {len(gifs)} gifs")
    for g in gifs:
        im = Image.open(g)
        if im.size != (size, size) or g.stat().st_size > limit or im.n_frames < 2 or im.info.get("loop") != 0:
            errs.append(f"{plat}/{g.name} bad")
print("\n".join(errs) if errs else "PASS: 10 gege captioned stickers (<=4 chars) x (1600 PNG, 4K JPG) + 10 GIFs x 2 platforms")
sys.exit(1 if errs else 0)
