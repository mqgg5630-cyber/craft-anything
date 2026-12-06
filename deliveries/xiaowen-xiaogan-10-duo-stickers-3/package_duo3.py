#!/usr/bin/env python3
"""第三套双人合体表情包（21–30）：1024 原图 → RealESR-AnimeVideo-v3 4× 神经超分 → 4096 4K 母版
→ 1600 标准版 / 1600 铺满版 / 4K 铺满版 + 总览。

复用第一套的 harmonize（底色统一 #FBEEE1）和 border_bg_mask（找主体外框），
复用 skills/hok-couple-wallpapers-10/scripts/upscale_4k_anime.py 的分块无缝超分器。
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT.parent / "xiaowen-xiaogan-10-duo-stickers"))
sys.path.insert(0, str(REPO / "skills/hok-couple-wallpapers-10/scripts"))
from package_duo import border_bg_mask, harmonize  # noqa: E402
from upscale_4k_anime import Anime4KSuperResolver  # noqa: E402

RAW = ROOT / "raw"
STD = ROOT / "小文小感-双人合体表情包-第三套"
FILL = ROOT / "小文小感-双人合体表情包-第三套-铺满版"
K4 = ROOT / "小文小感-双人合体表情包-第三套-4K"
BG = (251, 238, 225)
MARGIN = 0.006

ITEMS = [
    ("21", "小文吃饼饼", "小文双手捧大饼干啃成仓鼠脸，小感在旁边馋"),
    ("22", "小感吃玉米", "小感横抱玉米打字机式啃，小文帮她擦脸上的玉米粒"),
    ("23", "小感打小文", "小感鼓脸小拳拳连捶，小文抱头求饶哭笑"),
    ("24", "小感嘟嘴", "小感嘟嘴要亲亲，小文脸红冒烟"),
    ("25", "弹脑门", "小文坏笑弹小感脑门，小感捂额头泪汪汪"),
    ("26", "揪狐狸耳朵", "小感揪小文狐狸耳朵吐舌，小文哎哟"),
    ("27", "吹泡泡糖", "小文吹大泡泡，小感伸手指要戳破"),
    ("28", "挠痒痒", "小文挠小感痒痒，小感笑出眼泪"),
    ("29", "背对背哼", "背对背抱臂扭头哼，偷偷瞄对方"),
    ("30", "一起吃面条", "共吃一根面条鼻尖快碰到"),
]


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def fill_square(im: Image.Image) -> tuple[Image.Image, float]:
    """Crop a square around the subject (white die-cut included) so it fills the canvas."""
    size = im.width
    arr = np.asarray(im.resize((1024, 1024), Image.Resampling.BILINEAR), dtype=np.float32)
    ys, xs = np.where(border_bg_mask(arr) < 0.5)
    k = size / 1024
    x0, x1, y0, y1 = xs.min() * k, xs.max() * k, ys.min() * k, ys.max() * k
    side = int(max(x1 - x0, y1 - y0) * (1 + 2 * MARGIN))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    left, top = int(round(cx - side / 2)), int(round(cy - side / 2))
    canvas = Image.new("RGB", (side, side), BG)
    canvas.paste(im.crop((max(left, 0), max(top, 0), min(left + side, size), min(top + side, size))),
                 (max(-left, 0), max(-top, 0)))
    return canvas.resize((size, size), Image.Resampling.LANCZOS), round(size / side, 3)


def sheet(folder: Path, names: list[str], out: Path) -> None:
    t, cols = 400, 5
    rows = (len(names) + cols - 1) // cols
    s = Image.new("RGB", (t * cols, t * rows), BG)
    for i, n in enumerate(names):
        with Image.open(folder / n) as im:
            s.paste(im.convert("RGB").resize((t, t), Image.Resampling.LANCZOS), ((i % cols) * t, (i // cols) * t))
    s.save(out, quality=92)


def main() -> None:
    for d in (STD, FILL, K4):
        d.mkdir(exist_ok=True)
    sr = Anime4KSuperResolver(model_path=REPO / ".local/models/RealESR-AnimeVideo-v3_x4.onnx")
    print("backend:", sr.backend_name, flush=True)
    names, recs, missing = [], [], []
    for idx, name, desc in ITEMS:
        src = RAW / f"{idx}-{name}.jpg"
        if not src.exists():
            missing.append(f"{idx}-{name}")
            continue
        t0 = time.time()
        with Image.open(src) as im:
            up = sr.upscale_4x_rgb(im.convert("RGB"))
        if up.size != (4096, 4096):
            up = up.resize((4096, 4096), Image.Resampling.LANCZOS)
        master = harmonize(up)
        filled, zoom = fill_square(master)
        fn = f"{idx}-{name}"
        master.resize((1600, 1600), Image.Resampling.LANCZOS).save(STD / f"{fn}.png", compress_level=6)
        filled.resize((1600, 1600), Image.Resampling.LANCZOS).save(FILL / f"{fn}.png", compress_level=6)
        filled.save(K4 / f"{fn}-4K.jpg", quality=95, subsampling=0)
        names.append(f"{fn}.png")
        recs.append({"id": idx, "name": name, "action": desc, "fill_zoom": zoom, "sr_backend": sr.backend_name,
                     "std_1600": f"{STD.name}/{fn}.png", "fill_1600": f"{FILL.name}/{fn}.png",
                     "k4_4096": f"{K4.name}/{fn}-4K.jpg", "md5_k4": md5(K4 / f"{fn}-4K.jpg")})
        print(fn, "zoom", zoom, f"{time.time() - t0:.0f}s", flush=True)
    sheet(STD, names, STD / "00-第三套总览.jpg")
    sheet(FILL, names, FILL / "00-第三套总览-铺满版.jpg")
    (ROOT / "output-manifest.json").write_text(json.dumps(
        {"count": len(recs), "missing": missing, "items": recs}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
