#!/usr/bin/env python3
"""小文×小感 20 张双人合体表情包 → 自然动作 GIF（v2 局部骨骼形变）。

与 v1“整张贴纸一起晃”不同，v2 给每张图单独绑“部件”：
  - 头部（含狐耳）：以脖子为支点的局部旋转（歪头、蹭蹭、点头）
  - 身体（左/右角色）：以脚底为支点的摇摆、上下弹跳、呼吸起伏
  - 局部：比心/拉钩/比耶的小手区域单独脉动、摇晃
每个部件是一个柔和椭圆/半边权重的位移场，叠加后做一次反向映射采样，
所以动作只发生在对应部位，边缘平滑无撕裂；背景是纯奶白底，形变不可见。
再按动作叠加氛围特效（飘爱心、闪星星、落雨、飘雪、月亮星星闪烁）。

输入：两套“铺满版” 1600×1600 PNG。输出：480 高清 / 240 微信（<1MB）GIF + 20 宫格动态总览。
"""
from __future__ import annotations

import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
DEL = HERE.parent
SET1 = DEL / "xiaowen-xiaogan-10-duo-stickers/小文小感-10张双人合体表情包-铺满版"
SET2 = DEL / "xiaowen-xiaogan-10-duo-stickers-2/小文小感-10张双人合体表情包-第二套-铺满版"
OUT = HERE / "小文小感-20张双人合体自然动态GIF"
BG = (251, 238, 225)
WORK = 960            # supersampled render size
N = 24                # frames per loop
MS = 80               # ms per frame (1.92 s loop)
FF = imageio_ffmpeg.get_ffmpeg_exe()


# ----------------------------------------------------------------- rig parts
def head(cx, cy, deg, ph=0.0, f=1, rx=0.22, ry=0.30):
    """Head + fox ears tilt about the neck."""
    return dict(w=("ell", cx, cy - 0.06, rx, ry), m="rot", p=(cx, cy + 0.20), a=deg, ph=ph, f=f)


def body(side, split, deg=0.0, ty=0.0, tx=0.0, ph=0.0, f=1, pivot=None, wave="sin"):
    px = pivot[0] if pivot else (split / 2 if side == "L" else (1 + split) / 2)
    py = pivot[1] if pivot else 1.0
    parts = []
    if deg:
        parts.append(dict(w=("side", side, split), m="rot", p=(px, py), a=deg, ph=ph, f=f, wave=wave))
    if ty or tx:
        parts.append(dict(w=("side", side, split), m="tr", t=(tx, ty), ph=ph, f=f, wave=wave))
    return parts


def whole(deg=0.0, ty=0.0, sy=0.0, ph=0.0, f=1, pivot=(0.5, 1.0), wave="sin"):
    parts = []
    if deg:
        parts.append(dict(w=("all",), m="rot", p=pivot, a=deg, ph=ph, f=f, wave=wave))
    if ty:
        parts.append(dict(w=("all",), m="tr", t=(0.0, ty), ph=ph, f=f, wave=wave))
    if sy:
        parts.append(dict(w=("all",), m="sc", p=pivot, s=(0.0, sy), ph=ph, f=f, wave=wave))
    return parts


def local(cx, cy, r, *, scale=0.0, sx=0.0, sy=0.0, tx=0.0, ty=0.0, deg=0.0, pivot=None, ph=0.0, f=1, wave="sin"):
    w = ("ell", cx, cy, r, r)
    parts = []
    if scale or sx or sy:
        parts.append(dict(w=w, m="sc", p=(cx, cy), s=(sx or scale, sy or scale), ph=ph, f=f, wave=wave))
    if tx or ty:
        parts.append(dict(w=w, m="tr", t=(tx, ty), ph=ph, f=f, wave=wave))
    if deg:
        parts.append(dict(w=w, m="rot", p=pivot or (cx, cy + r), a=deg, ph=ph, f=f, wave=wave))
    return parts


# effects: (kind, params)
def fx(kind, **kw):
    return dict(kind=kind, **kw)


S1, S2 = SET1, SET2
CONFIG = [
    # file, parts, effects
    (S1 / "01-亲亲贴贴冒爱心.png",
     [head(0.33, 0.33, 2.0, 0.0), head(0.68, 0.35, -2.5, 0.0), *whole(sy=0.010, ph=0.25)],
     [fx("hearts", x=0.50, y=0.46, n=3, spread=0.10, rise=0.30, size=0.045)]),
    (S1 / "02-紧紧抱抱.png",
     [*whole(deg=1.8), *whole(sy=0.012, ph=0.25, f=1), head(0.35, 0.33, 1.2, 0.5), head(0.68, 0.33, 1.2, 0.5)],
     [fx("hearts", x=0.50, y=0.18, n=2, spread=0.20, rise=0.15, size=0.035)]),
    (S1 / "03-脸颊贴贴蹭.png",
     [head(0.35, 0.35, 2.8, 0.0, f=2), head(0.68, 0.35, 2.8, 0.0, f=2), *whole(sy=0.008, ph=0.25)],
     [fx("hearts", x=0.52, y=0.30, n=2, spread=0.12, rise=0.18, size=0.032)]),
    (S1 / "04-击掌欢呼.png",
     [*whole(ty=-0.020, f=2, wave="hop"), local(0.52, 0.20, 0.13, scale=0.06, f=2, wave="hop")[0],
      head(0.25, 0.32, 2.0, 0.0), head(0.70, 0.33, -2.0, 0.0)],
     [fx("sparkles", pts=[(0.43, 0.10), (0.62, 0.08), (0.52, 0.04), (0.40, 0.24), (0.66, 0.24)], size=0.035)]),
    (S1 / "05-十指相扣牵手.png",
     [*body("L", 0.52, deg=1.8, ph=0.0), *body("R", 0.52, deg=1.8, ph=0.0),
      head(0.30, 0.25, 2.2, 0.25), head(0.72, 0.27, 2.2, 0.75)],
     [fx("hearts", x=0.52, y=0.62, n=2, spread=0.06, rise=0.22, size=0.032)]),
    (S1 / "06-合体比心.png",
     [*local(0.50, 0.68, 0.13, scale=0.06, f=2, wave="hop"), head(0.30, 0.33, 2.4, 0.0), head(0.68, 0.36, -2.4, 0.0)],
     [fx("hearts", x=0.50, y=0.58, n=3, spread=0.10, rise=0.28, size=0.040)]),
    (S1 / "07-摸头杀.png",
     [*local(0.62, 0.30, 0.26, ty=0.014, f=2, wave="hop"), head(0.68, 0.38, 1.8, 0.0), head(0.30, 0.33, -1.4, 0.5)],
     [fx("hearts", x=0.82, y=0.20, n=2, spread=0.08, rise=0.15, size=0.030)]),
    (S1 / "08-背背抱抱.png",
     [*whole(deg=1.6), head(0.65, 0.37, 2.4, 0.25), head(0.33, 0.33, 1.4, 0.75), *whole(sy=0.008, ph=0.5)],
     [fx("hearts", x=0.50, y=0.15, n=2, spread=0.20, rise=0.12, size=0.032)]),
    (S1 / "09-耳贴耳悄悄话.png",
     [*body("R", 0.50, tx=-0.010, ph=0.0), head(0.70, 0.33, -2.0, 0.0), head(0.30, 0.35, 2.4, 0.15)],
     [fx("sparkles", pts=[(0.44, 0.18), (0.48, 0.10), (0.40, 0.08)], size=0.028)]),
    (S1 / "10-一起跳跃.png",
     [*whole(ty=-0.030, f=1, wave="hop"), *whole(sy=-0.012, f=1, wave="land"),
      head(0.30, 0.30, 2.5, 0.0, f=2), head(0.65, 0.30, -2.5, 0.0, f=2)],
     [fx("sparkles", pts=[(0.08, 0.30), (0.92, 0.25), (0.15, 0.15), (0.88, 0.45)], size=0.035)]),
    (S2 / "11-公主抱.png",
     [*whole(deg=2.4, pivot=(0.5, 0.95)), head(0.68, 0.33, 1.8, 0.5), head(0.33, 0.33, -1.2, 0.0)],
     [fx("hearts", x=0.80, y=0.20, n=3, spread=0.08, rise=0.18, size=0.038)]),
    (S2 / "12-依偎睡觉.png",
     [*whole(sy=0.014, f=1, ph=0.25), head(0.35, 0.30, 1.0, 0.0), head(0.65, 0.32, 1.0, 0.0)],
     [fx("twinkle", pts=[(0.72, 0.05), (0.79, 0.07), (0.76, 0.11), (0.84, 0.10), (0.68, 0.10)], size=0.026)]),
    (S2 / "13-共撑一把伞.png",
     [*whole(deg=1.0), head(0.30, 0.30, 1.8, 0.0), head(0.62, 0.37, 1.8, 0.5)],
     [fx("rain", cols=[0.05, 0.12, 0.19, 0.84, 0.91, 0.97], size=0.03)]),
    (S2 / "14-比耶自拍.png",
     [*whole(ty=-0.010, f=2, wave="hop"),
      *local(0.24, 0.60, 0.10, deg=7.0, pivot=(0.25, 0.70), f=2),
      *local(0.78, 0.53, 0.10, deg=-7.0, pivot=(0.78, 0.63), f=2),
      head(0.30, 0.33, 1.8, 0.0), head(0.65, 0.33, -1.8, 0.0)],
     [fx("sparkles", pts=[(0.06, 0.45), (0.95, 0.40), (0.10, 0.20), (0.92, 0.70)], size=0.032)]),
    (S2 / "15-捏脸揉脸.png",
     [*local(0.36, 0.40, 0.17, sx=-0.035, sy=0.02, f=2, wave="hop"), head(0.68, 0.32, 2.8, 0.0, f=2)],
     [fx("sparkles", pts=[(0.12, 0.42), (0.20, 0.36), (0.60, 0.40)], size=0.026)]),
    (S2 / "16-共围一条围巾.png",
     [*whole(deg=1.2), *whole(sy=0.008, ph=0.25), head(0.30, 0.33, 1.8, 0.0), head(0.65, 0.38, -1.8, 0.0)],
     [fx("snow", n=12, size=0.018)]),
    (S2 / "17-靠肩看星星.png",
     [*whole(sy=0.010, ph=0.25), head(0.62, 0.38, 1.4, 0.0), head(0.37, 0.33, 1.0, 0.5)],
     [fx("twinkle", pts=[(0.50, 0.05), (0.58, 0.09), (0.66, 0.04), (0.74, 0.08), (0.44, 0.10)], size=0.030),
      fx("shooting", x0=0.82, y0=0.02, x1=0.55, y1=0.14)]),
    (S2 / "18-拉钩约定.png",
     [*local(0.50, 0.55, 0.12, ty=0.016, f=2), head(0.32, 0.30, 2.0, 0.0), head(0.68, 0.33, -2.0, 0.0)],
     [fx("hearts", x=0.50, y=0.46, n=2, spread=0.05, rise=0.22, size=0.032)]),
    (S2 / "19-生气哄哄.png",
     [head(0.68, 0.36, 3.0, 0.0, f=2), *body("L", 0.50, ty=0.012, ph=0.0, f=2, wave="hop"), head(0.30, 0.33, 2.0, 0.25)],
     [fx("sweat", x=0.47, y=0.06, size=0.03)]),
    (S2 / "20-牵手转圈跳舞.png",
     [*whole(deg=3.5, pivot=(0.5, 0.88)), *body("L", 0.50, ty=-0.014, f=2, wave="hop"),
      *body("R", 0.50, ty=-0.014, ph=0.5, f=2, wave="hop"), head(0.30, 0.30, 2.0, 0.0, f=2), head(0.65, 0.32, -2.0, 0.0, f=2)],
     [fx("sparkles", pts=[(0.08, 0.40), (0.93, 0.25), (0.12, 0.20), (0.90, 0.55)], size=0.032)]),
]


# ----------------------------------------------------------------- math
def wave(kind: str, t: float, f: int, ph: float) -> float:
    x = 2 * math.pi * (f * t + ph)
    if kind == "hop":   # 0..1..0 bounce, always one direction
        return abs(math.sin(x / 2 if f else x))
    if kind == "land":  # squash right after landing
        v = math.cos(x)
        return max(0.0, v) ** 4
    return math.sin(x)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def weight(spec, X, Y):
    k = spec[0]
    if k == "all":
        return np.ones_like(X)
    if k == "side":
        _, side, split = spec
        s = smoothstep(split - 0.07, split + 0.07, X)
        return 1 - s if side == "L" else s
    _, cx, cy, rx, ry = spec
    d = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)
    return 1 - smoothstep(0.55, 1.0, d)


def bilinear(img, sx, sy):
    h, w = img.shape[:2]
    sx = np.clip(sx, 0, w - 1.001)
    sy = np.clip(sy, 0, h - 1.001)
    x0 = sx.astype(np.int32)
    y0 = sy.astype(np.int32)
    fx_ = (sx - x0)[..., None]
    fy_ = (sy - y0)[..., None]
    a, b = img[y0, x0], img[y0, x0 + 1]
    c, d = img[y0 + 1, x0], img[y0 + 1, x0 + 1]
    return (a * (1 - fx_) + b * fx_) * (1 - fy_) + (c * (1 - fx_) + d * fx_) * fy_


# ----------------------------------------------------------------- effects
def draw_heart(d, cx, cy, s, fill):
    r = s * 0.5
    d.ellipse((cx - r, cy - r * 0.9, cx, cy + r * 0.1), fill=fill)
    d.ellipse((cx, cy - r * 0.9, cx + r, cy + r * 0.1), fill=fill)
    d.polygon([(cx - r * 0.97, cy - r * 0.25), (cx + r * 0.97, cy - r * 0.25), (cx, cy + r * 1.05)], fill=fill)


def draw_star4(d, cx, cy, s, fill):
    k = 0.22
    d.polygon([(cx, cy - s), (cx + s * k, cy - s * k), (cx + s, cy), (cx + s * k, cy + s * k),
               (cx, cy + s), (cx - s * k, cy + s * k), (cx - s, cy), (cx - s * k, cy - s * k)], fill=fill)


def effects(ov: Image.Image, items, t: float):
    d = ImageDraw.Draw(ov)
    W = ov.size[0]
    for e in items:
        k = e["kind"]
        if k == "hearts":
            for j in range(e["n"]):
                ph = (t + j / e["n"]) % 1.0
                x = (e["x"] + e["spread"] * math.sin(2 * math.pi * (ph + j * 0.37)) * 0.6 + (j - (e["n"] - 1) / 2) * e["spread"] / max(e["n"] - 1, 1)) * W
                y = (e["y"] - e["rise"] * ph) * W
                a = int(235 * math.sin(math.pi * ph))
                s = e["size"] * W * (0.7 + 0.5 * math.sin(math.pi * ph))
                draw_heart(d, x, y, s, (240, 120, 140, a))
        elif k in ("sparkles", "twinkle"):
            col = (236, 186, 70) if k == "sparkles" else (245, 200, 90)
            for j, (x, y) in enumerate(e["pts"]):
                ph = (t * (2 if k == "twinkle" else 1) + j * 0.29) % 1.0
                v = math.sin(math.pi * ph)
                draw_star4(d, x * W, y * W, e["size"] * W * (0.35 + 0.65 * v), col + (int(60 + 195 * v),))
        elif k == "rain":
            for j, x in enumerate(e["cols"]):
                for rep in range(2):
                    ph = (t + j * 0.31 + rep * 0.5) % 1.0
                    y = (-0.05 + 1.1 * ph) * W
                    s = e["size"] * W
                    d.ellipse((x * W - s * 0.22, y - s * 0.6, x * W + s * 0.22, y + s * 0.6), fill=(140, 190, 235, 200))
        elif k == "snow":
            rng = np.random.default_rng(7)
            xs = rng.uniform(0.04, 0.96, e["n"])
            offs = rng.uniform(0, 1, e["n"])
            for j in range(e["n"]):
                ph = (t + offs[j]) % 1.0
                x = (xs[j] + 0.02 * math.sin(2 * math.pi * (ph * 2 + j * 0.3))) * W
                y = (-0.03 + 1.06 * ph) * W
                s = e["size"] * W * (0.7 + 0.3 * (j % 3) / 2)
                d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, 235), outline=(190, 205, 225, 220), width=max(1, W // 400))
        elif k == "shooting":
            ph = (t * 1.0) % 1.0
            if ph < 0.45:
                q = ph / 0.45
                x = e["x0"] + (e["x1"] - e["x0"]) * q
                y = e["y0"] + (e["y1"] - e["y0"]) * q
                a = int(255 * math.sin(math.pi * q))
                d.line([(x * W, y * W), ((x + 0.06) * W, (y - 0.03) * W)], fill=(245, 205, 110, a), width=max(2, W // 160))
                draw_star4(d, x * W, y * W, 0.022 * W, (245, 200, 90, a))
        elif k == "sweat":
            ph = t % 1.0
            y = (e["y"] + 0.03 * math.sin(math.pi * ph)) * W
            s = e["size"] * W
            a = int(220 * (0.5 + 0.5 * math.sin(2 * math.pi * ph)))
            d.ellipse((e["x"] * W - s * 0.35, y - s * 0.2, e["x"] * W + s * 0.35, y + s * 0.6), fill=(150, 200, 240, a))
            d.polygon([(e["x"] * W - s * 0.33, y + s * 0.05), (e["x"] * W + s * 0.33, y + s * 0.05), (e["x"] * W, y - s * 0.6)], fill=(150, 200, 240, a))


# ----------------------------------------------------------------- render
def flatten(parts):
    out = []
    for p in parts:
        if isinstance(p, list):
            out.extend(p)
        else:
            out.append(p)
    return out


def render(png: Path, parts, fxs) -> list[Image.Image]:
    img = np.asarray(Image.open(png).convert("RGB").resize((WORK, WORK), Image.Resampling.LANCZOS), dtype=np.float32)
    Y, X = np.mgrid[0:WORK, 0:WORK].astype(np.float32) / WORK
    parts = flatten(parts)
    weights = [weight(p["w"], X, Y) for p in parts]
    frames = []
    for i in range(N):
        t = i / N
        dx = np.zeros_like(X)
        dy = np.zeros_like(Y)
        for p, w in zip(parts, weights):
            v = wave(p.get("wave", "sin"), t, p["f"], p["ph"])
            if p["m"] == "rot":
                a = math.radians(p["a"] * v)
                c, s = math.cos(-a), math.sin(-a)
                px, py = p["p"]
                rx, ry = X - px, Y - py
                dx += w * (px + c * rx - s * ry - X)
                dy += w * (py + s * rx + c * ry - Y)
            elif p["m"] == "tr":
                dx += w * (-p["t"][0] * v)
                dy += w * (-p["t"][1] * v)
            elif p["m"] == "sc":
                px, py = p["p"]
                sxv, syv = 1 + p["s"][0] * v, 1 + p["s"][1] * v
                dx += w * ((px + (X - px) / sxv) - X)
                dy += w * ((py + (Y - py) / syv) - Y)
        out = bilinear(img, (X + dx) * WORK, (Y + dy) * WORK)
        fr = Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).convert("RGBA")
        ov = Image.new("RGBA", fr.size, (0, 0, 0, 0))
        effects(ov, fxs, t)
        fr.alpha_composite(ov)
        frames.append(fr.convert("RGB"))
    return frames


def encode(frames: list[Image.Image], size: int, out: Path, colors: int = 256) -> None:
    tmp = Path(tempfile.mkdtemp())
    try:
        for i, f in enumerate(frames):
            f.resize((size, size), Image.Resampling.LANCZOS).save(tmp / f"f{i:03d}.png")
        vf = (f"split[a][b];[a]palettegen=max_colors={colors}:stats_mode=diff[p];"
              f"[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle")
        subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", f"{1000 / MS}", "-i", str(tmp / "f%03d.png"),
                        "-filter_complex", vf, "-loop", "0", str(out)], check=True)
    finally:
        shutil.rmtree(tmp)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    thumbs = []
    for png, parts, fxs in CONFIG:
        frames = render(png, parts, fxs)
        stem = png.stem
        encode(frames, 480, OUT / f"{stem}.gif")
        o240 = OUT / f"{stem}-240.gif"
        for colors in (256, 192, 128, 96):
            encode(frames, 240, o240, colors)
            if o240.stat().st_size < 1_000_000:
                break
        thumbs.append([f.resize((200, 200), Image.Resampling.LANCZOS) for f in frames])
        print(f"{stem}: 480={(OUT / f'{stem}.gif').stat().st_size}  240={o240.stat().st_size}")
    sheet = []
    for i in range(N):
        s = Image.new("RGB", (200 * 5, 200 * 4), BG)
        for k, th in enumerate(thumbs):
            s.paste(th[i], ((k % 5) * 200, (k // 5) * 200))
        sheet.append(s)
    tmp = Path(tempfile.mkdtemp())
    for i, s in enumerate(sheet):
        s.save(tmp / f"f{i:03d}.png")
    vf = "split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle"
    subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", f"{1000 / MS}", "-i", str(tmp / "f%03d.png"),
                    "-filter_complex", vf, "-loop", "0", str(OUT / "00-20张双人合体自然动态总览.gif")], check=True)
    shutil.rmtree(tmp)
    print("done")


if __name__ == "__main__":
    main()
