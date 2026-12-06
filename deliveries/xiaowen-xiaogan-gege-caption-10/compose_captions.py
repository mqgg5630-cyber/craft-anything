#!/usr/bin/env python3
"""哥哥篇带字版 10 张（41–50），字样式照用户给的参考图：白字 + 深色描边，底部居中压在人物身上，人物不缩小。

流程同日常篇：无字原画 → RealESR-AnimeVideo-v3 4× 超分 → 统一底色 → 铺满 → 程序排字 → 1600 PNG + 4K JPG。
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "xiaowen-xiaogan-10-duo-stickers-3"))
sys.path.insert(0, str(HERE.parent / "xiaowen-xiaogan-10-duo-stickers"))
sys.path.insert(0, str(HERE.parent / "xiaowen-xiaogan-daily-caption-10"))
sys.path.insert(0, str(REPO / "skills/hok-couple-wallpapers-10/scripts"))
from package_duo import harmonize  # noqa: E402
from package_duo3 import fill_square  # noqa: E402
from compose_captions import filled_holes  # noqa: E402  (fills glyph counters in the outline mask)
from upscale_4k_anime import Anime4KSuperResolver  # noqa: E402

FONT = REPO / "assets/fonts/cjk/ZCOOLKuaiLe-Regular.ttf"
RAW = HERE / "raw"
ART = HERE / "work/art-4k"
OUT16 = HERE / "小文小感-哥哥篇带字表情包"
OUT4K = HERE / "小文小感-哥哥篇带字表情包-4K"
STROKE = (42, 28, 23)  # near-black warm brown, like the reference

ITEMS = [  # id, caption, scene
    ("41", "打哥哥", "小感小拳拳捶哥哥，哥哥鼓脸委屈"),
    ("42", "骂哥哥", "小感叉腰指着哥哥鼻子训话，哥哥缩着认错"),
    ("43", "凶哥哥", "小感举小爪子嗷呜，哥哥捂嘴憋笑"),
    ("44", "笑一个", "哥哥板着脸好严肃，小感用手指在他脸上画笑脸"),
    ("45", "偷笑", "哥哥破功扭头捂嘴偷笑，小感得意"),
    ("46", "送你花", "哥哥从背后拿出小雏菊递给小感，小感捧脸惊喜"),
    ("47", "不许说", "哥哥要说话逗小感，小感捂住他的嘴，自己脸红"),
    ("48", "猜猜我", "小感从背后蒙住哥哥眼睛"),
    ("49", "举高高", "哥哥把小感举高高，小感张开双臂"),
    ("50", "咬一口", "小感像小狐狸一样咬哥哥袖子"),
]
assert all(len(c) <= 4 for _, c, _ in ITEMS)


def caption_layer(text: str, S: int) -> Image.Image:
    size = int(S * 0.125)
    font = ImageFont.truetype(str(FONT), size)
    l, t, r, b = font.getbbox(text)
    stroke = int(size * 0.12)
    pad = stroke * 3
    w, h = r - l + 2 * pad, b - t + 2 * pad
    org = (pad - l, pad - t)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sh).text((org[0], org[1] + size * 0.04), text, font=font, fill=110, stroke_width=stroke, stroke_fill=110)
    lay.paste(Image.new("RGBA", (w, h), (30, 18, 12, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(size * 0.05)))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text(org, text, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
    lay.paste(Image.new("RGBA", (w, h), STROKE + (255,)), (0, 0), filled_holes(m))
    ImageDraw.Draw(lay).text(org, text, font=font, fill=(255, 255, 255))
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    canvas.alpha_composite(lay, ((S - w) // 2, int(S * 0.875 - h / 2)))
    return canvas


def sheet(paths: list[Path], out: Path) -> None:
    t = 400
    s = Image.new("RGB", (t * 5, t * 2), (251, 238, 225))
    for i, p in enumerate(paths):
        with Image.open(p) as im:
            s.paste(im.convert("RGB").resize((t, t), Image.Resampling.LANCZOS), ((i % 5) * t, (i // 5) * t))
    s.save(out, quality=92)


def main() -> None:
    for d in (ART, OUT16, OUT4K):
        d.mkdir(parents=True, exist_ok=True)
    sr = None
    recs, outs = [], []
    for idx, cap, scene in ITEMS:
        fn = f"{idx}-{cap}"
        art_p = ART / f"{fn}.png"
        if not art_p.exists():
            sr = sr or Anime4KSuperResolver(model_path=REPO / ".local/models/RealESR-AnimeVideo-v3_x4.onnx")
            t0 = time.time()
            with Image.open(RAW / f"{fn}.jpg") as im:
                up = sr.upscale_4x_rgb(im.convert("RGB"))
            filled, _ = fill_square(harmonize(up.resize((4096, 4096), Image.Resampling.LANCZOS)))
            filled.save(art_p, compress_level=3)
            print(fn, sr.backend_name, f"{time.time() - t0:.0f}s", flush=True)
        art = Image.open(art_p).convert("RGBA")
        art.alpha_composite(caption_layer(cap, art.width))
        k4 = art.convert("RGB")
        k4.save(OUT4K / f"{fn}-4K.jpg", quality=93, subsampling=0)
        k4.resize((1600, 1600), Image.Resampling.LANCZOS).save(OUT16 / f"{fn}.png", compress_level=6)
        outs.append(OUT16 / f"{fn}.png")
        recs.append({"id": idx, "caption": cap, "chars": len(cap), "scene": scene,
                     "png_1600": f"{OUT16.name}/{fn}.png", "jpg_4k": f"{OUT4K.name}/{fn}-4K.jpg",
                     "md5_1600": hashlib.md5((OUT16 / f"{fn}.png").read_bytes()).hexdigest()})
    sheet(outs, OUT16 / "00-哥哥篇带字10张总览.jpg")
    (HERE / "output-manifest.json").write_text(json.dumps(
        {"count": len(recs), "font": "ZCOOL KuaiLe (OFL)", "caption_style": "white fill + dark outline, bottom centre (user reference)",
         "max_chars": 4, "items": recs}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
