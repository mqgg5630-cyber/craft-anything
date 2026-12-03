#!/usr/bin/env python3
"""把满幅场景图预处理成小红书拼豆风格：背景压成单一干净底色，人物保留。

思路：
1. 用大幅高斯模糊估计"背景底色场"（人物边缘外的区域是平滑的）。
2. 逐像素与背景场比较，差异大的判定为前景（人物/主体）。
3. 对前景做形态学闭运算 + 轻微羽化，去掉光晕。
4. 合成：背景 → 干净底色（默认白），前景 → 原图颜色。
输出供 perler_pattern 做低色数量化，得到干净、清晰的拼豆图纸。
"""
import argparse
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageFilter


def estimate_background(arr, sigma=60):
    """大幅高斯模糊得到背景底色场。"""
    im = Image.fromarray(arr.astype(np.uint8))
    blurred = np.asarray(im.filter(ImageFilter.GaussianBlur(sigma))).astype(np.float32)
    return blurred


def build_mask(arr, bg, diff_thr=55):
    """前景掩码：与背景场差异超过阈值。"""
    diff = np.abs(arr.astype(np.float32) - bg).sum(2)
    mask = diff > diff_thr
    # 形态学：先闭运算填洞，再开运算去噪点
    from PIL import ImageFilter as _IF
    m = Image.fromarray((mask * 255).astype(np.uint8))
    m = m.filter(_IF.MinFilter(7)).filter(_IF.MaxFilter(7))
    m = m.filter(_IF.MaxFilter(5)).filter(_IF.MinFilter(3))
    return (np.asarray(m) > 127).astype(np.float32)


def feather(mask, radius=2):
    """羽化边缘，避免硬边。"""
    im = Image.fromarray((mask * 255).astype(np.uint8))
    im = im.filter(ImageFilter.GaussianBlur(radius))
    return (np.asarray(im) / 255.0).astype(np.float32)


def process(path, out_path, bg_color=(255, 255, 255), sigma=60, diff_thr=55, feather_r=2):
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im)
    bg = estimate_background(arr, sigma=sigma)
    mask = build_mask(arr, bg, diff_thr=diff_thr)
    alpha = feather(mask, feather_r)
    a3 = alpha[..., None]
    bgc = np.array(bg_color, dtype=np.float32)
    out = a3 * arr.astype(np.float32) + (1.0 - a3) * bgc
    out = np.clip(out, 0, 255).astype(np.uint8)
    Image.fromarray(out).save(out_path, quality=95)
    fg_frac = float(alpha.mean())
    return fg_frac


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("-o", "--outdir", required=True)
    ap.add_argument("--bg", default="255,255,255", help="背景底色 RGB，逗号分隔")
    ap.add_argument("--sigma", type=float, default=60)
    ap.add_argument("--diff-thr", type=float, default=55)
    ap.add_argument("--feather", type=float, default=2)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    bgc = tuple(int(x) for x in args.bg.split(","))
    for p in args.inputs:
        out = os.path.join(args.outdir, os.path.basename(p))
        frac = process(p, out, bg_color=bgc, sigma=args.sigma,
                       diff_thr=args.diff_thr, feather_r=args.feather)
        print(f"{os.path.basename(p)} -> {out}  前景占比 {frac*100:.1f}%")


if __name__ == "__main__":
    main()
