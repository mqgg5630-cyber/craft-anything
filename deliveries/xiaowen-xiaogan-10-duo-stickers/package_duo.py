#!/usr/bin/env python3
"""Master 10 duo couple stickers (Xiao Wen x Xiao Gan together) to uniform 1600x1600 PNGs.

Pipeline (PIL + numpy only, no cv2/onnx needed):
  1) Lanczos upscale 1024 -> 1600 + mild unsharp (keeps watercolor softness, no over-sharpen).
  2) Harmonize exterior background to canonical #FBEEE1 via border-connected flood mask
     (die-cut white border & soft shadow untouched).
  3) Save uniform PNGs + 2x5 labeled overview + output-manifest.json.
"""
from __future__ import annotations

import hashlib
import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
FONT_PATH = REPO / "assets" / "fonts" / "cjk" / "NotoSansCJKsc-Regular.otf"
TARGET = 1600
TARGET_BG = np.array([251.0, 238.0, 225.0], dtype=np.float32)

ITEMS = [
    ("01", "01-亲亲贴贴冒爱心.png", "双人合体 · 亲亲贴贴", "脸贴脸闭眼微笑，中间飘粉色小爱心"),
    ("02", "02-紧紧抱抱.png", "双人合体 · 紧紧抱抱", "双臂环抱紧紧相拥，闭眼满足微笑"),
    ("03", "03-脸颊贴贴蹭.png", "双人合体 · 脸颊贴贴蹭", "脸颊贴脸蹭蹭，狐耳相触眯眼欢笑"),
    ("04", "04-击掌欢呼.png", "双人合体 · 击掌欢呼", "双手击掌碰中间，星星迸溅张嘴欢呼"),
    ("05", "05-十指相扣牵手.png", "双人合体 · 十指相扣牵手", "十指相扣牵手并肩，温柔对视微笑"),
    ("06", "06-合体比心.png", "双人合体 · 合体比心", "各出一只手在中间合成一颗大爱心"),
    ("07", "07-摸头杀.png", "双人合体 · 摸头杀", "男生轻摸女生头顶，女生闭眼脸红享受"),
    ("08", "08-背背抱抱.png", "双人合体 · 背背抱抱", "女生从背后抱住男生，回头对视微笑"),
    ("09", "09-耳贴耳悄悄话.png", "双人合体 · 耳贴耳悄悄话", "女生凑耳边说悄悄话，男生惊喜微笑"),
    ("10", "10-一起跳跃.png", "双人合体 · 一起跳跃", "双人腾空跳跃欢呼，星星与动态线环绕"),
]


def md5_file(p: Path) -> str:
    h = hashlib.md5()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def border_bg_mask(arr: np.ndarray, thresh: float = 20.0) -> np.ndarray:
    """Boolean mask of exterior background: pixels near border-median color, connected to border."""
    h, w, _ = arr.shape
    border = np.zeros((h, w), dtype=bool)
    border[:24, :] = border[-24:, :] = border[:, :24] = border[:, -24:] = True
    src_bg = np.median(arr[border], axis=0)
    cand = np.linalg.norm(arr - src_bg, axis=2) < thresh
    # BFS from border seeds through candidate pixels (downscale for speed, then upsample)
    small = cand[::4, ::4]
    sh, sw = small.shape
    seen = np.zeros((sh, sw), dtype=bool)
    dq: deque[tuple[int, int]] = deque()
    for x in range(sw):
        for y in (0, sh - 1):
            if small[y, x] and not seen[y, x]:
                seen[y, x] = True
                dq.append((y, x))
    for y in range(sh):
        for x in (0, sw - 1):
            if small[y, x] and not seen[y, x]:
                seen[y, x] = True
                dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                dq.append((ny, nx))
    mask_small = Image.fromarray((seen * 255).astype(np.uint8)).resize((w, h), Image.Resampling.BILINEAR)
    return np.asarray(mask_small, dtype=np.float32) / 255.0


def harmonize(im: Image.Image) -> Image.Image:
    arr = np.asarray(im.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    border = np.zeros((h, w), dtype=bool)
    border[:24, :] = border[-24:, :] = border[:, :24] = border[:, -24:] = True
    src_bg = np.median(arr[border], axis=0)
    mask = border_bg_mask(arr)
    # Erode mask away from sticker edge: blur heavily so only far background shifts fully
    mask_img = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
    weight = (np.asarray(mask_img, dtype=np.float32) / 255.0)[:, :, None]
    delta = (TARGET_BG - src_bg)[None, None, :]
    out = np.clip(arr + weight * delta, 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def build_overview(pack_dir: Path, out_paths: list[Path]) -> None:
    W, H = 2280, 1520
    canvas = Image.new("RGBA", (W, H), (253, 248, 243, 255))
    draw = ImageDraw.Draw(canvas)
    f_h1 = ImageFont.truetype(str(FONT_PATH), 40)
    f_sub = ImageFont.truetype(str(FONT_PATH), 21)
    f_name = ImageFont.truetype(str(FONT_PATH), 22)
    f_desc = ImageFont.truetype(str(FONT_PATH), 18)

    draw.rounded_rectangle((48, 32, W - 48, 148), radius=22, fill=(250, 235, 224, 255), outline=(235, 208, 190, 255), width=2)
    draw.text((76, 48), "小文 × 小感 · 10 张双人合体情侣表情包总览（亲亲抱抱贴贴击掌 · 1600×1600 统一规格）", font=f_h1, fill=(68, 44, 36, 255))
    draw.text((76, 104), "两人同框合体互动 | 十个全新差异化动作（避开原 13 动作与上一轮 10 动作） | 1:1（1600×1600）| 图内零文字", font=f_sub, fill=(124, 88, 74, 255))

    card_w, card_h = 712, 620
    thumb = 330
    positions = [(48, 184), (784, 184), (1520, 184), (48, 840), (784, 840)]
    # Row1: 01-03, Row2: 04-05 + spec card; remaining 06-10 in row3? -> use 2 rows of 5 thumbs instead
    # Simpler: 2 rows x 5 columns of square thumbs with labels
    canvas2 = Image.new("RGBA", (W, H), (253, 248, 243, 255))
    d2 = ImageDraw.Draw(canvas2)
    d2.rounded_rectangle((48, 32, W - 48, 148), radius=22, fill=(250, 235, 224, 255), outline=(235, 208, 190, 255), width=2)
    d2.text((76, 48), "小文 × 小感 · 10 张双人合体情侣表情包总览（亲亲抱抱贴贴击掌 · 1600×1600 统一规格）", font=f_h1, fill=(68, 44, 36, 255))
    d2.text((76, 104), "两人同框合体互动 | 十个全新差异化动作（避开原 13 动作与上一轮 10 动作） | 1:1（1600×1600）| 图内零文字", font=f_sub, fill=(124, 88, 74, 255))
    cols, rows = 5, 2
    gx, gy = 48, 184
    cw = (W - 96 - (cols - 1) * 20) // cols
    ch = (H - gy - 48 - (rows - 1) * 20) // rows
    for i, p in enumerate(out_paths):
        c, r = i % cols, i // cols
        x = gx + c * (cw + 20)
        y = gy + r * (ch + 20)
        d2.rounded_rectangle((x, y, x + cw, y + ch), radius=20, fill=(255, 255, 255, 255), outline=(236, 220, 208, 255), width=2)
        with Image.open(p) as im:
            th = im.convert("RGBA").resize((cw - 24, cw - 24), Image.Resampling.LANCZOS)
        mask = Image.new("L", (cw - 24, cw - 24), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 25, cw - 25), radius=16, fill=255)
        canvas2.paste(th, (x + 12, y + 12), mask)
        d2.rounded_rectangle((x + 12, y + 12, x + cw - 12, y + cw - 12), radius=16, outline=(232, 214, 200, 255), width=2)
        stem = Path(ITEMS[i][1]).stem
        d2.text((x + 16, y + cw + 2), stem, font=f_name, fill=(58, 40, 34, 255))
        d2.text((x + 16, y + cw + 34), ITEMS[i][3], font=f_desc, fill=(120, 92, 80, 255))
    rgb = canvas2.convert("RGB")
    rgb.save(pack_dir / "00-10张双人合体表情包总览.jpg", format="JPEG", quality=94, subsampling=0)
    rgb.save(ROOT / "00-10张双人合体表情包总览.jpg", format="JPEG", quality=94, subsampling=0)


def main() -> None:
    raw_dir = ROOT / "raw"
    pack_dir = ROOT / "小文小感-10张双人合体表情包"
    pack_dir.mkdir(parents=True, exist_ok=True)
    out_paths: list[Path] = []
    records = []
    for idx, fname, label, desc in ITEMS:
        src = raw_dir / f"{idx}-{fname[3:-4]}.jpg"
        # raw names: 01-亲亲贴贴冒爱心.jpg etc.
        src = raw_dir / f"{idx}-{fname.split('-', 1)[1][:-4]}.jpg"
        dst = pack_dir / fname
        with Image.open(src) as im:
            up = im.convert("RGB").resize((TARGET, TARGET), Image.Resampling.LANCZOS)
            up = up.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))
            clean = harmonize(up)
            clean.save(dst, format="PNG", compress_level=6)
        out_paths.append(dst)
        records.append({
            "id": idx,
            "filename": fname,
            "label": label,
            "action_description": desc,
            "native_raw_px": [1024, 1024],
            "final_px": [TARGET, TARGET],
            "aspect_ratio": "1:1",
            "bytes": dst.stat().st_size,
            "md5": md5_file(dst),
        })
        print(f"mastered {fname} {dst.stat().st_size} bytes")
    build_overview(pack_dir, out_paths)
    manifest = {
        "project": "xiaowen-xiaogan-10-duo-stickers",
        "title": "小文 × 小感 · 10 张双人合体情侣表情包（1600×1600 统一规格）",
        "installed_skills": [
            "skills/xiaowen-xiaogan-tongkuan/SKILL.md",
            "skills/fixed-ip-4k-sticker-pack/SKILL.md",
            "skills/fixed-ip-4k-anime-video/SKILL.md",
        ],
        "uniform_resolution_px": [TARGET, TARGET],
        "folder": "小文小感-10张双人合体表情包",
        "count": len(records),
        "items": records,
    }
    (ROOT / "output-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Mastered {len(records)} uniform 1600x1600 duo stickers into {pack_dir.name}")


if __name__ == "__main__":
    main()
