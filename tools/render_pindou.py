#!/usr/bin/env python3
"""清晰简洁的拼豆图纸渲染器（小红书风格）。

读取 perler_pattern.py 生成的 JSON，输出四张图：
  _pattern.png      彩色大格图纸，每格填色并居中标注色号，粗黑网格
  _pattern_code.png 黑白编号图，白底黑格，仅标色号（打印友好）
  _preview.png      圆豆立体预览
  _legend.png       色号图例（色块+色号+用量）

设计目标：格子大、网格清晰、色号可读，人物轮廓干净。
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

GRID_LINE = (20, 20, 20)
WHITE = (255, 255, 255)


def load_font(size):
    for name in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if os.path.exists(name):
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def draw_round_beads(grid, colors, cell, r_ratio=0.42, gap_c=2, gap_r=2):
    """圆豆预览：每个格子画一个带高光的圆豆。"""
    rows, cols = len(grid), len(grid[0])
    cw, ch = cell - gap_c, cell - gap_r
    r = min(cw, ch) * r_ratio
    W, H = cols * cell, rows * cell
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img, "RGBA")
    for y, row in enumerate(grid):
        for x, code in enumerate(row):
            if not code:
                continue
            rgb = tuple(colors[code]["rgb"])
            cx = x * cell + cell // 2
            cy = y * cell + cell // 2
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb)
            # 高光
            hr = r * 0.32
            d.ellipse([cx - r * 0.3, cy - r * 0.5, cx + hr, cy - r * 0.15],
                      fill=tuple(min(255, c + 60) for c in rgb))
    return img


def draw_pattern(grid, colors, cell, mode):
    """mode: 'color' 彩色图纸 | 'code' 黑白编号图"""
    rows, cols = len(grid), len(grid[0])
    W, H = cols * cell, rows * cell
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    # 字号根据格子大小自适应
    fsize = max(10, int(cell * 0.42))
    font = load_font(fsize)
    for y, row in enumerate(grid):
        for x, code in enumerate(row):
            if not code:
                continue
            x0, y0 = x * cell, y * cell
            if mode == "color":
                rgb = tuple(colors[code]["rgb"])
                d.rectangle([x0, y0, x0 + cell - 1, y0 + cell - 1], fill=rgb)
            # 网格线（所有格子都画，保证结构清晰）
            d.rectangle([x0, y0, x0 + cell - 1, y0 + cell - 1], outline=GRID_LINE, width=1)
            # 色号居中
            if len(code) <= 4:
                tb = d.textbbox((0, 0), code, font=font)
                tw, th = tb[2] - tb[0], tb[3] - tb[1]
                d.text((x0 + (cell - tw) / 2 - tb[0], y0 + (cell - th) / 2 - tb[1]),
                       code, fill=(255, 255, 255) if mode == "color" else (20, 20, 20), font=font)
    return img


def draw_legend(colors, cell=44):
    items = sorted(colors.items(), key=lambda kv: kv[1]["count"], reverse=True)
    total = sum(v["count"] for v in colors.values())
    title_font = load_font(22)
    body_font = load_font(18)
    scratch = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    label_w = max(scratch.textlength(f"{c}  {colors[c]['rgb']}", font=body_font) for c, _ in items)
    count_w = max(scratch.textlength(f"{v['count']} 颗 ({v['count']/total*100:.1f}%)", font=body_font)
                  for c, v in items)
    W = int(24 + cell + 16 + label_w + 40 + count_w + 24)
    H = 60 + (cell + 12) * len(items) + 20
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    d.text((24, 18), f"拼豆色号图例  |  共 {total} 颗", fill=(20, 20, 20), font=title_font)
    y = 60
    for code, v in items:
        rgb = tuple(v["rgb"])
        d.rectangle([24, y, 24 + cell, y + cell], fill=rgb, outline=(120, 120, 120))
        d.text((24 + cell + 16, y + (cell - 20) // 2), f"{code}", fill=(20, 20, 20), font=body_font)
        d.text((24 + cell + 16 + scratch.textlength(code, font=body_font) + 14,
               y + (cell - 20) // 2),
               f"{v['count']} 颗 ({v['count']/total*100:.1f}%)", fill=(90, 90, 90), font=body_font)
        y += cell + 12
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json_path")
    ap.add_argument("--cell", type=int, default=40, help="格子像素大小（默认 40，越大越清晰）")
    ap.add_argument("--outdir", default=None)
    args = ap.parse_args()
    with open(args.json_path, encoding="utf-8") as f:
        data = json.load(f)
    grid = data["grid"]
    colors = data["colors"]
    base = os.path.splitext(os.path.basename(args.json_path))[0]
    outdir = args.outdir or os.path.dirname(os.path.abspath(args.json_path))
    os.makedirs(outdir, exist_ok=True)
    p = draw_pattern(grid, colors, args.cell, "color")
    p.save(os.path.join(outdir, f"{base}_pattern.png"))
    c = draw_pattern(grid, colors, args.cell, "code")
    c.save(os.path.join(outdir, f"{base}_pattern_code.png"))
    v = draw_round_beads(grid, colors, args.cell)
    v.save(os.path.join(outdir, f"{base}_preview.png"))
    l = draw_legend(colors)
    l.save(os.path.join(outdir, f"{base}_legend.png"))
    print(f"OK {base}: pattern {p.size}, code {c.size}, preview {v.size}, legend {l.size}")


if __name__ == "__main__":
    main()
