#!/usr/bin/env python3
"""第二套 10 张双人合体表情包（11–20）：1024 原图 → 1600×1600 标准版 + 铺满版 + 总览。

复用第一套的 harmonize（底色统一 #FBEEE1）与 fill（主体铺满画布）。
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
SET1 = ROOT.parent / "xiaowen-xiaogan-10-duo-stickers"
sys.path.insert(0, str(SET1))
from package_duo import harmonize  # noqa: E402
import fill_frame  # noqa: E402

RAW = ROOT / "raw"
STD = ROOT / "小文小感-10张双人合体表情包-第二套"
FILL = ROOT / "小文小感-10张双人合体表情包-第二套-铺满版"
BG = (251, 238, 225)

ITEMS = [
    ("11", "公主抱", "小文公主抱起小感，小感环住脖子害羞笑"),
    ("12", "依偎睡觉", "盖小被子头靠头闭眼睡着，月亮星星"),
    ("13", "共撑一把伞", "小文把伞倾向小感，雨滴飘落"),
    ("14", "比耶自拍", "脸贴脸举手机自拍比耶，小文眨眼"),
    ("15", "捏脸揉脸", "小感双手捏小文脸颊，咯咯笑"),
    ("16", "共围一条围巾", "两人围同一条红围巾，雪花飘"),
    ("17", "靠肩看星星", "抱膝并肩坐，小感靠肩仰望流星"),
    ("18", "拉钩约定", "小拇指拉钩，中间亮起小爱心"),
    ("19", "生气哄哄", "小感鼓脸抱臂，小文合掌认错哄"),
    ("20", "牵手转圈跳舞", "双手相牵转圈跳舞，发丝飞扬"),
]


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def sheet(folder: Path, names: list[str], out: Path) -> None:
    t = 400
    s = Image.new("RGB", (t * 5, t * 2), BG)
    for i, n in enumerate(names):
        s.paste(Image.open(folder / n).convert("RGB").resize((t, t), Image.Resampling.LANCZOS), ((i % 5) * t, (i // 5) * t))
    s.save(out, quality=92)


def main() -> None:
    STD.mkdir(exist_ok=True)
    FILL.mkdir(exist_ok=True)
    names, recs = [], []
    for idx, name, desc in ITEMS:
        fn = f"{idx}-{name}.png"
        with Image.open(RAW / f"{idx}-{name}.jpg") as im:
            up = im.convert("RGB").resize((1600, 1600), Image.Resampling.LANCZOS)
            up = up.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))
            harmonize(up).save(STD / fn, compress_level=6)
        filled, info = fill_frame.fill(STD / fn)
        filled.save(FILL / fn, compress_level=6)
        names.append(fn)
        recs.append({"id": idx, "filename": fn, "action": desc, "px": [1600, 1600],
                     "fill_zoom": info["zoom"], "md5_std": md5(STD / fn), "md5_fill": md5(FILL / fn)})
        print(fn, info["zoom"])
    sheet(STD, names, STD / "00-第二套10张总览.jpg")
    sheet(FILL, names, FILL / "00-第二套10张总览-铺满版.jpg")
    (ROOT / "output-manifest.json").write_text(json.dumps({"count": len(recs), "items": recs}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
