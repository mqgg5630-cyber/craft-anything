#!/usr/bin/env python3
"""Build Part 2 (`xiaowen-xiaogan-ip-4k-skills-and-assets`) delivery without using generate_image quota."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[2]
PART2_DIR = Path(__file__).resolve().parent
GD_STAGE = REPO_ROOT / "google_drive"
FONT_PATH = REPO_ROOT / "assets" / "fonts" / "cjk" / "NotoSansCJKsc-Regular.otf"

sys.path.insert(0, str(REPO_ROOT / "skills" / "hok-couple-wallpapers-10" / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "skills" / "fixed-ip-4k-sticker-pack" / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "skills" / "fixed-ip-4k-anime-video" / "scripts"))

from upscale_4k_anime import Anime4KSuperResolver, md5_file  # noqa: E402
from remaster_4k_stickers import export_wechat_dynamic_gif, remaster_sticker_to_4k_rgba  # noqa: E402
from synthesize_4k_ip_anime import render_episode  # noqa: E402

DRIVE_28_FILES = [
    ("couple-wallpaper.jpg", "1Ug7ktYB0W12FLzYvAipBYfU0AZAsW81M"),
    ("xiaogan.jpg", "13hRSzBEPBQwy3_OpVNYjAWrDUrHKVz0V"),
    ("xiaowen.jpg", "1g-Zs7EYLPylGYpWErHLsNr6tZ2bYzkdd"),
    ("xiaowen-xiaogan-dongtai-01.mp4", "1ZJ-Fc7rMXawAEc24uanCgdMmiPtZnEqE"),
    ("双人一起探头.png", "1iXaSryPySsAy-8zqKB7kUNNf7p2S0k7-"),
    ("双人碰头.png", "1tLa1IIABgqT1D802LhTUYAeHSIMv-FEd"),
    ("双人贴贴微笑.png", "1FImxK6eYRcFe6LJYbFwgPUMLANvl4BwX"),
    ("小感开心大笑-body.png", "1b_2N5Hdar7e3sB2qnV62ShJz7TG5zDJb"),
    ("小感挥手打招呼-body.png", "1ijRnbIwyoGw0M7C--QYHhUuIacH6PRuF"),
    ("小感比心-body.png", "1NdeEFe6Hp3Uf2CRrOZX4P3bwVMjMPw56"),
    ("小感点头赞同-body.png", "1SY1uoj48CztGF2o3_lDs7v2u9JLGzn5l"),
    ("小感飞吻-body.png", "1-tpkUHYIu8oxjDUVqoLvL5nsRrKPg9wo"),
    ("小感害羞捂脸.png", "16prIBwBd0qSrkbpeX30-8zTn1dkGjV1_"),
    ("小感开心大笑.png", "1Lq2EtmFoO8Tcl4CaIgJ02wvgKf3I4o4O"),
    ("小感挥手打招呼.png", "1MaDcbGotNxBR_r2UyWj0tLN4x8AxuyLD"),
    ("小感撒娇.png", "19_wILfd_GZzcQJTQkCNowfllAx9v7PyT"),
    ("小感比心.png", "1J7_NKf7QQ_rPt4wGc-vf7n3H0dZio4Xj"),
    ("小感眨眼.png", "1etZ3sUhpeVOUILeci1ZkiT4UxwwkminO"),
    ("小感脸红.png", "1T_akXLdxWiV3K9NgN0zNI7d3ctKx1yI6"),
    ("小感飞吻.png", "1kyJdM2yZ2uBeO4R6yUq000kYjHZsiCRl"),
    ("小文困困揉眼.png", "1_tRrm_ZS5070FlOCDAVKDyoC2U9soWYU"),
    ("小文开心大笑.png", "1x-DdvLTxiPbKkPvfIMl5vMdt7h6SbH31"),
    ("小文挥手打招呼.png", "1eaPHamouALn3OMQbfDqy-usHE4Hc5rJt"),
    ("小文比心.png", "1NT5v6WbjOyh7Jm96XgySVcUL8J_bWN_b"),
    ("小文点头赞同.png", "1Ut0m-dwzUgBWOboS2FMZmy_tqLNX4hni"),
    ("小文眨眼.png", "1YNf0uctDQ5CWkJJZJacrHsGNkgYnzD7y"),
    ("小文脸红.png", "1_uFo--HfXzUhxhVBagX9of9jbahgBTiS"),
    ("小文飞吻.png", "1rpSSL5DcDkxgiX3mDPtvKuyHTYHiA3Rk"),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_PATH), size)


def checkerboard(w: int, h: int, cell: int = 20) -> Image.Image:
    yy, xx = np.indices((h, w))
    grid = ((xx // cell) + (yy // cell)) % 2
    arr = np.where(grid[:, :, None] == 0, 244, 224).astype(np.uint8)
    arr = np.repeat(arr, 3, axis=2)
    return Image.fromarray(arr, mode="RGB")


def build_overview_board(
    out_jpg: Path,
    couple_4k: Path,
    xw_4k: Path,
    xg_4k: Path,
    rgba_stickers: list[Path],
    ep_mp4: Path,
) -> None:
    import imageio_ffmpeg

    W, H = 2160, 1980
    canvas = Image.new("RGBA", (W, H), (253, 249, 246, 255))
    draw = ImageDraw.Draw(canvas)

    f_h1 = load_font(40)
    f_sub = load_font(21)
    f_sec = load_font(27)
    f_lbl = load_font(18)
    f_small = load_font(16)

    draw.rounded_rectangle((40, 26, W - 40, 166), radius=24, fill=(255, 238, 228, 255), outline=(240, 208, 190, 255), width=2)
    draw.text((70, 44), "小文 × 小感 · 固定 IP 表情包与动漫视频 GitHub 技能包 + 真 4K 重制礼盒总览", font=f_h1, fill=(68, 44, 36, 255))
    draw.text(
        (70, 104),
        "28 份原片独立核验归档 | 新增 2 套专属 4K Skills | 8 张 2048×2048 透明底模切贴纸 + 6 款微信动态 GIF + 4 幕竖屏微动漫样片",
        font=f_sub,
        fill=(128, 88, 72, 255),
    )

    # Section A: 4K Remastered Core IP Assets
    draw.rounded_rectangle((40, 192, 760, 980), radius=22, fill=(255, 255, 255, 255), outline=(234, 218, 206, 255), width=2)
    draw.text((66, 214), "一、核心定稿资产真 4K 神经超分母版", font=f_sec, fill=(68, 44, 36, 255))
    with Image.open(couple_4k) as cim:
        cc = ImageOps.fit(cim.convert("RGB"), (286, 646), method=Image.Resampling.LANCZOS)
    canvas.paste(cc, (68, 268))
    draw.rectangle((68, 268, 68 + 286, 268 + 646), outline=(224, 204, 192, 255), width=2)
    draw.text((68, 926), "couple-wallpaper 4K (1810×4096)", font=f_small, fill=(104, 76, 64, 255))

    for idx, (ap, lbl) in enumerate(((xw_4k, "小文 4K 情头 (2048×2048)"), (xg_4k, "小感 4K 情头 (2048×2048)"))):
        ay = 268 + idx * 342
        with Image.open(ap) as aim:
            ac = ImageOps.fit(aim.convert("RGB"), (280, 280), method=Image.Resampling.LANCZOS)
        canvas.paste(ac, (414, ay))
        draw.rectangle((414, ay, 414 + 280, ay + 280), outline=(224, 204, 192, 255), width=2)
        draw.text((414, ay + 288), lbl, font=f_small, fill=(104, 76, 64, 255))

    # Section B: 8x 2048x2048 RGBA Transparent Die-Cut Stickers on Checkerboard Proof
    draw.rounded_rectangle((790, 192, W - 40, 980), radius=22, fill=(255, 255, 255, 255), outline=(234, 218, 206, 255), width=2)
    draw.text((818, 214), "二、2048×2048 真 4K 全透明底（RGBA）白边模切贴纸重制（棋盘格证真透明）", font=f_sec, fill=(68, 44, 36, 255))

    sw, sh = 290, 290
    for i, sp_path in enumerate(rgba_stickers[:8]):
        r, c = divmod(i, 4)
        sx = 822 + c * (sw + 28)
        sy = 274 + r * (sh + 64)
        cb = checkerboard(sw, sh, cell=18).convert("RGBA")
        with Image.open(sp_path) as sim:
            st = sim.convert("RGBA").resize((sw - 16, sh - 16), Image.Resampling.LANCZOS)
        cb.alpha_composite(st, (8, 8))
        canvas.alpha_composite(cb, (sx, sy))
        draw.rectangle((sx, sy, sx + sw - 1, sy + sh - 1), outline=(216, 206, 200, 255), width=2)
        draw.text((sx + 4, sy + sh + 8), sp_path.stem.replace("_4K透明底", ""), font=f_small, fill=(88, 64, 54, 255))

    # Section C: 4-Act Mini-Anime Video Frames + Next-Turn 10x4K Plan Summary
    draw.rounded_rectangle((40, 1012, W - 40, H - 36), radius=22, fill=(255, 255, 255, 255), outline=(234, 218, 206, 255), width=2)
    draw.text((68, 1036), "三、4 幕竖屏微动漫样片《晨光被窝与心动日常》抽帧核验（905:2048 同比例 1080×2444）与下轮 10×4K 蓝图", font=f_sec, fill=(68, 44, 36, 255))

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    act_times = [("第一幕 · 晨光被窝探头", "00:00:02.0"), ("第二幕 · 左右入场比心", "00:00:06.0"), ("第三幕 · 探头碰头贴贴", "00:00:10.5"), ("第四幕 · 双人情头终章", "00:00:14.2")]
    for idx, (albl, ts) in enumerate(act_times):
        tmp_png = PART2_DIR / f".tmp_frame_{idx}.png"
        subprocess.run([ff, "-y", "-ss", ts, "-i", str(ep_mp4), "-frames:v", "1", str(tmp_png)], check=True, capture_output=True)
        with Image.open(tmp_png) as fim:
            fc = ImageOps.fit(fim.convert("RGB"), (292, 660), method=Image.Resampling.LANCZOS)
        tmp_png.unlink(missing_ok=True)
        fx = 68 + idx * 318
        fy = 1100
        canvas.paste(fc, (fx, fy))
        draw.rectangle((fx, fy, fx + 292, fy + 660), outline=(228, 204, 192, 255), width=2)
        draw.text((fx + 4, fy + 672), albl, font=f_lbl, fill=(84, 58, 48, 255))

    plan_box_x = 1358
    draw.rounded_rectangle((plan_box_x, 1100, W - 72, 1898), radius=18, fill=(254, 246, 240, 255), outline=(240, 214, 198, 255), width=2)
    draw.text((plan_box_x + 24, 1122), "下一轮 10 张真 4K 生图计划（已就绪）", font=f_sec, fill=(156, 66, 48, 255))
    plan_lines = [
        "已写入 next-turn-10-4k-plan.json，下轮发话即刻生成：",
        "01. 双人共享草莓奶茶贴贴（2048×2048 RGBA）",
        "02. 双人背后熊抱举高高（2048×2048 RGBA）",
        "03. 双人同围红围巾捧热可可（2048×2048 RGBA）",
        "04. 双人委屈扑怀摸头哄好（2048×2048 RGBA）",
        "05. 双人联机打游戏赢啦击掌（2048×2048 RGBA）",
        "06. 小文比心-body（补齐小文半身套系 4K）",
        "07. 小文宠溺挥手打招呼-body（2048×2048 RGBA）",
        "08. 小文端草莓蛋糕投喂-body（2048×2048 RGBA）",
        "09. 漫剧分镜01 · 樱花飘窗晨光吻额头（1810×4096）",
        "10. 漫剧分镜02 · 星空露台烟花十指紧扣（1810×4096）",
        "",
        "GitHub 核心推荐仓库（详见报告）：",
        "• 漫剧平台/Skills：Toonflow-app (23.6k★) / drama-skills",
        "• 二次元视频补间：ToonCrafter (6.0k★) / Index-anisora",
        "• 单图立绘动捕：LivePortrait (19.6k★) / THA3 / FramePack",
        "• 双角色贴纸一致：bytedance/UNO / OmniGen / rembg",
    ]
    py = 1172
    for line in plan_lines:
        draw.text((plan_box_x + 24, py), line, font=f_small, fill=(76, 52, 44, 255))
        py += 40

    canvas.convert("RGB").save(out_jpg, format="JPEG", quality=93, optimize=True)


def main() -> None:
    src_dir = PART2_DIR / "source"
    remaster_dir = PART2_DIR / "01-4K超分重制母版"
    rgba_dir = remaster_dir / "stickers-4k-rgba"
    gif_dir = PART2_DIR / "02-微信动态表情包GIF-240x240"
    video_dir = PART2_DIR / "03-小文小感多幕微动漫短片"
    skills_copy_dir = PART2_DIR / "04-Skills与下轮10张4K规划"

    for d in (src_dir, remaster_dir, rgba_dir, gif_dir, video_dir, skills_copy_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Copy 28 untouched source files and build source-28-manifest.json
    src_records = []
    for fname, fid in DRIVE_28_FILES:
        s_in = GD_STAGE / fname
        s_out = src_dir / fname
        if not s_out.exists() or s_out.stat().st_size != s_in.stat().st_size:
            shutil.copy2(s_in, s_out)
        rec = {
            "name": fname,
            "drive_file_id": fid,
            "bytes": s_out.stat().st_size,
            "md5": md5_file(s_out),
            "sha256": sha256_file(s_out),
        }
        if not fname.endswith(".mp4"):
            with Image.open(s_out) as im:
                rec["width"], rec["height"] = im.size
                rec["mode"] = im.mode
        src_records.append(rec)

    (PART2_DIR / "source-28-manifest.json").write_text(
        json.dumps({"total_count": len(src_records), "files": src_records}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # 2. Copy Skills + Next-Turn 10x4K Plan into 04-Skills与下轮10张4K规划/
    shutil.copy2(REPO_ROOT / "skills" / "fixed-ip-4k-sticker-pack" / "SKILL.md", skills_copy_dir / "fixed-ip-4k-sticker-pack-SKILL.md")
    shutil.copy2(REPO_ROOT / "skills" / "fixed-ip-4k-anime-video" / "SKILL.md", skills_copy_dir / "fixed-ip-4k-anime-video-SKILL.md")
    shutil.copy2(
        REPO_ROOT / "skills" / "fixed-ip-4k-sticker-pack" / "references" / "next-turn-10-4k-plan.json",
        skills_copy_dir / "next-turn-10-4k-plan.json",
    )

    # 3. Neural 4K Super-Resolution of couple-wallpaper.jpg, xiaowen.jpg, xiaogan.jpg
    resolver = Anime4KSuperResolver()
    couple_4k = remaster_dir / "couple-wallpaper-4K-1810x4096.png"
    xw_4k = remaster_dir / "xiaowen-4K-2048x2048.png"
    xg_4k = remaster_dir / "xiaogan-4K-2048x2048.png"

    if not couple_4k.exists():
        with Image.open(src_dir / "couple-wallpaper.jpg") as im:
            resolver.master_to_exact_size(im, 1810, 4096).save(couple_4k, format="PNG", compress_level=6)
    if not xw_4k.exists():
        with Image.open(src_dir / "xiaowen.jpg") as im:
            mid_w = ImageOps.pad(im.convert("RGB"), (max(im.size), max(im.size)), color=(251, 251, 251)).resize((768, 768), Image.Resampling.LANCZOS)
            resolver.master_to_exact_size(mid_w, 2048, 2048).save(xw_4k, format="PNG", compress_level=6)
    if not xg_4k.exists():
        with Image.open(src_dir / "xiaogan.jpg") as im:
            mid_g = im.convert("RGB").resize((768, 768), Image.Resampling.LANCZOS)
            resolver.master_to_exact_size(mid_g, 2048, 2048).save(xg_4k, format="PNG", compress_level=6)

    # 4. Remaster 8 key stickers to 2048x2048 4K RGBA PNG + 6 WeChat 240x240 dynamic GIFs
    selected_stickers = [
        ("双人一起探头.png", True),
        ("双人碰头.png", True),
        ("双人贴贴微笑.png", True),
        ("小文比心.png", True),
        ("小感比心-body.png", True),
        ("小文飞吻.png", True),
        ("小感飞吻-body.png", False),
        ("小文困困揉眼.png", False),
    ]
    rgba_paths: list[Path] = []
    gif_paths: list[Path] = []
    for sname, make_gif in selected_stickers:
        out_p = rgba_dir / f"{Path(sname).stem}_4K透明底.png"
        if not out_p.exists():
            rgba_im = remaster_sticker_to_4k_rgba(src_dir / sname, resolver, canvas_size=2048)
            rgba_im.save(out_p, format="PNG", compress_level=6)
        else:
            rgba_im = Image.open(out_p).convert("RGBA")
        rgba_paths.append(out_p)
        if make_gif:
            out_g = gif_dir / f"{Path(sname).stem}_微信动态.gif"
            if not out_g.exists():
                export_wechat_dynamic_gif(rgba_im, out_g, size=240)
            gif_paths.append(out_g)

    # 5. Synthesize 4-Act Vertical Mini-Anime Episode MP4 (1080x2444, exact 905:2048 ratio, synced BGM)
    ep_mp4 = video_dir / "xiaowen-xiaogan-ep01-晨光被窝与心动日常.mp4"
    sprite_map = {
        "couple_peek": rgba_dir / "双人一起探头_4K透明底.png",
        "couple_bump": rgba_dir / "双人碰头_4K透明底.png",
        "couple_cuddle": rgba_dir / "双人贴贴微笑_4K透明底.png",
        "xw_heart": rgba_dir / "小文比心_4K透明底.png",
        "xg_heart": rgba_dir / "小感比心-body_4K透明底.png",
        "xw_kiss": rgba_dir / "小文飞吻_4K透明底.png",
        "xg_kiss": rgba_dir / "小感飞吻-body_4K透明底.png",
    }
    if not ep_mp4.exists():
        render_episode(
            couple_4k,
            xw_4k,
            xg_4k,
            sprite_map,
            src_dir / "xiaowen-xiaogan-dongtai-01.mp4",
            ep_mp4,
            duration_sec=16.4,
        )

    # 6. Build visual overview board + output-manifest.json
    overview_jpg = PART2_DIR / "00-小文小感4K技能与成果总预览.jpg"
    build_overview_board(overview_jpg, couple_4k, xw_4k, xg_4k, rgba_paths, ep_mp4)

    out_items = []
    for p in [couple_4k, xw_4k, xg_4k] + rgba_paths + gif_paths + [ep_mp4, overview_jpg]:
        rel = str(p.relative_to(PART2_DIR))
        entry = {"path": rel, "bytes": p.stat().st_size, "md5": md5_file(p), "sha256": sha256_file(p)}
        if p.suffix.lower() in (".png", ".jpg", ".gif"):
            with Image.open(p) as im:
                entry["width"], entry["height"] = im.size
                entry["mode"] = im.mode
        out_items.append(entry)

    (PART2_DIR / "output-manifest.json").write_text(
        json.dumps(
            {
                "project": "xiaowen-xiaogan-ip-4k-skills-and-assets",
                "generate_image_calls_used": 0,
                "next_turn_10_4k_plan": "04-Skills与下轮10张4K规划/next-turn-10-4k-plan.json",
                "super_resolution_engine": resolver.backend_name,
                "outputs": out_items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Built Part 2 successfully: {len(out_items)} outputs, MP4={ep_mp4.stat().st_size} bytes")


if __name__ == "__main__":
    main()
