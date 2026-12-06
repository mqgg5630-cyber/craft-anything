#!/usr/bin/env python3
"""日常带字版 10 张（31–40）：无字原画 → 4× 神经超分 4K → 铺满 → 排字（≤4 字）→ 1600 PNG + 4K JPG。

字是程序排版，不是 AI 画的，保证一个字都不会错，字数严格 ≤4。
字体：站酷快乐体 ZCOOL KuaiLe（OFL，assets/fonts/cjk/）。描边：外圈棕色细边 + 白色粗描边 + 彩色字芯。
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "xiaowen-xiaogan-10-duo-stickers-3"))
sys.path.insert(0, str(HERE.parent / "xiaowen-xiaogan-10-duo-stickers"))
sys.path.insert(0, str(REPO / "skills/hok-couple-wallpapers-10/scripts"))
from package_duo import harmonize  # noqa: E402
from package_duo3 import fill_square  # noqa: E402
from upscale_4k_anime import Anime4KSuperResolver  # noqa: E402

FONT = REPO / "assets/fonts/cjk/ZCOOLKuaiLe-Regular.ttf"
RAW = HERE / "raw"
ART = HERE / "work/art-4k"          # 无字 4K 铺满母版（GIF 也用它），不进仓库
OUT16 = HERE / "小文小感-日常带字表情包"
OUT4K = HERE / "小文小感-日常带字表情包-4K"
BG = (251, 238, 225)
EDGE = (110, 70, 50)

PINK, BROWN, ORANGE, BLUE, GREEN = (255, 122, 154), (150, 92, 60), (240, 146, 60), (98, 140, 196), (110, 170, 110)
ITEMS = [  # id, caption, colour, scene
    ("31", "早安", ORANGE, "被窝里一起伸懒腰打哈欠"),
    ("32", "干饭啦", ORANGE, "捧大碗扒饭，脸上粘饭粒"),
    ("33", "搬砖中", BLUE, "并排敲电脑，小文戴眼镜冒汗"),
    ("34", "摸鱼中", GREEN, "躲在电脑后偷偷刷手机吃鲷鱼烧"),
    ("35", "在吗", PINK, "小感扯小文衣袖眼巴巴"),
    ("36", "收到", BLUE, "一起比 OK 点赞"),
    ("37", "买买买", PINK, "小文推购物车，小感坐车里举薯片"),
    ("38", "追剧中", BROWN, "裹一条毯子抱爆米花盯屏幕"),
    ("39", "累瘫了", BROWN, "一起瘫在大软垫上蚊香眼"),
    ("40", "洗洗睡", BLUE, "一起刷牙满嘴泡泡犯困"),
]
assert all(len(c) <= 4 for _, c, _, _ in ITEMS)


def filled_holes(mask: Image.Image) -> Image.Image:
    """Return mask with every region not connected to the border set to 255 (anti-aliased edges kept)."""
    hard = mask.point(lambda v: 255 if v > 40 else 0)
    ImageDraw.floodfill(hard, (0, 0), 128)
    holes = hard.point(lambda v: 255 if v == 0 else 0).filter(ImageFilter.MaxFilter(7))
    return ImageChops.lighter(mask, holes)


def caption_layer(text: str, colour, S: int) -> Image.Image:
    """Transparent S×S layer with the caption centred near the bottom."""
    max_w, max_h = 0.80 * S, 0.165 * S
    size = int(max_h)
    while True:
        font = ImageFont.truetype(str(FONT), size)
        l, t, r, b = font.getbbox(text)
        if r - l <= max_w and b - t <= max_h:
            break
        size = int(size * 0.96)
    white, edge = int(size * 0.13), int(size * 0.17)
    pad = edge * 2
    w, h = r - l + 2 * pad, b - t + 2 * pad
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    org = (pad - l, pad - t)
    # soft shadow, brown rim, white sticker stroke, coloured core
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((org[0], org[1] + size * 0.05), text, font=font, fill=(90, 50, 30, 90),
                            stroke_width=edge, stroke_fill=(90, 50, 30, 90))
    lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(size * 0.04)))
    # outline masks with enclosed counters filled (otherwise the brown rim peeks through small holes as dots)
    for stroke, rgb in ((edge, EDGE), (white, (255, 255, 255))):
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).text(org, text, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
        lay.paste(Image.new("RGBA", (w, h), rgb + (255,)), (0, 0), filled_holes(m))
    ImageDraw.Draw(lay).text(org, text, font=font, fill=colour)
    lay = lay.rotate(3, resample=Image.Resampling.BICUBIC, expand=True)
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    x = (S - lay.width) // 2
    y = int(S * 0.985) - lay.height
    canvas.alpha_composite(lay, (x, max(y, 0)))
    return canvas


def compose(art: Image.Image, text: str, colour) -> Image.Image:
    S = art.width
    a = 0.86  # art scale: leaves the bottom strip for the caption, which overlaps the hoodies a little
    small = art.resize((int(S * a), int(S * a)), Image.Resampling.LANCZOS)
    base = Image.new("RGB", (S, S), BG)
    base.paste(small, ((S - small.width) // 2, int(S * 0.005)))
    out = base.convert("RGBA")
    out.alpha_composite(caption_layer(text, colour, S))
    return out.convert("RGB")


def sheet(paths: list[Path], out: Path) -> None:
    t = 400
    s = Image.new("RGB", (t * 5, t * 2), BG)
    for i, p in enumerate(paths):
        with Image.open(p) as im:
            s.paste(im.convert("RGB").resize((t, t), Image.Resampling.LANCZOS), ((i % 5) * t, (i // 5) * t))
    s.save(out, quality=92)


def main() -> None:
    for d in (ART, OUT16, OUT4K):
        d.mkdir(parents=True, exist_ok=True)
    sr = None
    recs, outs = [], []
    for idx, cap, colour, scene in ITEMS:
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
        art = Image.open(art_p).convert("RGB")
        k4 = compose(art, cap, colour)
        k4.save(OUT4K / f"{fn}-4K.jpg", quality=93, subsampling=0)
        k4.resize((1600, 1600), Image.Resampling.LANCZOS).save(OUT16 / f"{fn}.png", compress_level=6)
        outs.append(OUT16 / f"{fn}.png")
        recs.append({"id": idx, "caption": cap, "chars": len(cap), "scene": scene,
                     "png_1600": f"{OUT16.name}/{fn}.png", "jpg_4k": f"{OUT4K.name}/{fn}-4K.jpg",
                     "md5_1600": hashlib.md5((OUT16 / f"{fn}.png").read_bytes()).hexdigest()})
    sheet(outs, OUT16 / "00-日常带字10张总览.jpg")
    (HERE / "output-manifest.json").write_text(json.dumps(
        {"count": len(recs), "font": "ZCOOL KuaiLe (OFL)", "max_chars": 4,
         "sr_backend": "RealESR-AnimeVideo-v3_x4_ONNX" if sr is None or sr.session else "fallback",
         "items": recs}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
