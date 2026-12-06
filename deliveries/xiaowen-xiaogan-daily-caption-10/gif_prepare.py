#!/usr/bin/env python3
"""日常带字动态 GIF：无字 4K 铺满母版 → 透明精灵 → animated-sticker-studio（带字幕 + 文字动效）。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
GS = HERE / "gif-src"
SPR = GS / "sprites"
sys.path.insert(0, str(HERE.parent / "xiaowen-xiaogan-sticker-studio-gif"))
sys.path.insert(0, str(HERE))
from prepare import cutout  # noqa: E402
from compose_captions import ART, ITEMS  # noqa: E402

# id -> motion, amp, icon, caption_fx
PLAN = {
    "31": ("breathe", 1.4, "spark", "pop"),      # 早安：伸懒腰
    "32": ("nod", 1.0, "none", "shake"),         # 干饭啦：扒饭点头
    "33": ("tremble", 0.7, "none", "type"),      # 搬砖中：疯狂敲键盘
    "34": ("peek", 1.0, "none", "wave"),         # 摸鱼中：探头探脑
    "35": ("lean", 0.8, "none", "pop"),          # 在吗：凑过来
    "36": ("hop2", 0.6, "none", "pop"),          # 收到：蹦一下
    "37": ("rush", 0.8, "none", "shake"),        # 买买买：推车冲
    "38": ("breathe", 0.9, "none", "type"),      # 追剧中：盯屏幕
    "39": ("droop", 1.0, "none", "wave"),        # 累瘫了：瘫软
    "40": ("sway", 0.5, "zzz", "wave"),          # 洗洗睡：困到摇
}


def hexc(rgb) -> str:
    return "#%02X%02X%02X" % rgb


def main() -> None:
    SPR.mkdir(parents=True, exist_ok=True)
    entries = []
    for idx, cap, colour, _ in ITEMS:
        fn = f"{idx}-{cap}"
        art = Image.open(ART / f"{fn}.png").convert("RGB").resize((1600, 1600), Image.Resampling.LANCZOS)
        cutout(art).save(SPR / f"{fn}.png")
        motion, amp, icon, fx = PLAN[idx]
        entries.append({"text": cap, "name": fn, "ink": hexc(colour), "motion": motion, "amp": amp,
                        "icon": icon, "caption_fx": fx, "sprites": [f"sprites/{fn}.png"]})
    manifest = {
        "title": "小文小感日常带字动态表情",
        "style": "smooth",
        "count": len(entries),
        "character": {"name": "小文×小感", "reference": "../../../skills/xiaowen-xiaogan-tongkuan/assets/couple-wallpaper.jpg",
                      "anchors": "boy with grey-brown messy hair and orange-white fox ears, girl with blonde wavy long hair and white-orange fox ears, matching cream hoodies"},
        "palette": {"ink": "#965C3C", "accent": "#FF7A9A", "outline": "#FFFFFF"},
        "caption": {"fx": "pop", "pos": "bottom"},
        "platforms": ["generic", "wechat"],
        "groups": [{"name": "日常", "entries": entries}],
    }
    (GS / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("entries:", len(entries))


if __name__ == "__main__":
    main()
