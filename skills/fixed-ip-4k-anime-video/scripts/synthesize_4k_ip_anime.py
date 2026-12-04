#!/usr/bin/env python3
"""
Local Zero-API Fixed-IP 2D Anime Micro-Drama Synthesizer (`synthesize_4k_ip_anime.py`).

Builds a smooth 30fps vertical anime short matching `couple-wallpaper.jpg`'s exact 905:2048
aspect ratio (`1080x2444`) from 4K-upscaled fixed-IP plates + RGBA transparent character sprites,
with 2D spring breathing, head-tilt motion, floating watercolor hearts/petals, crossfades, and
lossless audio muxing from an optional reference MP4/MP3 BGM track.
"""

from __future__ import annotations

import argparse
import math
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

VIDEO_W, VIDEO_H = 1080, 2444  # Exact 905:2048 aspect ratio (1080 / 2444 = 0.4418985)
FPS = 30


def draw_heart(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, rgba: tuple[int, int, int, int]) -> None:
    pts = []
    for i in range(36):
        t = 2.0 * math.pi * i / 36.0
        x = 16.0 * (math.sin(t) ** 3)
        y = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 18.0, cy + y * size / 18.0))
    draw.polygon(pts, fill=rgba)


def fit_cover(im: Image.Image, w: int, h: int) -> Image.Image:
    return ImageOps.fit(im.convert("RGB"), (w, h), method=Image.Resampling.LANCZOS)


def animate_sprite(sprite: Image.Image, target_w: int, t: float, phase_offset: float = 0.0) -> Image.Image:
    ratio = target_w / float(sprite.width)
    bw, bh = target_w, max(1, int(round(sprite.height * ratio)))
    sx = 1.0 + 0.026 * math.sin(2.0 * math.pi * 0.85 * t + phase_offset)
    sy = 1.0 - 0.026 * math.sin(2.0 * math.pi * 0.85 * t + phase_offset)
    ang = 2.1 * math.sin(2.0 * math.pi * 0.42 * t + phase_offset)
    resized = sprite.resize((int(round(bw * sx)), int(round(bh * sy))), Image.Resampling.BICUBIC)
    return resized.rotate(ang, resample=Image.Resampling.BICUBIC, expand=True)


def render_episode(
    couple_4k_path: Path,
    xiaowen_4k_path: Path,
    xiaogan_4k_path: Path,
    sprites: dict[str, Path],
    bgm_source: Path | None,
    output_mp4: Path,
    duration_sec: float = 16.4,
) -> None:
    couple_im = Image.open(couple_4k_path).convert("RGB")
    xw_im = Image.open(xiaowen_4k_path).convert("RGB")
    xg_im = Image.open(xiaogan_4k_path).convert("RGB")
    sp = {k: Image.open(v).convert("RGBA") for k, v in sprites.items()}

    # Soft dreamy backdrop derived from blurred couple-wallpaper
    dreamy_bg = fit_cover(couple_im, VIDEO_W, VIDEO_H).filter(ImageFilter.GaussianBlur(42))
    white_veil = Image.new("RGB", (VIDEO_W, VIDEO_H), (254, 249, 244))
    dreamy_bg = Image.blend(dreamy_bg, white_veil, 0.72)

    total_frames = int(round(duration_sec * FPS))
    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    output_mp4.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        ffmpeg_bin,
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{VIDEO_W}x{VIDEO_H}",
        "-r",
        str(FPS),
        "-i",
        "-",
    ]
    if bgm_source is not None and bgm_source.is_file():
        cmd += ["-i", str(bgm_source), "-map", "0:v:0", "-map", "1:a:0?", "-shortest", "-c:a", "aac", "-b:a", "160k"]
    cmd += [
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-movflags",
        "+faststart",
        str(output_mp4),
    ]

    particles = [
        (0.14, 0.86, 16.0, (255, 162, 182), 0.00),
        (0.32, 0.92, 12.0, (255, 188, 158), 0.21),
        (0.52, 0.88, 19.0, (255, 148, 174), 0.43),
        (0.71, 0.94, 13.5, (255, 196, 170), 0.62),
        (0.87, 0.84, 15.5, (255, 158, 186), 0.81),
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    def make_act_frame(act_id: int, local_t: float, global_t: float) -> Image.Image:
        if act_id == 1:
            # Act 1: 4K Couple Wallpaper gentle breathing zoom + warm morning sun-rays
            zoom = 1.0 + 0.065 * (local_t / 4.4)
            zw, zh = int(round(VIDEO_W * zoom)), int(round(VIDEO_H * zoom))
            base = fit_cover(couple_im, zw, zh)
            left = (zw - VIDEO_W) // 2
            top = int(round((zh - VIDEO_H) * 0.28))
            frame = base.crop((left, top, left + VIDEO_W, top + VIDEO_H)).convert("RGBA")
        elif act_id == 2:
            # Act 2: Xiaowen heart + Xiaogan heart sprites bouncing interactively toward center
            frame = dreamy_bg.copy().convert("RGBA")
            slide = min(1.0, local_t / 0.9)
            ease = 1.0 - (1.0 - slide) ** 3
            s_left = animate_sprite(sp["xw_heart"], 500, global_t, 0.0)
            s_right = animate_sprite(sp["xg_heart"], 520, global_t, 1.4)
            lx = int(round(-160 + ease * 210))
            rx = int(round(VIDEO_W - s_right.width + 160 - ease * 210))
            ly = 880 + int(round(14.0 * math.sin(global_t * 2.6)))
            ry = 850 + int(round(14.0 * math.sin(global_t * 2.6 + 1.1)))
            frame.alpha_composite(s_left, (lx, ly))
            frame.alpha_composite(s_right, (rx, ry))
            # Center blooming heart between them
            hl = Image.new("RGBA", (VIDEO_W, VIDEO_H), (0, 0, 0, 0))
            hd = ImageDraw.Draw(hl)
            pulse = 1.0 + 0.16 * math.sin(global_t * 4.5)
            draw_heart(hd, VIDEO_W * 0.5, 760, 48.0 * pulse, (255, 140, 168, 215))
            frame = Image.alpha_composite(frame, hl)
        elif act_id == 3:
            # Act 3: 3-stage chibi couple interaction (peek -> bump heads -> cuddle smile)
            frame = dreamy_bg.copy().convert("RGBA")
            if local_t < 1.45:
                key = "couple_peek"
            elif local_t < 2.90:
                key = "couple_bump"
            else:
                key = "couple_cuddle"
            s_mid = animate_sprite(sp[key], 860, global_t, 0.5)
            mx = (VIDEO_W - s_mid.width) // 2
            my = (VIDEO_H - s_mid.height) // 2 - 40 + int(round(12.0 * math.sin(global_t * 3.0)))
            frame.alpha_composite(s_mid, (mx, my))

            s_k1 = animate_sprite(sp["xw_kiss"], 330, global_t, 0.8)
            s_k2 = animate_sprite(sp["xg_kiss"], 340, global_t, 2.1)
            frame.alpha_composite(s_k1, (90, 380))
            frame.alpha_composite(s_k2, (VIDEO_W - s_k2.width - 90, 370))
        else:
            # Act 4: Twin rounded 4K avatar cards + warm couple finale
            frame = dreamy_bg.copy().convert("RGBA")
            card_sz = 430
            for idx, (src_im, cx) in enumerate(((xw_im, 295), (xg_im, VIDEO_W - 295))):
                fitted = ImageOps.fit(src_im, (card_sz, card_sz), method=Image.Resampling.LANCZOS)
                mask = Image.new("L", (card_sz, card_sz), 0)
                ImageDraw.Draw(mask).rounded_rectangle((0, 0, card_sz - 1, card_sz - 1), radius=96, fill=255)
                card = Image.new("RGBA", (card_sz + 24, card_sz + 24), (0, 0, 0, 0))
                ImageDraw.Draw(card).rounded_rectangle((0, 0, card_sz + 23, card_sz + 23), radius=108, fill=(255, 255, 255, 245))
                card.paste(fitted, (12, 12), mask)
                bob = int(round(10.0 * math.sin(global_t * 2.2 + idx * 1.5)))
                frame.alpha_composite(card, (cx - (card_sz + 24) // 2, 520 + bob))

            s_bot = animate_sprite(sp["couple_cuddle"], 740, global_t, 0.3)
            frame.alpha_composite(s_bot, ((VIDEO_W - s_bot.width) // 2, 1140))

        # Global floating watercolor hearts & warm bokeh
        p_layer = Image.new("RGBA", (VIDEO_W, VIDEO_H), (0, 0, 0, 0))
        p_draw = ImageDraw.Draw(p_layer)
        for px_r, py_r, p_sz, p_rgb, p_off in particles:
            prog = (global_t * 0.16 + p_off) % 1.0
            alpha = int(185 * math.sin(math.pi * prog))
            cx = px_r * VIDEO_W + 28.0 * math.sin(2.0 * math.pi * prog * 2.0 + p_off * 6.0)
            cy = (py_r - 0.62 * prog) * VIDEO_H
            draw_heart(p_draw, cx, cy, p_sz, (p_rgb[0], p_rgb[1], p_rgb[2], alpha))
        return Image.alpha_composite(frame, p_layer).convert("RGB")

    # Act boundaries with 0.45s smooth crossfades: [0, 4.1], [4.1, 8.2], [8.2, 12.5], [12.5, end]
    cuts = [4.1, 8.2, 12.5]
    fade_w = 0.45

    for i in range(total_frames):
        t = i / float(FPS)
        if t < cuts[0]:
            act, lt = 1, t
        elif t < cuts[1]:
            act, lt = 2, t - cuts[0]
        elif t < cuts[2]:
            act, lt = 3, t - cuts[1]
        else:
            act, lt = 4, t - cuts[2]

        cur = make_act_frame(act, lt, t)
        for idx_c, c_time in enumerate(cuts):
            if c_time - fade_w <= t < c_time:
                alpha_blend = (t - (c_time - fade_w)) / fade_w
                nxt = make_act_frame(idx_c + 2, 0.0, t)
                cur = Image.blend(cur, nxt, alpha_blend)
                break

        proc.stdin.write(np.asarray(cur, dtype=np.uint8).tobytes())

    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg failed ({ret}): {stderr_out[-1200:]}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize Fixed-IP 2D Anime Micro-Drama MP4")
    parser.add_argument("--couple-4k", required=True, type=Path)
    parser.add_argument("--xiaowen-4k", required=True, type=Path)
    parser.add_argument("--xiaogan-4k", required=True, type=Path)
    parser.add_argument("--sprites-dir", required=True, type=Path)
    parser.add_argument("--bgm", type=Path, default=None)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    sprites = {
        "couple_peek": args.sprites_dir / "双人一起探头_4K透明底.png",
        "couple_bump": args.sprites_dir / "双人碰头_4K透明底.png",
        "couple_cuddle": args.sprites_dir / "双人贴贴微笑_4K透明底.png",
        "xw_heart": args.sprites_dir / "小文比心_4K透明底.png",
        "xg_heart": args.sprites_dir / "小感比心-body_4K透明底.png",
        "xw_kiss": args.sprites_dir / "小文飞吻_4K透明底.png",
        "xg_kiss": args.sprites_dir / "小感飞吻-body_4K透明底.png",
    }
    render_episode(args.couple_4k, args.xiaowen_4k, args.xiaogan_4k, sprites, args.bgm, args.output)
    print(f"Synthesized {args.output} ({args.output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
