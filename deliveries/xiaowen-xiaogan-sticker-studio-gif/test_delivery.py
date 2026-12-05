"""Delivery checks for the v3 animated pack."""
import json, os, sys
from pathlib import Path
from PIL import Image
D = Path(__file__).parent / "小文小感-20张双人合体动态GIF-v3"
errs = []
rep = json.loads((D / "report.json").read_text(encoding="utf-8"))
if rep.get("pack_issues"): errs.append(f"pack_issues {rep['pack_issues']}")
spec = {"generic": (320, 1_000_000, 2), "wechat": (240, 500_000, 2)}
for plat, (size, limit, minf) in spec.items():
    gifs = sorted((D / plat).glob("*.gif"))
    if len(gifs) != 20: errs.append(f"{plat}: {len(gifs)} gifs")
    for g in gifs:
        im = Image.open(g)
        if im.size != (size, size): errs.append(f"{g.name} size {im.size}")
        if g.stat().st_size > limit: errs.append(f"{plat}/{g.name} {g.stat().st_size} B > {limit}")
        if im.n_frames < minf: errs.append(f"{g.name} static")
        if im.info.get("loop", None) != 0: errs.append(f"{g.name} not looping")
for k, v in rep["stickers"].items():
    for plat, r in v["by_platform"].items():
        if not r["ok"]: errs.append(f"#{k} {plat} {r['issues']}")
        if r["unique_frames"] < 6: errs.append(f"#{k} {plat} only {r['unique_frames']} unique frames")
for f in ["预览.html", "总览-20张动态.gif", "wechat/_extras/封面240.png", "wechat/_extras/聊天页图标50.png"]:
    if not (D / f).exists(): errs.append(f"missing {f}")
if (Path(__file__).parent.parent / "xiaowen-xiaogan-20-duo-gif-natural").exists(): errs.append("rejected v2 still present")
print("\n".join(errs) if errs else "PASS: 20 stickers x 2 platforms, all checks ok")
sys.exit(1 if errs else 0)
