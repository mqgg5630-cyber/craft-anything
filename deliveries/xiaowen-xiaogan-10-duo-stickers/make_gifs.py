#!/usr/bin/env python3
"""Animate the 10 duo stickers into looping GIFs via 2D mesh/affine rigging.

Method (inspired by facebookresearch/AnimatedDrawings + fantuan-lab/animated-sticker-studio):
  1) Extract the die-cut subject as RGBA (border-connected background removal + feathered alpha).
  2) Per-action motion rig: scale pulse / sway / nuzzle / bounce / nod + drawn hearts & sparkles.
  3) Render 20 frames, quantize to adaptive palette, save looping GIF at 480px (HD) and 240px (WeChat).
Also builds one animated 2x5 contact-sheet GIF as a showcase.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from package_duo import border_bg_mask  # noqa: E402

PACK = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "小文小感-10张双人合体表情包")
GIF_DIR = ROOT / (sys.argv[2] if len(sys.argv) > 2 else "小文小感-10张双人合体动态GIF")
OVERVIEW = sys.argv[3] if len(sys.argv) > 3 else "00-10张双人合体动态总览.gif"
GIF_DIR.mkdir(parents=True, exist_ok=True)
BG = (251, 238, 225)
FRAMES = 20
DURATION_MS = 90

ITEMS = [
    ("01-亲亲贴贴冒爱心.png", "01-亲亲贴贴冒爱心.gif", "pulse_hearts"),
    ("02-紧紧抱抱.png", "02-紧紧抱抱.gif", "breathe"),
    ("03-脸颊贴贴蹭.png", "03-脸颊贴贴蹭.gif", "nuzzle"),
    ("04-击掌欢呼.png", "04-击掌欢呼.gif", "bounce_sparkle"),
    ("05-十指相扣牵手.png", "05-十指相扣牵手.gif", "sway"),
    ("06-合体比心.png", "06-合体比心.gif", "pulse"),
    ("07-摸头杀.png", "07-摸头杀.gif", "nod"),
    ("08-背背抱抱.png", "08-背背抱抱.gif", "sway"),
    ("09-耳贴耳悄悄话.png", "09-耳贴耳悄悄话.gif", "twitch"),
    ("10-一起跳跃.png", "10-一起跳跃.gif", "jump"),
]


def subject_rgba(png: Path, size: int) -> Image.Image:
    im = Image.open(png).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    mask = border_bg_mask(arr)
    alpha = Image.fromarray(((1.0 - mask) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    return rgba.resize((size, size), Image.Resampling.LANCZOS)


def draw_heart(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float, fill) -> None:
    # two circles + rotated square (diamond) heart
    r = s * 0.5
    draw.ellipse((cx - r, cy - r * 0.9, cx, cy + r * 0.1), fill=fill)
    draw.ellipse((cx, cy - r * 0.9, cx + r, cy + r * 0.1), fill=fill)
    draw.polygon([(cx - r, cy), (cx + r, cy), (cx, cy + r * 1.3)], fill=fill)


def draw_sparkle(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float, fill) -> None:
    draw.polygon([(cx, cy - s), (cx + s * 0.22, cy - s * 0.22), (cx + s, cy),
                  (cx + s * 0.22, cy + s * 0.22), (cx, cy + s), (cx - s * 0.22, cy + s * 0.22),
                  (cx - s, cy), (cx - s * 0.22, cy - s * 0.22)], fill=fill)


def motion(kind: str, t: float) -> tuple[float, float, float, float, float]:
    """Return (scale, angle_deg, dx_frac, dy_frac, phase) for phase t in [0,1)."""
    w = 2 * math.pi * t
    if kind == "pulse_hearts":
        return 1.0 + 0.025 * math.sin(w), 1.2 * math.sin(w), 0.0, 0.0, t
    if kind == "breathe":
        return 1.0 + 0.015 * math.sin(w), 0.0, 0.0, 0.004 * math.sin(w), t
    if kind == "nuzzle":
        return 1.0, 0.0, 0.018 * math.sin(w), 0.0, t
    if kind == "bounce_sparkle":
        return 1.0 + 0.03 * abs(math.sin(w)), 0.0, 0.0, -0.012 * abs(math.sin(w)), t
    if kind == "sway":
        return 1.0, 2.0 * math.sin(w), 0.006 * math.sin(w), 0.0, t
    if kind == "pulse":
        return 1.0 + 0.03 * math.sin(w), 0.0, 0.0, 0.0, t
    if kind == "nod":
        return 1.0 + 0.012 * math.sin(w), 1.6 * math.sin(w), 0.0, 0.02 * math.sin(w), t
    if kind == "twitch":
        return 1.0 + 0.012 * math.sin(2 * w), 0.8 * math.sin(w), 0.0, 0.0, t
    if kind == "jump":
        return 1.0, 0.0, 0.0, -0.03 * abs(math.sin(w)), t
    return 1.0, 0.0, 0.0, 0.0, t


def render_frames(subj: Image.Image, kind: str, size: int) -> list[Image.Image]:
    frames: list[Image.Image] = []
    for i in range(FRAMES):
        t = i / FRAMES
        scale, angle, dxf, dyf, phase = motion(kind, t)
        canvas = Image.new("RGBA", (size, size), BG + (255,))
        s = int(size * scale)
        piece = subj.resize((s, s), Image.Resampling.LANCZOS)
        if abs(angle) > 0.05:
            piece = piece.rotate(angle, resample=Image.Resampling.BICUBIC, expand=False)
        x = (size - s) // 2 + int(size * dxf)
        y = (size - s) // 2 + int(size * dyf)
        canvas.alpha_composite(piece, (x, y))
        ov = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        if kind == "pulse_hearts":
            for k in range(3):
                ph = (phase + k / 3.0) % 1.0
                hx = size * (0.42 + 0.16 * k)
                hy = size * (0.30 - 0.18 * ph)
                a = int(200 * math.sin(math.pi * ph))
                draw_heart(d, hx, hy, size * 0.045, (246, 138, 152, a))
        if kind in ("bounce_sparkle", "jump"):
            for k in range(4):
                ph = (phase + k / 4.0) % 1.0
                sx = size * (0.12 + 0.25 * k)
                sy = size * (0.18 + 0.10 * ((k * 7) % 3))
                a = int(220 * math.sin(math.pi * ph))
                draw_sparkle(d, sx, sy, size * 0.035, (232, 184, 75, a))
        canvas.alpha_composite(ov)
        frames.append(canvas.convert("RGB"))
    return frames


def save_gif(frames: list[Image.Image], out: Path) -> None:
    pal = [f.convert("P", palette=Image.Palette.ADAPTIVE, colors=256) for f in frames]
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=DURATION_MS, loop=0, optimize=True)


def main() -> None:
    for png_name, gif_name, kind in ITEMS:
        png = PACK / png_name
        for size, suffix in ((480, ""), (240, "-240")):
            subj = subject_rgba(png, size)
            frames = render_frames(subj, kind, size)
            out = GIF_DIR / (gif_name[:-4] + suffix + ".gif")
            save_gif(frames, out)
            print(f"{out.name} {out.stat().st_size} bytes")
    # Animated contact sheet: 2x5 thumbs at 200px
    thumb = 200
    sheet_w, sheet_h = thumb * 5, thumb * 2
    sheet_frames: list[Image.Image] = []
    subs = [(subject_rgba(PACK / png_name, thumb), kind) for png_name, _, kind in ITEMS]
    for i in range(FRAMES):
        t = i / FRAMES
        sheet = Image.new("RGBA", (sheet_w, sheet_h), BG + (255,))
        for idx, (subj, kind) in enumerate(subs):
            scale, angle, dxf, dyf, _ = motion(kind, t)
            s = int(thumb * scale)
            piece = subj.resize((s, s), Image.Resampling.LANCZOS)
            if abs(angle) > 0.05:
                piece = piece.rotate(angle, resample=Image.Resampling.BICUBIC, expand=False)
            cx, cy = (idx % 5) * thumb, (idx // 5) * thumb
            sheet.alpha_composite(piece, (cx + (thumb - s) // 2 + int(thumb * dxf),
                                          cy + (thumb - s) // 2 + int(thumb * dyf)))
        sheet_frames.append(sheet.convert("RGB"))
    out = GIF_DIR / OVERVIEW
    save_gif(sheet_frames, out)
    print(f"{out.name} {out.stat().st_size} bytes")
    print("GIFs done.")


if __name__ == "__main__":
    main()
