#!/usr/bin/env python3
"""Prepare sprites + manifest.json for skills/animated-sticker-studio (fantuan-lab, MIT).

- A 帧：两套 1600×1600 标准版贴纸（01–20）
- B 帧：本轮 AI 重画的第二关键帧（keyframes/*-B.jpg，9 张）
- 20 号转圈跳舞：B 帧用 A 的水平镜像（两人交换位置 = 转了半圈，零人设漂移）
每张去掉奶白底 → 透明 RGBA 精灵，交给 build_pack.py 做逐帧 + 程序动作 + 小特效。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
DEL = HERE.parent
sys.path.insert(0, str(DEL / "xiaowen-xiaogan-10-duo-stickers"))
from package_duo import border_bg_mask  # noqa: E402

SET1 = DEL / "xiaowen-xiaogan-10-duo-stickers/小文小感-10张双人合体表情包"
SET2 = DEL / "xiaowen-xiaogan-10-duo-stickers-2/小文小感-10张双人合体表情包-第二套"
KEYS = HERE / "keyframes"
SPR = HERE / "sprites"

# name, motion, amp, icon, key order ("A","B","M"=mirror A), timing
PLAN = [
    ("01-亲亲贴贴冒爱心", "pop", 0.5, "heart", ["A", "B", "A", "B"], [3, 2, 3, 2]),
    ("02-紧紧抱抱", "wiggle", 0.9, "none", ["A"], None),
    ("03-脸颊贴贴蹭", "shake_head", 1.0, "none", ["A"], None),
    ("04-击掌欢呼", "hop2", 0.7, "spark", ["B", "A", "B", "A"], [3, 2, 3, 2]),
    ("05-十指相扣牵手", "hop2", 0.6, "none", ["A"], None),
    ("06-合体比心", "heartbeat", 1.0, "none", ["A", "B", "A", "B"], [1, 1, 1, 1]),
    ("07-摸头杀", "breathe", 1.0, "heart", ["A", "B", "A", "B", "A", "B"], [1, 1, 1, 1, 1, 1]),
    ("08-背背抱抱", "sway", 0.5, "none", ["A"], None),
    ("09-耳贴耳悄悄话", "lean", 1.0, "spark", ["A"], None),
    ("10-一起跳跃", "jump", 1.0, "spark", ["A"], None),
    ("11-公主抱", "sway", 0.6, "none", ["A"], None),
    ("12-依偎睡觉", "breathe", 1.3, "none", ["A"], None),
    ("13-共撑一把伞", "sway", 0.4, "none", ["A"], None),
    ("14-比耶自拍", "hop2", 0.5, "spark", ["A", "B", "A", "B"], [1, 1, 1, 1]),
    ("15-捏脸揉脸", "wiggle", 0.6, "none", ["A", "B", "A", "B", "A", "B"], [1, 1, 1, 1, 1, 1]),
    ("16-共围一条围巾", "wiggle", 0.6, "none", ["A"], None),
    ("17-靠肩看星星", "float", 0.6, "spark", ["A"], None),
    ("18-拉钩约定", "nod", 1.0, "none", ["A", "B", "A", "B"], [1, 1, 1, 1]),
    ("19-生气哄哄", "breathe", 1.0, "none", ["A", "B"], [3, 2]),
    ("20-牵手转圈跳舞", "dance", 1.0, "spark", ["A", "M", "A", "M"], [1, 1, 1, 1]),
]


def cutout(im: Image.Image) -> Image.Image:
    im = im.convert("RGB")
    if im.width < 1600:
        im = im.resize((1600, 1600), Image.Resampling.LANCZOS)
    arr = np.asarray(im, dtype=np.float32)
    bg = border_bg_mask(arr)
    a = 1 - bg
    a[a < 0.06] = 0  # bilinear-upsampled mask leaves faint alpha in the background -> would inflate the bbox
    alpha = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))
    alpha = alpha.point(lambda v: 0 if v < 10 else v)
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    return rgba.crop(alpha.getbbox())


def main() -> None:
    SPR.mkdir(exist_ok=True)
    keyframed, procedural = [], []
    for name, motion, amp, icon, order, timing in PLAN:
        src = (SET1 if int(name[:2]) <= 10 else SET2) / f"{name}.png"
        a = cutout(Image.open(src))
        a.save(SPR / f"{name}-A.png")
        files = {"A": f"sprites/{name}-A.png"}
        if "B" in order:
            cutout(Image.open(KEYS / f"{name}-B.jpg")).save(SPR / f"{name}-B.png")
            files["B"] = f"sprites/{name}-B.png"
        if "M" in order:
            ImageOps.mirror(a).save(SPR / f"{name}-M.png")
            files["M"] = f"sprites/{name}-M.png"
        e = {"text": "", "name": name, "motion": motion, "amp": amp, "icon": icon,
             "sprites": [files[k] for k in order]}
        if timing:
            e["timing"] = timing
        (keyframed if len(set(order)) > 1 else procedural).append((int(name[:2]), e))
    # keep numbering 01–20 in one ordered group list
    allents = sorted(keyframed + procedural, key=lambda x: x[0])
    manifest = {
        "title": "小文小感双人合体动态表情",
        "style": "smooth",
        "count": 20,
        "character": {"name": "小文×小感", "reference": "../../skills/xiaowen-xiaogan-tongkuan/assets/couple-wallpaper.jpg",
                      "anchors": "boy with grey-brown messy hair and orange-white fox ears, girl with blonde wavy long hair and white-orange fox ears, matching cream hoodies"},
        "palette": {"ink": "#5A3A2E", "accent": "#FF7A9A", "outline": "#FFFFFF"},
        "caption": {"fx": "static", "pos": "bottom"},
        "platforms": ["generic", "wechat"],
        "groups": [{"name": "双人合体", "entries": [e for _, e in allents]}],
    }
    (HERE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("sprites:", len(list(SPR.glob("*.png"))), "keyframed:", len(keyframed), "procedural:", len(procedural))


if __name__ == "__main__":
    main()
