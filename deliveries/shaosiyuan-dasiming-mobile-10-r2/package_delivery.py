#!/usr/bin/env python3
"""Package Round 2 Shaosiyuan x Dasiming 10-wallpaper 2D anime/manhwa delivery."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[2]
R1_DIR = REPO_ROOT / "deliveries" / "shaosiyuan-dasiming-mobile-10"
R2_DIR = Path(__file__).resolve().parent
FONT_PATH = REPO_ROOT / "assets" / "fonts" / "cjk" / "NotoSansCJKsc-Regular.otf"

CARDS = [
    {
        "id": "01",
        "skins": "涂山红红 × 东方月初",
        "category": "七夕限定情侣皮",
        "scene": "春樱花雾 · 背后环颈戳脸",
        "style": "清透韩漫细线水彩半身特写",
        "pvp_refs": ["../shaosiyuan-dasiming-mobile-10/source/pvp/shaosiyuan_02.jpg"],
        "inspired_xhs": ["n6_01", "n9_02"],
        "caption": "妖仙姐姐从身后轻轻一戳，拿糖葫芦的道士连嘴角都藏不住笑意。",
    },
    {
        "id": "02",
        "skins": "涂山红红 × 东方月初",
        "category": "七夕限定情侣皮",
        "scene": "晴窗凭栏 · 双手托腮撩发",
        "style": "空气感清透水彩近景插画",
        "pvp_refs": ["../shaosiyuan-dasiming-mobile-10/source/pvp/shaosiyuan_02.jpg"],
        "inspired_xhs": ["n8_01", "n8_02"],
        "caption": "春光洒满木栏，她托腮看他入迷，他抬手替她拢起耳畔微乱的金发。",
    },
    {
        "id": "03",
        "skins": "涂山红红 × 东方月初",
        "category": "七夕限定情侣皮",
        "scene": "夏夜游园 · 团扇半遮欲吻",
        "style": "暖金花灯逆光二次元近景",
        "pvp_refs": ["../shaosiyuan-dasiming-mobile-10/source/pvp/shaosiyuan_02.jpg"],
        "inspired_xhs": ["n9_08", "n9_12"],
        "caption": "七夕灯火透过绘花团扇映红耳尖，扇面之后，是只差一寸的心跳。",
    },
    {
        "id": "04",
        "skins": "聆愿之祝 × 肃归之戈",
        "category": "原皮宿命青梅款（全露脸神颜）",
        "scene": "云梦春风 · 宠溺摸头杀",
        "style": "清透国漫水彩半身特写",
        "pvp_refs": [
            "../shaosiyuan-dasiming-mobile-10/source/pvp/shaosiyuan_01.jpg",
            "../shaosiyuan-dasiming-mobile-10/source/pvp/dasiming_01.jpg",
        ],
        "inspired_xhs": ["n9_03", "n10_03"],
        "caption": "执掌生死的清冷司命卸下覆面，低眉浅笑，把全部温柔落在她发顶。",
    },
    {
        "id": "05",
        "skins": "聆愿之祝 × 肃归之戈",
        "category": "原皮宿命青梅款（全露脸神颜）",
        "scene": "樱廊烹茶 · 指尖拂瓣含笑",
        "style": "唯美新国风清透插画近景",
        "pvp_refs": [
            "../shaosiyuan-dasiming-mobile-10/source/pvp/shaosiyuan_01.jpg",
            "../shaosiyuan-dasiming-mobile-10/source/pvp/dasiming_01.jpg",
        ],
        "inspired_xhs": ["n10_01", "n8_03"],
        "caption": "晴昼樱廊茶烟袅袅，他倾身拂去她唇角沾落的花瓣，春风也跟着脸红。",
    },
    {
        "id": "06",
        "skins": "聆愿之祝 × 肃归之戈",
        "category": "原皮宿命青梅款（全露脸神颜）",
        "scene": "星云之巅 · 红线绕指比心",
        "style": "高饱和梦幻二次元半身特写",
        "pvp_refs": [
            "../shaosiyuan-dasiming-mobile-10/source/pvp/shaosiyuan_01.jpg",
            "../shaosiyuan-dasiming-mobile-10/source/pvp/dasiming_01.jpg",
        ],
        "inspired_xhs": ["n7_04", "n10_02"],
        "caption": "流星掠过糖果色云海，命运红线绕过十指，比出只属于祈缘的心动信号。",
    },
    {
        "id": "07",
        "skins": "灵卦秘语 × 暗都幽影",
        "category": "高颜值单人皮跨皮混搭",
        "scene": "紫夜秘语 · 指尖轻挑下巴",
        "style": "韩漫暗夜贵族暧昧张力特写",
        "pvp_refs": [
            "../shaosiyuan-dasiming-mobile-10/source/pvp/shaosiyuan_03.jpg",
            "../shaosiyuan-dasiming-mobile-10/source/pvp/dasiming_02.jpg",
        ],
        "inspired_xhs": ["n7_05", "n9_12"],
        "caption": "星象穹顶之下三张金牌全亮，暗夜贵族微挑她下颌：算出我为你而来了吗？",
    },
    {
        "id": "08",
        "skins": "巫礼祀神 × 意贯长戈",
        "category": "十周年限定 × FMVP传说",
        "scene": "金蝶破晓 · 额头相抵轻吻",
        "style": "唯美流光仙侠水彩近景特写",
        "pvp_refs": [
            "../shaosiyuan-dasiming-mobile-10/source/pvp/shaosiyuan_04.jpg",
            "../shaosiyuan-dasiming-mobile-10/source/pvp/wp_01.jpg",
        ],
        "inspired_xhs": ["n11_01", "n11_03"],
        "caption": "漫天流光金蝶绕肩飞舞，破晓神明闭目低头，吻在她眉心最虔诚的星辉上。",
    },
    {
        "id": "09",
        "skins": "巫礼祀神 × 死亡执政官",
        "category": "十周年限定 × 诡秘之主联动",
        "scene": "星辉花昼 · 耳畔低语撩发",
        "style": "清冷神明反差宠溺半身特写",
        "pvp_refs": [
            "../shaosiyuan-dasiming-mobile-10/source/pvp/shaosiyuan_04.jpg",
            "../shaosiyuan-dasiming-mobile-10/source/pvp/dasiming_04.jpg",
        ],
        "inspired_xhs": ["n6_03", "n11_05"],
        "caption": "不可直视的执政官偏偏俯在她耳畔低语，指尖缠绕银发，温柔得不像神明。",
    },
    {
        "id": "10",
        "skins": "聆愿之祝 × 意贯长戈",
        "category": "原皮巫祝 × FMVP金发神明",
        "scene": "落花晴昼 · 捧花相拥回眸",
        "style": "春日高甜清透漫感近景",
        "pvp_refs": [
            "../shaosiyuan-dasiming-mobile-10/source/pvp/shaosiyuan_01.jpg",
            "../shaosiyuan-dasiming-mobile-10/source/pvp/wp_01.jpg",
        ],
        "inspired_xhs": ["n6_05", "n9_06"],
        "caption": "缘崽藏进满怀繁花里偷笑，他在漫天春樱里从身后拥住整个春天。",
    },
]


def load_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_PATH), size)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def rounded_card(im: Image.Image, size: tuple[int, int], radius: int = 20) -> Image.Image:
    fitted = ImageOps.fit(im.convert("RGB"), size, method=Image.Resampling.LANCZOS)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.paste(fitted, (0, 0), mask)
    return out


def render_lockscreen_ui(src_png: Path, dst_png: Path, idx: int) -> None:
    with Image.open(src_png) as base_im:
        im = base_im.convert("RGBA")
    w, h = im.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Check top brightness to pick crisp white or deep plum clock text with subtle glow
    top_crop = im.convert("L").crop((0, 0, w, int(h * 0.22)))
    avg_luma = sum(top_crop.getdata()) / (top_crop.size[0] * top_crop.size[1])
    dark_text = avg_luma > 205

    fg = (52, 44, 66, 242) if dark_text else (255, 255, 255, 248)
    sub_fg = (88, 76, 106, 215) if dark_text else (255, 255, 255, 220)
    shadow_fg = (255, 255, 255, 130) if dark_text else (24, 20, 38, 125)

    f_date = load_font(26)
    f_time = load_font(118)
    f_pill = load_font(20)

    date_txt = "11月27日 星期五  甲辰年十月廿七"
    time_txt = "09:41"

    # Subtle shadow for universal legibility
    shadow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow_layer)
    db = sdraw.textbbox((0, 0), date_txt, font=f_date)
    tb = sdraw.textbbox((0, 0), time_txt, font=f_time)
    dx = (w - (db[2] - db[0])) // 2
    tx = (w - (tb[2] - tb[0])) // 2
    sdraw.text((dx, 112), date_txt, font=f_date, fill=shadow_fg)
    sdraw.text((tx, 148), time_txt, font=f_time, fill=shadow_fg)
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(5))
    im = Image.alpha_composite(im, shadow_layer)

    draw.text((dx, 110), date_txt, font=f_date, fill=sub_fg)
    draw.text((tx, 146), time_txt, font=f_time, fill=fg)

    # Bottom home indicator + lock-screen round buttons
    for cx, label in ((96, "手电"), (w - 96, "相机")):
        cy = h - 108
        draw.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=(30, 28, 42, 96), outline=(255, 255, 255, 150), width=2)
        lb = draw.textbbox((0, 0), label, font=f_pill)
        draw.text((cx - (lb[2] - lb[0]) // 2, cy - (lb[3] - lb[1]) // 2 - 2), label, font=f_pill, fill=(255, 255, 255, 235))

    bar_w = 220
    draw.rounded_rectangle(((w - bar_w) // 2, h - 28, (w + bar_w) // 2, h - 20), radius=4, fill=fg)

    out = Image.alpha_composite(im, overlay).convert("RGB")
    out.save(dst_png, format="PNG", optimize=True)


def build_finished_board(src_dir: Path, out_path: Path, title: str, subtitle: str) -> None:
    cw, ch = 360, 804
    cols, rows = 5, 2
    pad_x, pad_y = 44, 36
    gap_x, gap_y = 28, 92
    header_h = 152

    W = pad_x * 2 + cols * cw + (cols - 1) * gap_x
    H = header_h + rows * ch + (rows - 1) * gap_y + 112

    canvas = Image.new("RGBA", (W, H), (252, 247, 250, 255))
    draw = ImageDraw.Draw(canvas)

    # Soft pastel header bar
    draw.rounded_rectangle((pad_x, 26, W - pad_x, header_h - 18), radius=24, fill=(255, 236, 243, 255), outline=(244, 206, 222, 255), width=2)
    f_title = load_font(38)
    f_sub = load_font(22)
    f_card_t = load_font(21)
    f_card_s = load_font(17)

    draw.text((pad_x + 28, 44), title, font=f_title, fill=(56, 36, 62, 255))
    draw.text((pad_x + 28, 96), subtitle, font=f_sub, fill=(122, 88, 118, 255))

    for i, card in enumerate(CARDS):
        r, c = divmod(i, cols)
        x = pad_x + c * (cw + gap_x)
        y = header_h + r * (ch + gap_y)

        # Soft drop shadow
        sh = Image.new("RGBA", (cw + 24, ch + 24), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((12, 14, cw + 12, ch + 14), radius=22, fill=(96, 64, 92, 42))
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        canvas.alpha_composite(sh, (x - 12, y - 10))

        with Image.open(src_dir / f"{card['id']}.png") as im:
            rc = rounded_card(im, (cw, ch), radius=22)
        canvas.alpha_composite(rc, (x, y))
        draw.rounded_rectangle((x, y, x + cw - 1, y + ch - 1), radius=22, outline=(235, 205, 220, 255), width=2)

        draw.text((x + 4, y + ch + 10), f"#{card['id']}  {card['skins']}", font=f_card_t, fill=(54, 38, 64, 255))
        draw.text((x + 4, y + ch + 40), card["scene"], font=f_card_s, fill=(128, 92, 120, 255))

    canvas.convert("RGB").save(out_path, format="JPEG", quality=93, optimize=True)


def build_reference_board(out_path: Path) -> None:
    pvp_files = sorted((R1_DIR / "source" / "pvp").glob("*.jpg"))
    xhs_r2_files = sorted((R2_DIR / "source" / "xhs-r2").glob("*.webp"))

    cols = 8
    tw, th = 220, 294
    gap_x, gap_y = 20, 52
    pad = 40
    header_h = 148
    sec1_rows = (len(pvp_files) + cols - 1) // cols
    sec2_rows = (len(xhs_r2_files) + cols - 1) // cols

    W = pad * 2 + cols * tw + (cols - 1) * gap_x
    H = (
        header_h
        + 56 + sec1_rows * (th + gap_y)
        + 68 + sec2_rows * (th + gap_y)
        + 48
    )

    canvas = Image.new("RGBA", (W, H), (248, 249, 253, 255))
    draw = ImageDraw.Draw(canvas)
    f_title = load_font(36)
    f_sub = load_font(21)
    f_sec = load_font(26)
    f_lbl = load_font(16)

    draw.rounded_rectangle((pad, 24, W - pad, header_h - 18), radius=22, fill=(235, 242, 255, 255), outline=(204, 218, 246, 255), width=2)
    draw.text((pad + 26, 42), "原片与小红书参考独立归档总览（与 AI 生成成品严格分目录隔离）", font=f_title, fill=(36, 48, 78, 255))
    draw.text((pad + 26, 92), f"官方皮肤原片 {len(pvp_files)} 张（source/pvp） + 第二轮新增6篇小红书高赞参考原片 {len(xhs_r2_files)} 张（source/xhs-r2，仅吸收画风美感绝不照搬）", font=f_sub, fill=(84, 100, 136, 255))

    y_cur = header_h + 10
    draw.text((pad, y_cur), "A. 王者荣耀官方皮肤原画参考（少司缘 & 大司命 15 张，仅用于锁定服饰发型细节）", font=f_sec, fill=(44, 58, 92, 255))
    y_cur += 46
    for i, fp in enumerate(pvp_files):
        r, c = divmod(i, cols)
        x = pad + c * (tw + gap_x)
        y = y_cur + r * (th + gap_y)
        with Image.open(fp) as im:
            rc = rounded_card(im, (tw, th), radius=14)
        canvas.alpha_composite(rc, (x, y))
        draw.rounded_rectangle((x, y, x + tw - 1, y + th - 1), radius=14, outline=(210, 220, 238, 255), width=2)
        draw.text((x + 4, y + th + 8), fp.name, font=f_lbl, fill=(72, 84, 112, 255))

    y_cur += sec1_rows * (th + gap_y) + 22
    draw.text((pad, y_cur), "B. 第二轮新增 6 篇小红书清透二次元/韩漫参考原片（n6–n11 共 41 张，独立存放于 source/xhs-r2/）", font=f_sec, fill=(44, 58, 92, 255))
    y_cur += 46
    for i, fp in enumerate(xhs_r2_files):
        r, c = divmod(i, cols)
        x = pad + c * (tw + gap_x)
        y = y_cur + r * (th + gap_y)
        with Image.open(fp) as im:
            rc = rounded_card(im, (tw, th), radius=14)
        canvas.alpha_composite(rc, (x, y))
        draw.rounded_rectangle((x, y, x + tw - 1, y + th - 1), radius=14, outline=(210, 220, 238, 255), width=2)
        draw.text((x + 4, y + th + 8), fp.name, font=f_lbl, fill=(72, 84, 112, 255))

    canvas.convert("RGB").save(out_path, format="JPEG", quality=91, optimize=True)


def build_master_board(out_path: Path) -> None:
    W = 2160
    pad = 44
    header_h = 166
    ref_h = 330
    cw, ch = 376, 840
    gap_x, gap_y = 26, 88

    H = header_h + ref_h + 64 + 2 * ch + gap_y + 104
    canvas = Image.new("RGBA", (W, H), (253, 248, 251, 255))
    draw = ImageDraw.Draw(canvas)

    f_title = load_font(40)
    f_sub = load_font(22)
    f_sec = load_font(26)
    f_card_t = load_font(21)
    f_card_s = load_font(17)
    f_small = load_font(16)

    draw.rounded_rectangle((pad, 26, W - pad, header_h - 18), radius=26, fill=(255, 234, 242, 255), outline=(244, 202, 220, 255), width=2)
    draw.text((pad + 30, 44), "少司缘 × 大司命（祈缘）R2 清透二次元/韩漫神颜手机壁纸 10 张总预览", font=f_title, fill=(58, 34, 62, 255))
    draw.text((pad + 30, 98), "画幅 688×1536（9:20 竖屏锁屏） | 全露脸俊美二次元骨相 + 半身亲密互动 + 顶部留白不挡时间 | 原片与生成壁纸严格分目录归档", font=f_sub, fill=(124, 82, 112, 255))

    # Reference strip (4 official skins + 6 R2 XHS aesthetic inspirations)
    y_ref = header_h + 6
    draw.text((pad, y_ref), "参考审美源（左4张：官方皮肤设定；右6张：用户新增小红书 n6–n11 清透漫感代表作，仅提炼光影画风、构图100%原创）", font=f_sec, fill=(72, 48, 78, 255))
    strip_items = [
        (R1_DIR / "source/pvp/shaosiyuan_02.jpg", "官方·涂山红红/月初"),
        (R1_DIR / "source/pvp/shaosiyuan_01.jpg", "官方·少司缘原皮"),
        (R1_DIR / "source/pvp/dasiming_01.jpg", "官方·大司命原皮"),
        (R1_DIR / "source/pvp/wp_01.jpg", "官方·意贯长戈FMVP"),
        (R2_DIR / "source/xhs-r2/n6_01.webp", "小红书n6·真情侣好磕"),
        (R2_DIR / "source/xhs-r2/n7_05.webp", "小红书n7·高甜比心"),
        (R2_DIR / "source/xhs-r2/n8_01.webp", "小红书n8·15万赞水彩"),
        (R2_DIR / "source/xhs-r2/n9_03.webp", "小红书n9·韩漫摸头杀"),
        (R2_DIR / "source/xhs-r2/n10_01.webp", "小红书n10·祈缘同人"),
        (R2_DIR / "source/xhs-r2/n11_01.webp", "小红书n11·流光仙侠"),
    ]
    sw, sh = 186, 238
    sgap = (W - pad * 2 - 10 * sw) // 9
    for idx, (fp, lbl) in enumerate(strip_items):
        sx = pad + idx * (sw + sgap)
        sy = y_ref + 44
        with Image.open(fp) as im:
            rc = rounded_card(im, (sw, sh), radius=14)
        canvas.alpha_composite(rc, (sx, sy))
        draw.rounded_rectangle((sx, sy, sx + sw - 1, sy + sh - 1), radius=14, outline=(228, 202, 218, 255), width=2)
        draw.text((sx + 4, sy + sh + 8), lbl, font=f_small, fill=(104, 76, 102, 255))

    y_grid = y_ref + ref_h + 24
    draw.text((pad, y_grid), "R2 全新精修 10 张成品手机壁纸（images/01.png – 10.png，清透二次元水彩 & 韩漫近景神颜）", font=f_sec, fill=(58, 34, 62, 255))
    y_cards = y_grid + 44
    grid_left = (W - (5 * cw + 4 * gap_x)) // 2

    for i, card in enumerate(CARDS):
        r, c = divmod(i, 5)
        x = grid_left + c * (cw + gap_x)
        y = y_cards + r * (ch + gap_y)

        shadow = Image.new("RGBA", (cw + 24, ch + 24), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle((12, 14, cw + 12, ch + 14), radius=22, fill=(96, 62, 92, 42))
        shadow = shadow.filter(ImageFilter.GaussianBlur(8))
        canvas.alpha_composite(shadow, (x - 12, y - 10))

        with Image.open(R2_DIR / "images" / f"{card['id']}.png") as im:
            rc = rounded_card(im, (cw, ch), radius=22)
        canvas.alpha_composite(rc, (x, y))
        draw.rounded_rectangle((x, y, x + cw - 1, y + ch - 1), radius=22, outline=(235, 202, 220, 255), width=2)

        draw.text((x + 4, y + ch + 10), f"#{card['id']}  {card['skins']}", font=f_card_t, fill=(56, 36, 62, 255))
        draw.text((x + 4, y + ch + 40), card["scene"], font=f_card_s, fill=(128, 90, 118, 255))

    canvas.convert("RGB").save(out_path, format="JPEG", quality=93, optimize=True)


def main() -> None:
    skills_dir = R2_DIR / "05-Skills"
    skills_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO_ROOT / "skills" / "hok-couple-wallpapers-10" / "SKILL.md", skills_dir / "SKILL.md")

    ui_dir = R2_DIR / "images-ui"
    ui_dir.mkdir(parents=True, exist_ok=True)
    for idx in range(1, 11):
        render_lockscreen_ui(R2_DIR / "images" / f"{idx:02d}.png", ui_dir / f"{idx:02d}.png", idx)

    build_finished_board(
        R2_DIR / "images",
        R2_DIR / "00-10张成品总预览.jpg",
        "少司缘 × 大司命（祈缘）R2 清透二次元/韩漫手机壁纸 10 张成品总览",
        "规格：688 × 1536 PNG（9:20 锁屏画幅） | 全露脸神颜五官 · 半身亲密微互动 · 零水印 · 顶部留白",
    )
    build_finished_board(
        ui_dir,
        R2_DIR / "00-10张锁屏UI总预览.jpg",
        "少司缘 × 大司命（祈缘）R2 10 张手机壁纸 · 实机锁屏时钟 UI 效果总览",
        "验证顶部 22%–25% 留白呼吸区：09:41 时间与日期清晰可读，绝不遮挡大司命与少司缘眉眼",
    )
    build_reference_board(R2_DIR / "00-原片与小红书参考总预览.jpg")
    build_master_board(R2_DIR / "00-总预览.jpg")

    out_records = []
    for card in CARDS:
        fp = R2_DIR / "images" / f"{card['id']}.png"
        with Image.open(fp) as im:
            w, h = im.size
            fmt = im.format
        out_records.append(
            {
                **card,
                "file": f"images/{card['id']}.png",
                "ui_preview_file": f"images-ui/{card['id']}.png",
                "width": w,
                "height": h,
                "format": fmt,
                "bytes": fp.stat().st_size,
                "md5": md5_file(fp),
                "sha256": sha256_file(fp),
            }
        )

    manifest = {
        "project": "王者荣耀 少司缘 × 大司命（祈缘）R2 清透二次元/韩漫精修浪漫手机壁纸 10 张",
        "round": 2,
        "aspect_spec": {"width": 688, "height": 1536, "ratio": "9:20"},
        "skill_path": "skills/hok-couple-wallpapers-10/SKILL.md",
        "source_separation": {
            "official_pvp_dir": "../shaosiyuan-dasiming-mobile-10/source/pvp",
            "official_pvp_count": 15,
            "xhs_r1_dir": "../shaosiyuan-dasiming-mobile-10/source/xhs",
            "xhs_r1_count": 25,
            "xhs_r2_dir": "source/xhs-r2",
            "xhs_r2_count": 41,
            "generated_wallpapers_dir": "images",
            "generated_count": 10,
        },
        "wallpapers": out_records,
    }
    (R2_DIR / "output-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    readme = """# 少司缘 × 大司命（祈缘）R2 清透二次元/韩漫神颜手机壁纸 10 张交付包

## 一、第二轮（R2）核心审美升级说明

针对第一轮「偏欧美厚涂/3D油腻、大司命戴面具遮脸、远景人物太小不够惊艳」的问题，本轮深度拆解用户新增的 **6 篇小红书高赞笔记（`n6`–`n11`，共 41 张原片）**，全面重构为**清透二次元水彩赛璐璐 + 韩漫神颜半身特写**：

1. **画风彻底焕新**：告别厚重油画感，统一采用**清透空气感水彩、柔和细线勾勒、高明度春樱/星云流光**（吸收 `n8` 14.9 万赞水彩留白、`n6/n9` 韩漫神颜发丝光与 `n10` 祈缘同人氛围）。
2. **大司命 100% 全露脸俊美少年骨相**：将原皮与各皮肤的覆面面具化作高束于额前发间的青金龙角/金蝶/羽翼发冠，完整展现俊美眉眼与宠溺微表情。
3. **75% 半身/胸上近景亲密微互动**：全部采用近景特写，十张十种心动微动作（背后环颈戳脸、凭栏托腮撩发、团扇半遮欲吻、宠溺摸头杀、拂去唇角花瓣、红线绕指比心、指尖轻挑下巴、金蝶额头轻吻、耳畔低语绕发、捧花背后相拥），顶部预留 `22%–25%` 锁屏时钟纯净呼吸区。
4. **原片与生成结果严格隔离、零抄袭**：生图仅传入官方 `pvp` 皮肤设定图锁定服装特征，绝不传入小红书同人图，构图与动作 100% 原创。

## 二、目录结构（原片与生成成品严格分离）

- `source/xhs-r2/`：第二轮新增 6 篇小红书参考笔记原片（`n6_01.webp`–`n11_06.webp`，共 `41` 张，独立归档）
- `../shaosiyuan-dasiming-mobile-10/source/pvp/`：王者荣耀官方少司缘 & 大司命皮肤原画（`15` 张，独立归档）
- `images/01.png` – `images/10.png`：R2 全新精修 `688 × 1536` 无损 PNG 手机壁纸（`10` 张）
- `images-ui/01.png` – `images-ui/10.png`：叠加 `09:41` 锁屏时间日期的实机效果预览（`10` 张）
- `00-总预览.jpg`：项目总展板（官方设定 + 小红书参考代表作 + 10 张 R2 成品同屏对比）
- `00-原片与小红书参考总预览.jpg`：15 张官方原画 + 41 张 R2 小红书参考原片独立归档总表
- `00-10张成品总预览.jpg`：10 张无字纯净成品高清大图展板
- `00-10张锁屏UI总预览.jpg`：10 张锁屏时钟 UI 实机效果展板
- `情侣文案与皮肤台词集.md`：祈缘专属台词、全峡谷情皮金句、小红书文案及 10 张壁纸一对一配文
- `05-Skills/SKILL.md`：升级至 v2.0 神颜规范的 `hok-couple-wallpapers-10` 技能归档副本
- `output-manifest.json` / `xhs-r2-manifest.json` / `cloud-verification.json`：完整性与云端校验清单
"""
    (R2_DIR / "README.md").write_text(readme, encoding="utf-8")
    print("R2 packaging complete!")


if __name__ == "__main__":
    main()
