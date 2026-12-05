#!/usr/bin/env python3
"""铺满版：把 10 张双人贴纸的主体（含白色模切描边）裁切放大到铺满 1600×1600 画布。

- 用 border_bg_mask 找到主体外接框（奶油底色以外的全部像素，含星星/爱心装饰）。
- 以主体中心裁正方形，边长 = 主体长边 × (1 + 2×MARGIN)，越界部分用同色奶油底补齐。
- Lanczos 缩放回 1600×1600，仍是 1:1、同底色、同规格，只是人物变大、留白变少。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from package_duo import border_bg_mask  # noqa: E402

SRC = ROOT / "小文小感-10张双人合体表情包"
DST = ROOT / "小文小感-10张双人合体表情包-铺满版"
BG = (251, 238, 225)
SIZE = 1600
MARGIN = 0.006


def fill(png: Path) -> tuple[Image.Image, dict]:
    im = Image.open(png).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    subj = border_bg_mask(arr) < 0.5
    ys, xs = np.where(subj)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    side = int(max(x1 - x0, y1 - y0) * (1 + 2 * MARGIN))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    left, top = int(round(cx - side / 2)), int(round(cy - side / 2))
    canvas = Image.new("RGB", (side, side), BG)
    canvas.paste(im.crop((max(left, 0), max(top, 0), min(left + side, SIZE), min(top + side, SIZE))),
                 (max(-left, 0), max(-top, 0)))
    out = canvas.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    before = (x1 - x0) * (y1 - y0) / SIZE**2
    zoom = SIZE / side
    return out, {"bbox": [int(x0), int(y0), int(x1), int(y1)], "zoom": round(zoom, 3),
                 "subject_area_before": round(before, 3), "subject_area_after": round(min(before * zoom**2, 1.0), 3)}


def main() -> None:
    DST.mkdir(exist_ok=True)
    report = {}
    pngs = sorted(p for p in SRC.glob("*.png"))
    for p in pngs:
        out, info = fill(p)
        out.save(DST / p.name, optimize=True)
        report[p.name] = info
        print(p.name, info)
    # overview 2x5
    thumb = 400
    sheet = Image.new("RGB", (thumb * 5, thumb * 2), BG)
    for i, p in enumerate(pngs):
        sheet.paste(Image.open(DST / p.name).resize((thumb, thumb), Image.Resampling.LANCZOS),
                    ((i % 5) * thumb, (i // 5) * thumb))
    sheet.save(DST / "00-10张双人合体表情包总览-铺满版.jpg", quality=92)
    (ROOT / "fill-frame-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
