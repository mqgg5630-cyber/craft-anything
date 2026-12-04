#!/usr/bin/env python3
"""
Fixed-IP 4K Die-Cut Sticker Remaster & WeChat Animated GIF Generator.

Features:
1. Edge-connected background matte extraction (removes outer solid cream/white box while
   preserving interior whites like eyes, hoodies, inner fox-ear fluff, and white duvets).
2. 4x Neural 2D Anime Super-Resolution (`RealESR-AnimeVideo-v3_x4` via ONNX Runtime) onto a
   square `2048x2048` 4K-grade RGBA canvas with crisp white die-cut sticker border & soft shadow.
3. Spring-physics Q-bounce + floating pastel watercolor hearts WeChat animated GIF (`240x240`).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import deque
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "skills" / "hok-couple-wallpapers-10" / "scripts"))
from upscale_4k_anime import Anime4KSuperResolver, md5_file  # noqa: E402


def extract_diecut_alpha(rgb_img: Image.Image) -> Image.Image:
    """Remove outer rectangular background while preserving interior whites and die-cut rim."""
    arr = np.asarray(rgb_img.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape

    corners = np.array([arr[2, 2], arr[2, w - 3], arr[min(h - 3, h // 4), 2], arr[min(h - 3, h // 4), w - 3]])
    bg_color = np.median(corners, axis=0)
    is_cream_bg = (bg_color[0] - bg_color[2]) > 8.0

    # Distance to outer background color + local gradient barrier so flood-fill never leaks into white duvet
    diff = np.linalg.norm(arr - bg_color[None, None, :], axis=2)
    gray = cv2.cvtColor(arr.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    grad_x = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    grad_y = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    grad = np.hypot(grad_x, grad_y)

    tol = 19.0 if is_cream_bg else 7.5
    passable = (diff <= tol) & (grad <= 28.0)

    bg_mask = np.zeros((h, w), dtype=np.uint8)
    q: deque[tuple[int, int]] = deque()

    seed_points = [(x, 0) for x in range(w)] + [(0, y) for y in range(h * 4 // 5)] + [(w - 1, y) for y in range(h * 4 // 5)]
    if is_cream_bg:
        seed_points += [(x, h - 1) for x in range(w)] + [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]

    for sx, sy in seed_points:
        if passable[sy, sx] and not bg_mask[sy, sx]:
            bg_mask[sy, sx] = 1
            q.append((sx, sy))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg_mask[ny, nx] and passable[ny, nx]:
                bg_mask[ny, nx] = 1
                q.append((nx, ny))

    fg = (1 - bg_mask) * 255
    # Fill tiny pinholes inside the character silhouette
    kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, kernel_close)

    # Keep only significant foreground components
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    clean_fg = np.zeros_like(fg)
    min_area = max(64, int(h * w * 0.004))
    for lbl in range(1, num_labels):
        if stats[lbl, cv2.CC_STAT_AREA] >= min_area:
            clean_fg[labels == lbl] = 255

    # Smooth antialiased alpha edge
    clean_fg_f = cv2.GaussianBlur(clean_fg.astype(np.float32), (3, 3), 0.8)
    alpha = np.clip((clean_fg_f - 96.0) * (255.0 / 128.0), 0, 255).astype(np.uint8)

    if not is_cream_bg:
        # Ensure a clean uniform die-cut white border around white-bg stickers
        rim_px = max(6, int(round(min(h, w) * 0.022)))
        k_rim = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (rim_px * 2 + 1, rim_px * 2 + 1))
        dilated = cv2.dilate(alpha, k_rim)
        dilated = cv2.GaussianBlur(dilated.astype(np.float32), (5, 5), 1.1)
        rim_alpha = np.clip(dilated, 0, 255).astype(np.uint8)

        out = np.zeros((h, w, 4), dtype=np.uint8)
        fg_frac = (alpha.astype(np.float32) / 255.0)[:, :, None]
        rgb_comp = arr * fg_frac + 255.0 * (1.0 - fg_frac)
        out[:, :, :3] = np.clip(rgb_comp + 0.5, 0, 255).astype(np.uint8)
        out[:, :, 3] = np.maximum(alpha, rim_alpha)
        return Image.fromarray(out, mode="RGBA")

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, :3] = arr.astype(np.uint8)
    out[:, :, 3] = alpha
    return Image.fromarray(out, mode="RGBA")


def remaster_sticker_to_4k_rgba(
    src_path: Path, resolver: Anime4KSuperResolver, canvas_size: int = 2048
) -> Image.Image:
    """Upscale RGB via 4x Anime Neural SR, extract crisp alpha matte, center on 2048x2048 RGBA."""
    with Image.open(src_path) as im:
        src_rgb = im.convert("RGB")

    # Run 4x neural super-resolution first (if <= 900px; for 1600px body PNGs, downscale slightly or tile cleanly)
    if max(src_rgb.size) <= 900:
        sr_rgb = resolver.upscale_4x_rgb(src_rgb)
    else:
        # 1600x1600 -> resize to 768 -> 4x neural SR (3072x3072) for clean watercolor edge restoration
        mid = src_rgb.resize((768, 768), Image.Resampling.LANCZOS)
        sr_rgb = resolver.upscale_4x_rgb(mid)

    rgba_sr = extract_diecut_alpha(sr_rgb)
    bbox = rgba_sr.getbbox()
    if bbox:
        rgba_sr = rgba_sr.crop(bbox)

    # Fit inside 86% of 2048x2048 with soft drop shadow for chat legibility on both light & dark themes
    max_inner = int(canvas_size * 0.86)
    cw, ch = rgba_sr.size
    scale = min(max_inner / float(cw), max_inner / float(ch))
    nw, nh = max(1, int(round(cw * scale))), max(1, int(round(ch * scale)))
    sprite = rgba_sr.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    px = (canvas_size - nw) // 2
    py = (canvas_size - nh) // 2

    shadow_alpha = sprite.getchannel("A").filter(ImageFilter.GaussianBlur(radius=max(6, canvas_size // 120)))
    shadow = Image.new("RGBA", (nw, nh), (92, 68, 58, 0))
    shadow.putalpha(shadow_alpha.point(lambda a: int(a * 0.24)))
    canvas.alpha_composite(shadow, (px, min(canvas_size - nh, py + canvas_size // 110)))
    canvas.alpha_composite(sprite, (px, py))
    return canvas


def draw_pastel_heart(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, color: tuple[int, int, int, int]) -> None:
    pts = []
    for i in range(40):
        t = 2.0 * math.pi * i / 40.0
        x = 16.0 * (math.sin(t) ** 3)
        y = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 18.0, cy + y * size / 18.0))
    draw.polygon(pts, fill=color)


def export_wechat_dynamic_gif(rgba_4k: Image.Image, dst_gif: Path, size: int = 240, n_frames: int = 20) -> None:
    """Create a smooth looping 240x240 (<500KB) Q-bounce + floating watercolor hearts GIF."""
    base_sprite = rgba_4k.resize((int(size * 0.90), int(size * 0.90)), Image.Resampling.LANCZOS)
    frames = []

    hearts_spec = [
        (0.16, 0.72, 11.0, (255, 148, 172, 225), 0.0),
        (0.85, 0.68, 9.5, (255, 176, 146, 220), 0.35),
        (0.22, 0.28, 8.0, (255, 162, 190, 210), 0.65),
    ]

    for f in range(n_frames):
        phase = 2.0 * math.pi * f / float(n_frames)
        # Squash-and-stretch spring bounce + gentle head tilt
        sx = 1.0 + 0.032 * math.sin(phase)
        sy = 1.0 - 0.032 * math.sin(phase)
        dy = -4.5 * abs(math.sin(phase * 0.5 + 0.2)) + 2.0
        angle = 2.4 * math.sin(phase)

        bw, bh = base_sprite.size
        sw, sh = int(round(bw * sx)), int(round(bh * sy))
        warped = base_sprite.resize((sw, sh), Image.Resampling.BICUBIC)
        warped = warped.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)

        # Warm soft cream-white background avoids jagged 1-bit GIF alpha edges in dark/light WeChat bubbles
        frame = Image.new("RGBA", (size, size), (254, 249, 244, 255))
        fx = (size - warped.width) // 2
        fy = int(round((size - warped.height) // 2 + dy))
        frame.alpha_composite(warped, (fx, fy))

        h_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        hdraw = ImageDraw.Draw(h_layer)
        for hx_r, hy_r, hs, hcol, offset in hearts_spec:
            p = (f / float(n_frames) + offset) % 1.0
            fade = math.sin(math.pi * p)
            col = (hcol[0], hcol[1], hcol[2], int(hcol[3] * fade))
            cx = hx_r * size + 4.0 * math.sin(2.0 * math.pi * p)
            cy = (hy_r - 0.32 * p) * size
            draw_pastel_heart(hdraw, cx, cy, hs * (0.75 + 0.35 * fade), col)
        frame = Image.alpha_composite(frame, h_layer)

        p_frame = frame.convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT)
        frames.append(p_frame)

    dst_gif.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        dst_gif,
        save_all=True,
        append_images=frames[1:],
        duration=65,
        loop=0,
        optimize=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Remaster fixed-IP stickers to 4K RGBA PNGs + WeChat GIFs")
    parser.add_argument("--inputs", nargs="+", required=True, type=Path)
    parser.add_argument("--output-4k-png", required=True, type=Path)
    parser.add_argument("--output-wechat-gif", type=Path, default=None)
    parser.add_argument("--size", type=int, default=2048)
    args = parser.parse_args()

    args.output_4k_png.mkdir(parents=True, exist_ok=True)
    resolver = Anime4KSuperResolver()
    results = []

    for src in args.inputs:
        rgba_4k = remaster_sticker_to_4k_rgba(src, resolver, canvas_size=args.size)
        out_png = args.output_4k_png / f"{src.stem}_4K透明底.png"
        rgba_4k.save(out_png, format="PNG", optimize=False, compress_level=6)
        entry = {
            "source": src.name,
            "output_4k_rgba": out_png.name,
            "size": [args.size, args.size],
            "md5": md5_file(out_png),
        }
        if args.output_wechat_gif is not None:
            out_gif = args.output_wechat_gif / f"{src.stem}_微信动态.gif"
            export_wechat_dynamic_gif(rgba_4k, out_gif, size=240)
            entry["wechat_gif"] = out_gif.name
            entry["wechat_gif_bytes"] = out_gif.stat().st_size
            entry["wechat_gif_md5"] = md5_file(out_gif)
        results.append(entry)

    print(json.dumps({"count": len(results), "items": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
