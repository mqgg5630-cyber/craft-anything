#!/usr/bin/env python3
"""Render perler-bead (拼豆) pattern outputs in the style of clear, printable
Xiaohongshu-style bead diagrams.

For each JSON produced by perler-pattern (grid of color codes + colors table),
render four files (overwriting the originals in place):

  _pattern.png       color pattern with big cells + code labels (main diagram)
  _pattern_code.png  black-and-white code diagram (white cells, black lines,
                     codes only -- the classic printable bead chart)
  _preview.png       3D-look bead preview (round beads with highlights)
  _legend.png        color legend: code swatch + RGB + bead count
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFont

FONT = 'assets/fonts/cjk/NotoSansCJKsc-Regular.otf'


def load(json_path):
    d = json.load(open(json_path))
    grid = d['grid']           # list of rows, each row = list of color codes
    colors = d['colors']       # code -> {rgb, name, count}
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    return d, grid, colors, rows, cols


def font(size):
    return ImageFont.truetype(FONT, size)


def text_color_for(rgb):
    r, g, b = rgb
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    return (255, 255, 255) if lum < 140 else (20, 20, 20)


def draw_code(draw, box, code, rgb, fnt):
    """Draw a color code centered in a box, with stroke for readability."""
    x0, y0, x1, y1 = box
    tc = text_color_for(rgb)
    bbox = draw.textbbox((0, 0), code, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = x0 + (x1 - x0 - tw) / 2 - bbox[0]
    ty = y0 + (y1 - y0 - th) / 2 - bbox[1]
    draw.text((tx, ty), code, font=fnt, fill=tc,
              stroke_width=max(1, fnt.size // 10), stroke_fill=tc)


def render_pattern(grid, colors, rows, cols, out_path, title):
    """Color diagram: big cells filled with color + code label, black grid."""
    cell, line, pad, tpad = 44, 3, 48, 90
    W = pad * 2 + cols * cell + (cols - 1) * line
    H = tpad + rows * cell + (rows - 1) * line + pad
    img = Image.new('RGB', (W, H), (250, 250, 250))
    dr = ImageDraw.Draw(img)
    f_title = font(34)
    f_code = font(17)
    dr.text((pad, 24), title, font=f_title, fill=(20, 20, 20))
    info = f'{cols} 列 x {rows} 行 · 共 {sum(len(r) for r in grid)} 颗豆'
    dr.text((pad, 62), info, font=font(20), fill=(90, 90, 90))
    y = tpad
    for r in grid:
        x = pad
        for code in r:
            rgb = tuple(colors[code]['rgb'])
            dr.rectangle([x, y, x + cell - 1, y + cell - 1], fill=rgb,
                         outline=(20, 20, 20))
            draw_code(dr, (x, y, x + cell, y + cell), code, rgb, f_code)
            x += cell + line
        y += cell + line
    img.save(out_path)
    return img.size


def render_pattern_code(grid, colors, rows, cols, out_path, title):
    """Black-and-white code diagram: white cells, black lines, codes only."""
    cell, line, pad, tpad = 44, 3, 48, 90
    W = pad * 2 + cols * cell + (cols - 1) * line
    H = tpad + rows * cell + (rows - 1) * line + pad
    img = Image.new('RGB', (W, H), (250, 250, 250))
    dr = ImageDraw.Draw(img)
    f_title = font(34)
    dr.text((pad, 24), title, font=f_title, fill=(20, 20, 20))
    info = f'黑白编号图 · {cols} 列 x {rows} 行 · 对照色号图使用'
    dr.text((pad, 62), info, font=font(20), fill=(90, 90, 90))
    y = tpad
    f_code = font(17)
    for r in grid:
        x = pad
        for code in r:
            dr.rectangle([x, y, x + cell - 1, y + cell - 1],
                         fill=(255, 255, 255), outline=(20, 20, 20))
            draw_code(dr, (x, y, x + cell, y + cell), code, (255, 255, 255), f_code)
            x += cell + line
        y += cell + line
    img.save(out_path)
    return img.size


def render_preview(grid, colors, rows, cols, out_path, title):
    """Round-bead preview with highlights on a dark background."""
    cell, pad, tpad = 20, 40, 80
    W = pad * 2 + cols * cell
    H = tpad + rows * cell + pad
    img = Image.new('RGB', (W, H), (30, 32, 38))
    dr = ImageDraw.Draw(img)
    dr.text((pad, 20), title, font=font(30), fill=(240, 240, 240))
    dr.text((pad, 56), '豆子成品效果模拟', font=font(18), fill=(160, 160, 170))
    R = cell * 0.42
    for j, r in enumerate(grid):
        yc = tpad + j * cell + cell / 2
        for i, code in enumerate(r):
            rgb = tuple(colors[code]['rgb'])
            xc = pad + i * cell + cell / 2
            dr.ellipse([xc - R, yc - R, xc + R, yc + R],
                       fill=rgb, outline=(0, 0, 0))
            # highlight
            hr = R * 0.32
            dr.ellipse([xc - R * 0.38, yc - R * 0.42,
                        xc - R * 0.38 + hr * 2, yc - R * 0.42 + hr * 2],
                       fill=(255, 255, 255, 0))
    img.save(out_path)
    return img.size


def render_legend(colors, out_path, title):
    """Color legend: code swatch + RGB + bead count, sorted by code."""
    items = sorted(colors.items(), key=lambda kv: kv[0])
    cols_n = 4
    swatch, gap, pad, tpad = 90, 24, 48, 120
    f_code = font(22)
    f_rgb = font(17)
    row_h = swatch + 16
    W = pad * 2 + cols_n * (swatch + 40) + (cols_n - 1) * gap
    rows_n = (len(items) + cols_n - 1) // cols_n
    H = tpad + rows_n * row_h + pad
    img = Image.new('RGB', (W, H), (250, 250, 250))
    dr = ImageDraw.Draw(img)
    dr.text((pad, 28), title, font=font(34), fill=(20, 20, 20))
    dr.text((pad, 68), f'共 {len(items)} 色 · 按色号排序', font=font(20),
            fill=(90, 90, 90))
    for idx, (code, info) in enumerate(items):
        rr, cc = divmod(idx, cols_n)
        x = pad + cc * (swatch + 40 + gap)
        y = tpad + rr * row_h
        rgb = tuple(info['rgb'])
        dr.rectangle([x, y, x + swatch - 8, y + swatch - 8], fill=rgb,
                     outline=(20, 20, 20))
        draw_code(dr, (x, y, x + swatch, y + swatch), code, rgb, f_code)
        dr.text((x + swatch + 8, y + 14), f'RGB {rgb[0]},{rgb[1]},{rgb[2]}',
                font=f_rgb, fill=(40, 40, 40))
        dr.text((x + swatch + 8, y + 44), f'{info["count"]} 颗',
                font=f_rgb, fill=(90, 90, 90))
    img.save(out_path)
    return img.size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('json_path')
    ap.add_argument('--out-dir', default=None,
                    help='directory to write outputs (default: same as json)')
    ap.add_argument('--title', default='')
    args = ap.parse_args()

    base = os.path.splitext(os.path.basename(args.json_path))[0]
    out_dir = args.out_dir or os.path.dirname(args.json_path)
    title = args.title or os.path.basename(base)

    d, grid, colors, rows, cols = load(args.json_path)
    s1 = render_pattern(grid, colors, rows, cols,
                        os.path.join(out_dir, base + '_pattern.png'), title)
    s2 = render_pattern_code(grid, colors, rows, cols,
                             os.path.join(out_dir, base + '_pattern_code.png'), title)
    s3 = render_preview(grid, colors, rows, cols,
                        os.path.join(out_dir, base + '_preview.png'), title)
    s4 = render_legend(colors, os.path.join(out_dir, base + '_legend.png'), title)
    print(f'{base}: pattern {s1} code {s2} preview {s3} legend {s4}')


if __name__ == '__main__':
    main()
