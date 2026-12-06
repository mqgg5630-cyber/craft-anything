#!/usr/bin/env python3
"""哥哥篇带字动态 GIF：无字 4K 母版 → 透明精灵 → animated-sticker-studio（白字深色描边，同参考图）。"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
GS = HERE / "gif-src"
SPR = GS / "sprites"
sys.path.insert(0, str(HERE.parent / "xiaowen-xiaogan-sticker-studio-gif"))
from prepare import cutout  # noqa: E402

_spec = importlib.util.spec_from_file_location("gege_compose", HERE / "compose_captions.py")
_cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cc)

# id -> motion, amp, icon, caption_fx
PLAN = {
    "41": ("stomp", 1.0, "none", "shake"),     # 打哥哥：跺脚连捶
    "42": ("shake_head", 1.0, "none", "shake"),  # 骂哥哥：边骂边晃
    "43": ("startle", 0.8, "none", "pop"),      # 凶哥哥：嗷呜一下
    "44": ("nod", 0.8, "none", "type"),         # 笑一个：画呀画
    "45": ("tremble", 0.8, "none", "wave"),     # 偷笑：憋笑发抖
    "46": ("lean", 0.8, "spark", "pop"),        # 送你花：递过来 + 闪光
    "47": ("wiggle", 0.8, "none", "shake"),     # 不许说：扭来扭去
    "48": ("peek", 0.8, "none", "type"),        # 猜猜我：探头
    "49": ("hop2", 0.6, "none", "wave"),        # 举高高：一起蹦
    "50": ("wiggle", 0.6, "none", "pop"),       # 咬一口：叼着晃
}


def main() -> None:
    SPR.mkdir(parents=True, exist_ok=True)
    entries = []
    for idx, cap, _ in _cc.ITEMS:
        fn = f"{idx}-{cap}"
        art = Image.open(_cc.ART / f"{fn}.png").convert("RGB").resize((1600, 1600), Image.Resampling.LANCZOS)
        cutout(art).save(SPR / f"{fn}.png")
        motion, amp, icon, fx = PLAN[idx]
        entries.append({"text": cap, "name": fn, "motion": motion, "amp": amp, "icon": icon,
                        "caption_fx": fx, "sprites": [f"sprites/{fn}.png"]})
    manifest = {
        "title": "小文小感哥哥篇带字动态表情",
        "style": "smooth",
        "count": len(entries),
        "character": {"name": "小文×小感", "reference": "../../../skills/xiaowen-xiaogan-tongkuan/assets/couple-wallpaper.jpg",
                      "anchors": "boy with grey-brown messy hair and orange-white fox ears, girl with blonde wavy long hair and white-orange fox ears, matching cream hoodies"},
        "palette": {"ink": "#FFFFFF", "accent": "#FF7A9A", "outline": "#FFFFFF"},
        "caption": {"fx": "pop", "pos": "bottom", "stroke": "#2A1C17"},
        "platforms": ["generic", "wechat"],
        "groups": [{"name": "哥哥篇", "entries": entries}],
    }
    (GS / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("entries:", len(entries))


if __name__ == "__main__":
    main()
