#!/usr/bin/env python3
"""小文×小感 双人聊天背景 → 动态 GIF：只眨眼 + 轻微晃头，其余像素完全不变。

Pipeline
1. Base = skills/xiaowen-xiaogan-tongkuan/assets/couple-wallpaper.jpg (905x2048, untouched).
2. AI keyframes (generate_image edits of the face crop y=300..1205):
   work/eyes-half.png (half-closed), work/eyes-closed.png (closed). They are resized
   1024->905, verified aligned (best shift dx=dy=0), and ONLY feathered eye ellipses are
   pasted back -> nothing outside the eyes is taken from the AI frames.
3. Each character blinks at a different moment (boy first, girl later) for a natural feel.
4. Head sway = smooth rotational warp about each character's chin pivot, weighted so it
   fades to zero at the blanket / hands and above the ear tips. Blanket, hands, lower
   chat area and the whole bottom 60% of the image stay bit-identical.
5. ffmpeg palettegen + paletteuse(diff_mode=rectangle) -> GIF (static pixels never
   re-dithered, no flicker), plus an H.264 MP4 for phone live wallpapers.
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import imageio_ffmpeg

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BASE = REPO / "skills/xiaowen-xiaogan-tongkuan/assets/couple-wallpaper.jpg"
WORK = HERE / "work"
OUT = HERE / "小文小感-聊天背景动态GIF"
FRAMES_DIR = WORK / "frames"
CROP_Y = 300          # face crop offset inside the full wallpaper
CROP = 905            # face crop size

N = 32                # frames per loop
MS = 90               # ms per frame  -> 2.88 s loop
SWAY_DEG = 1.1        # max head tilt (slight)

# Eye ellipses in face-crop coords (from diff map of AI closed-eye frame vs base)
BOY_EYES = [(165, 380, 292, 495), (330, 335, 410, 435)]
GIRL_EYES = [(505, 350, 592, 475), (628, 378, 752, 510)]
# Chin pivots in FULL image coords
BOY_PIVOT = (320.0, 830.0)
GIRL_PIVOT = (610.0, 870.0)

# Blink timeline: 0=open, 1=half, 2=closed
def blink_state(i: int, start: int) -> int:
    seq = {start: 1, start + 1: 2, start + 2: 2, start + 3: 1}
    return seq.get(i, 0)


def smoothstep(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def eye_mask(boxes, size=CROP, feather=9) -> np.ndarray:
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    for b in boxes:
        d.ellipse(b, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(feather))
    return np.asarray(m, dtype=np.float32) / 255.0


def load_key(name: str) -> np.ndarray:
    im = Image.open(WORK / name).convert("RGB").resize((CROP, CROP), Image.Resampling.LANCZOS)
    return np.asarray(im, dtype=np.float32)


def bilinear(img: np.ndarray, sx: np.ndarray, sy: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    sx = np.clip(sx, 0, w - 1.001)
    sy = np.clip(sy, 0, h - 1.001)
    x0 = np.floor(sx).astype(np.int32)
    y0 = np.floor(sy).astype(np.int32)
    fx = (sx - x0)[..., None]
    fy = (sy - y0)[..., None]
    a = img[y0, x0]
    b = img[y0, x0 + 1]
    c = img[y0 + 1, x0]
    d = img[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def main() -> None:
    base_im = Image.open(BASE).convert("RGB")
    W, H = base_im.size
    base = np.asarray(base_im, dtype=np.float32)
    crop = base[CROP_Y:CROP_Y + CROP, :CROP].copy()
    keys = {1: load_key("eyes-half.png"), 2: load_key("eyes-closed.png")}
    m_boy = eye_mask(BOY_EYES)[..., None]
    m_girl = eye_mask(GIRL_EYES)[..., None]

    # Warp region & weights (full-image coords), computed once
    y_lo, y_hi = 150, 960
    yy, xx = np.mgrid[y_lo:y_hi, 0:W].astype(np.float32)
    w_y = smoothstep(170, 330, yy) * (1 - smoothstep(760, 880, yy))
    s_girl = smoothstep(410, 500, xx)
    w_boy = w_y * (1 - s_girl)
    w_girl = w_y * s_girl
    # keep hands perfectly still
    for (x0, y0, x1, y1) in [(0, 790, 230, 1000), (400, 790, 560, 1000), (720, 840, 905, 1000)]:
        hm = np.ones_like(yy)
        inside = (xx > x0) & (xx < x1) & (yy > y0) & (yy < y1)
        hm[inside] = 0
        w_boy *= hm
        w_girl *= hm
    w_boy = np.asarray(Image.fromarray((w_boy * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    w_girl = np.asarray(Image.fromarray((w_girl * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255

    if FRAMES_DIR.exists():
        shutil.rmtree(FRAMES_DIR)
    FRAMES_DIR.mkdir(parents=True)
    OUT.mkdir(parents=True, exist_ok=True)

    for i in range(N):
        t = i / N
        frame = base.copy()
        fc = crop.copy()
        sb, sg = blink_state(i, 7), blink_state(i, 21)
        if sb:
            fc = fc * (1 - m_boy) + keys[sb] * m_boy
        if sg:
            fc = fc * (1 - m_girl) + keys[sg] * m_girl
        frame[CROP_Y:CROP_Y + CROP, :CROP] = fc

        a_boy = math.radians(SWAY_DEG * math.sin(2 * math.pi * t))
        a_girl = math.radians(-SWAY_DEG * math.sin(2 * math.pi * t + 0.9))
        dx = np.zeros_like(xx)
        dy = np.zeros_like(yy)
        for (px, py), ang, wgt in ((BOY_PIVOT, a_boy, w_boy), (GIRL_PIVOT, a_girl, w_girl)):
            c, s = math.cos(-ang), math.sin(-ang)
            rx, ry = xx - px, yy - py
            sx = px + c * rx - s * ry
            sy = py + s * rx + c * ry
            dx += wgt * (sx - xx)
            dy += wgt * (sy - yy)
        region = frame[y_lo:y_hi]
        src = frame.copy()
        warped = bilinear(src, xx + dx, yy + dy)
        moving = (np.abs(dx) + np.abs(dy)) > 1e-3
        region[moving] = warped[moving]
        frame[y_lo:y_hi] = region
        Image.fromarray(np.clip(frame + 0.5, 0, 255).astype(np.uint8)).save(FRAMES_DIR / f"f{i:03d}.png")

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    fps = 1000 / MS
    pattern = str(FRAMES_DIR / "f%03d.png")
    outputs = {
        "gif_full": (OUT / "小文小感-聊天背景-眨眼晃头-905x2048.gif", W),
        "gif_720": (OUT / "小文小感-聊天背景-眨眼晃头-720x1630.gif", 720),
    }
    for _, (path, width) in outputs.items():
        scale = f"scale={width}:-2:flags=lanczos," if width != W else ""
        vf = (f"{scale}split[a][b];[a]palettegen=max_colors=256:stats_mode=full[p];"
              f"[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
        subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", f"{fps}", "-i", pattern,
                        "-filter_complex", vf, "-loop", "0", str(path)], check=True)
    mp4 = OUT / "小文小感-聊天背景-眨眼晃头-905x2048.mp4"
    # 3 loops in the MP4 so it plays smoothly as a live wallpaper
    subprocess.run([ff, "-y", "-loglevel", "error", "-stream_loop", "2", "-framerate", f"{fps}", "-i", pattern,
                    "-vf", "scale=906:2048:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "16",
                    "-preset", "slow", "-movflags", "+faststart", str(mp4)], check=True)

    # 铺满版：裁出人物区域 1:1，人物铺满整张画面（动作与完整版完全相同）
    sq_top = 200
    for path, width in ((OUT / "小文小感-聊天背景-眨眼晃头-铺满版-905x905.gif", W),
                        (OUT / "小文小感-聊天背景-眨眼晃头-铺满版-480x480.gif", 480)):
        scale = f",scale={width}:{width}:flags=lanczos" if width != W else ""
        vf = (f"crop={W}:{W}:0:{sq_top}{scale},split[a][b];[a]palettegen=max_colors=256:stats_mode=full[p];"
              f"[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
        subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", f"{fps}", "-i", pattern,
                        "-filter_complex", vf, "-loop", "0", str(path)], check=True)

    manifest = {
        "source": str(BASE.relative_to(REPO)),
        "frames": N, "frame_ms": MS, "loop_seconds": N * MS / 1000,
        "sway_deg": SWAY_DEG,
        "outputs": {p.name: p.stat().st_size for p in sorted(OUT.iterdir())},
    }
    (HERE / "output-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
