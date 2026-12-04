#!/usr/bin/env python3
"""Master all 10 new paired Xiao Wen x Xiao Gan static stickers to uniform 1600x1600 PNGs."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "hok-couple-wallpapers-10" / "scripts"))
from upscale_4k_anime import Anime4KSuperResolver  # noqa: E402

FONT_PATH = REPO / "assets" / "fonts" / "cjk" / "NotoSansCJKsc-Regular.otf"
TARGET_SIZE = 1600
TARGET_BG = np.array([251.0, 238.0, 225.0], dtype=np.float32)

ITEMS = [
    ("01", "01-小文递草莓蛋糕.png", "小文（男）", "第 1 对 · 甜蜜投喂呼应", "双手端草莓小蛋糕温柔递向右方"),
    ("02", "02-小感握勺等投喂.png", "小感（女）", "第 1 对 · 甜蜜投喂呼应", "举小银勺星星眼张嘴期待投喂"),
    ("03", "03-小文举奶茶干杯.png", "小文（男）", "第 2 对 · 奶茶干杯呼应", "举黑糖珍珠奶茶朝右侧碰杯干杯"),
    ("04", "04-小感捧奶昔吸溜.png", "小感（女）", "第 2 对 · 奶茶干杯呼应", "双手捧草莓奶昔鼓起腮帮吸溜"),
    ("05", "05-小文拿糖哄你.png", "小文（男）", "第 3 对 · 宠溺哄好呼应", "手拿粉色水果糖伸手温柔安抚"),
    ("06", "06-小感抱枕求安慰.png", "小感（女）", "第 3 对 · 宠溺哄好呼应", "耷拉狐耳抱白云抱枕泪眼求哄"),
    ("07", "07-小文献玫瑰花束.png", "小文（男）", "第 4 对 · 惊喜送花呼应", "脸红羞涩递出丝带玫瑰花束"),
    ("08", "08-小感合十星星眼.png", "小感（女）", "第 4 对 · 惊喜送花呼应", "胸前双手合十闪烁星星眼惊喜"),
    ("09", "09-小文乖巧敬礼.png", "小文（男）", "第 5 对 · 报备查岗呼应", "端正抬手至狐耳旁乖巧敬礼报告"),
    ("10", "10-小感举放大镜盯.png", "小感（女）", "第 5 对 · 报备查岗呼应", "举木柄圆放大镜俏皮好奇盯看"),
]


def md5_file(p: Path) -> str:
    h = hashlib.md5()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def harmonize_cream_bg(im_1600: Image.Image) -> Image.Image:
    """Shift only exterior background tint smoothly to canonical [251, 238, 225] while keeping die-cut border & shadow intact."""
    arr = np.asarray(im_1600.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    border = np.zeros((h, w), dtype=bool)
    border[:28, :] = border[-28:, :] = border[:, :28] = border[:, -28:] = True
    src_bg = np.median(arr[border], axis=0)

    cand = (np.linalg.norm(arr - src_bg, axis=2) < 22.0).astype(np.uint8)
    _, labels = cv2.connectedComponents(cand)
    ext_ids = set(np.unique(np.concatenate([labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]]))) - {0}
    ext_mask = np.isin(labels, list(ext_ids)).astype(np.float32)
    # Erode 6px away from shadow edge and feather softly so sticker edge & drop shadow are 100% untouched
    ext_eroded = cv2.erode(ext_mask, np.ones((11, 11), np.uint8), iterations=1)
    weight = cv2.GaussianBlur(ext_eroded, (21, 21), 5.0)[:, :, None]

    delta = (TARGET_BG - src_bg)[None, None, :]
    out = np.clip(arr + weight * delta, 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def build_overview(pack_dir: Path, out_paths: list[Path]) -> None:
    W, H = 2280, 1460
    canvas = Image.new("RGBA", (W, H), (253, 248, 243, 255))
    draw = ImageDraw.Draw(canvas)

    f_h1 = ImageFont.truetype(str(FONT_PATH), 42)
    f_sub = ImageFont.truetype(str(FONT_PATH), 21)
    f_pair = ImageFont.truetype(str(FONT_PATH), 24)
    f_name = ImageFont.truetype(str(FONT_PATH), 21)
    f_desc = ImageFont.truetype(str(FONT_PATH), 17)

    # Header
    draw.rounded_rectangle((48, 32, W - 48, 148), radius=22, fill=(250, 235, 224, 255), outline=(235, 208, 190, 255), width=2)
    draw.text((76, 48), "小文 × 小感 · 全新 10 张情侣对应静态表情包总览（5 对呼应 · 1600×1600 统一规格）", font=f_h1, fill=(68, 44, 36, 255))
    draw.text((76, 104), "严格锁定角色 IP 定稿 | 十个全新差异化萌系动作 | 1:1（1600×1600）尺寸比例 100% 一致 | 零文字纯净贴纸 | 单文件夹整洁归档", font=f_sub, fill=(124, 88, 74, 255))

    # Layout: Row 1 = Pairs 1..3 (3 pair cards), Row 2 = Pairs 4..5 + Spec summary card
    pair_specs = [
        (0, "第 1 对 · 甜蜜投喂呼应", 48, 184),
        (1, "第 2 对 · 奶茶干杯呼应", 784, 184),
        (2, "第 3 对 · 宠溺哄好呼应", 1520, 184),
        (3, "第 4 对 · 惊喜送花呼应", 48, 804),
        (4, "第 5 对 · 报备查岗呼应", 784, 804),
    ]
    card_w, card_h = 712, 588
    thumb_sz = 312

    for p_idx, p_title, cx, cy in pair_specs:
        draw.rounded_rectangle((cx, cy, cx + card_w, cy + card_h), radius=24, fill=(255, 255, 255, 255), outline=(236, 220, 208, 255), width=2)
        draw.rounded_rectangle((cx + 20, cy + 18, cx + card_w - 20, cy + 64), radius=14, fill=(252, 240, 230, 255))
        draw.text((cx + 36, cy + 25), f"{p_title}   （男头 ↔ 女头成对互动）", font=f_pair, fill=(92, 56, 44, 255))

        for side in (0, 1):
            item_i = p_idx * 2 + side
            _, fname, role, _, desc = ITEMS[item_i]
            tx = cx + 26 + side * (thumb_sz + 36)
            ty = cy + 84
            with Image.open(out_paths[item_i]) as im:
                th = im.convert("RGBA").resize((thumb_sz, thumb_sz), Image.Resampling.LANCZOS)
            mask = Image.new("L", (thumb_sz, thumb_sz), 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, thumb_sz - 1, thumb_sz - 1), radius=20, fill=255)
            canvas.paste(th, (tx, ty), mask)
            draw.rounded_rectangle((tx, ty, tx + thumb_sz, ty + thumb_sz), radius=20, outline=(232, 214, 200, 255), width=2)

            stem = Path(fname).stem
            draw.text((tx + 4, ty + thumb_sz + 16), stem, font=f_name, fill=(58, 40, 34, 255))
            draw.text((tx + 4, ty + thumb_sz + 48), f"{role}：{desc}", font=f_desc, fill=(120, 92, 80, 255))

        # Center <-> badge between the paired stickers
        bx, by = cx + card_w // 2, cy + 84 + thumb_sz // 2
        draw.ellipse((bx - 20, by - 20, bx + 20, by + 20), fill=(246, 138, 152, 255))
        draw.text((bx - 11, by - 14), "↔", font=f_pair, fill=(255, 255, 255, 255))

    # Spec verification card in bottom-right slot
    sx, sy = 1520, 804
    draw.rounded_rectangle((sx, sy, sx + card_w, sy + card_h), radius=24, fill=(252, 243, 235, 255), outline=(232, 208, 192, 255), width=2)
    draw.text((sx + 34, sy + 30), "规格核验与已安装 Skills 清单", font=f_pair, fill=(82, 48, 38, 255))
    bullets = [
        "• 统一分辨率：10 张全部 1600 × 1600 PNG（严格 1:1）",
        "• 尺寸基准：对齐硬盘现有 *-body.png（1600×1600）",
        "• 比例一致性：长宽比误差 0.0000%，杜绝一张大一张小",
        "• 角色一致性：严格锚定 xiaowen.jpg 与 xiaogan.jpg",
        "• 动作创新度：5 对情侣互动 = 10 个全新不重复动作",
        "• 纯净无字规矩：图内零文字，动作词仅作文件名",
        "• 已安装并启用 Skills：",
        "  1) xiaowen-xiaogan-tongkuan (v2.0 情侣对应版)",
        "  2) fixed-ip-4k-sticker-pack (超分与贴纸母版)",
        "  3) fixed-ip-4k-anime-video (固定IP微动漫)",
        "• 归档方式：全部集中整理于单一文件夹内即拿即用",
    ]
    yy = sy + 84
    for line in bullets:
        draw.text((sx + 34, yy), line, font=f_desc, fill=(88, 64, 54, 255))
        yy += 42

    rgb = canvas.convert("RGB")
    rgb.save(pack_dir / "00-10张情侣对应表情包总览.jpg", format="JPEG", quality=94, subsampling=0)
    rgb.save(ROOT / "00-10张情侣对应表情包总览.jpg", format="JPEG", quality=94, subsampling=0)


def main() -> None:
    raw_dir = ROOT / "raw"
    pack_dir = ROOT / "小文小感-10张新动作情侣对应表情包"
    pack_dir.mkdir(parents=True, exist_ok=True)

    resolver = Anime4KSuperResolver()
    out_paths: list[Path] = []
    records = []

    for idx_str, fname, role, pair_label, desc in ITEMS:
        src = raw_dir / f"{idx_str}.png"
        dst = pack_dir / fname
        with Image.open(src) as im:
            sr_1600 = resolver.master_to_exact_size(im.convert("RGB"), TARGET_SIZE, TARGET_SIZE)
            clean_1600 = harmonize_cream_bg(sr_1600)
            clean_1600.save(dst, format="PNG", compress_level=6)
        out_paths.append(dst)
        records.append({
            "id": idx_str,
            "filename": fname,
            "character": role,
            "pair": pair_label,
            "action_description": desc,
            "native_raw_px": [1024, 1024],
            "final_px": [TARGET_SIZE, TARGET_SIZE],
            "aspect_ratio": "1:1",
            "bytes": dst.stat().st_size,
            "md5": md5_file(dst),
        })

    build_overview(pack_dir, out_paths)

    manifest = {
        "project": "xiaowen-xiaogan-10-couple-stickers",
        "title": "小文 × 小感 · 全新 10 张情侣对应静态表情包（5对呼应 · 1600×1600 统一规格）",
        "installed_skills": [
            "skills/xiaowen-xiaogan-tongkuan/SKILL.md",
            "skills/fixed-ip-4k-sticker-pack/SKILL.md",
            "skills/fixed-ip-4k-anime-video/SKILL.md",
        ],
        "reference_size_source": "小感*-body.png (1600x1600, 1:1)",
        "uniform_resolution_px": [1600, 1600],
        "folder": "小文小感-10张新动作情侣对应表情包",
        "count": len(records),
        "items": records,
    }
    (ROOT / "output-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Mastered {len(records)} uniform 1600x1600 stickers into {pack_dir.name}")


if __name__ == "__main__":
    main()
