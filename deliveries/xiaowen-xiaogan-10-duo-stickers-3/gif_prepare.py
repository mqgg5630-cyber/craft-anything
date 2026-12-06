#!/usr/bin/env python3
"""第三套 21–30 动态 GIF：抠出 1600 标准版贴纸 → 透明精灵 → animated-sticker-studio manifest。

每张配一个和动作对上的程序化整体动作（项目自带，带挤压回弹）：
吃饼饼=点头嚼嚼，吃玉米=左右啃，打小文=跺脚连捶，嘟嘴=凑过去+爱心，弹脑门=吓一跳，
揪耳朵=扭扭，吹泡泡糖=鼓起来，挠痒痒=笑到发抖，背对背哼=哼哼摇摆。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
GS = HERE / "gif-src"
SPR = GS / "sprites"
sys.path.insert(0, str(HERE.parent / "xiaowen-xiaogan-sticker-studio-gif"))
from prepare import cutout  # noqa: E402  (border flood-fill cut-out used in round 9)

STD = HERE / "小文小感-双人合体表情包-第三套"

# name, motion, amp, icon
PLAN = [
    ("21-小文吃饼饼", "nod", 1.0, "none"),
    ("22-小感吃玉米", "shake_head", 0.9, "none"),
    ("23-小感打小文", "stomp", 1.0, "none"),
    ("24-小感嘟嘴", "lean", 1.0, "none"),
    ("25-弹脑门", "startle", 1.0, "none"),
    ("26-揪狐狸耳朵", "wiggle", 0.8, "none"),
    ("27-吹泡泡糖", "breathe", 1.6, "none"),
    ("28-挠痒痒", "tremble", 1.0, "none"),
    ("29-背对背哼", "sway", 0.6, "none"),
    ("30-一起吃面条", "pop", 0.5, "heart"),
]


def main() -> None:
    SPR.mkdir(parents=True, exist_ok=True)
    entries = []
    for name, motion, amp, icon in PLAN:
        src = STD / f"{name}.png"
        if not src.exists():
            print("skip (no static yet):", name)
            continue
        cutout(Image.open(src)).save(SPR / f"{name}-A.png")
        entries.append({"text": "", "name": name, "motion": motion, "amp": amp, "icon": icon,
                        "sprites": [f"sprites/{name}-A.png"]})
    manifest = {
        "title": "小文小感双人合体动态表情-第三套",
        "style": "smooth",
        "count": len(entries),
        "character": {"name": "小文×小感", "reference": "../../../skills/xiaowen-xiaogan-tongkuan/assets/couple-wallpaper.jpg",
                      "anchors": "boy with grey-brown messy hair and orange-white fox ears, girl with blonde wavy long hair and white-orange fox ears, matching cream hoodies"},
        "palette": {"ink": "#5A3A2E", "accent": "#FF7A9A", "outline": "#FFFFFF"},
        "caption": {"fx": "static", "pos": "bottom"},
        "platforms": ["generic", "wechat"],
        "groups": [{"name": "双人合体", "entries": entries}],
    }
    (GS / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("entries:", len(entries))


if __name__ == "__main__":
    main()
