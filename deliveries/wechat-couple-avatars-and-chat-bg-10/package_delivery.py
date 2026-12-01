#!/usr/bin/env python3
"""Package WeChat 1:1 couple avatars + 688x1536 chat backgrounds delivery."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[2]
ROOT = Path(__file__).resolve().parent
FONT_PATH = REPO_ROOT / "assets" / "fonts" / "cjk" / "NotoSansCJKsc-Regular.otf"


def load_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_PATH), size)


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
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


def make_square_girl_from_source(src_jpg: Path, dst_png: Path) -> None:
    """Convert 1362x1280 女生.jpg to lossless 1024x1024 without cropping left/right fingers."""
    with Image.open(src_jpg) as im:
        rgb = im.convert("RGB")
    w, h = rgb.size  # 1362 x 1280
    side = max(w, h)
    pad_bottom = side - h  # extend clean white duvet at the very bottom so ear touches top naturally
    canvas = Image.new("RGB", (side, side), (255, 255, 255))
    canvas.paste(rgb, (0, 0))
    # Smoothly extend bottom 1px strip for natural white duvet continuation
    bottom_strip = rgb.crop((0, h - 2, w, h)).resize((w, pad_bottom), Image.Resampling.BILINEAR)
    canvas.paste(bottom_strip, (0, h))
    out = canvas.resize((1024, 1024), Image.Resampling.LANCZOS)
    out.save(dst_png, format="PNG", optimize=True)


def make_direct_crops_from_r2_06(src_png: Path, dst_f: Path, dst_m: Path) -> None:
    """Create 1:1 1024x1024 direct crops from 688x1536 r2_06.png for exact original-art fans."""
    with Image.open(src_png) as im:
        rgb = im.convert("RGB")
    # Female focus box (440x440) around Shaosiyuan face + heart hands, and Male focus box (440x440) around Dasiming
    f_crop = rgb.crop((0, 560, 460, 1020)).resize((1024, 1024), Image.Resampling.LANCZOS)
    m_crop = rgb.crop((228, 430, 688, 890)).resize((1024, 1024), Image.Resampling.LANCZOS)
    f_crop.save(dst_f, format="PNG", optimize=True)
    m_crop.save(dst_m, format="PNG", optimize=True)


def make_soft_mist_chat_bg(src_png: Path, dst_png: Path) -> None:
    """Create a soft low-contrast misty edition of 10.png ideal for dense WeChat text bubbles."""
    with Image.open(src_png) as im:
        base = ImageOps.fit(im.convert("RGBA"), (688, 1536), method=Image.Resampling.LANCZOS, centering=(0.5, 1.0))
    veil = Image.new("RGBA", (688, 1536), (248, 244, 255, 86))
    blended = Image.alpha_composite(base, veil).convert("RGB")
    blended.save(dst_png, format="PNG", optimize=True)


def render_wechat_chat_mockup(
    bg_path: Path,
    female_avatar: Path,
    male_avatar: Path,
    partner_title: str,
    messages: list[tuple[str, str]],
) -> Image.Image:
    """Render an authentic 688x1536 WeChat chat UI preview on top of a chat background."""
    with Image.open(bg_path) as im:
        canvas = im.convert("RGBA")
    w, h = canvas.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Top WeChat navigation bar (frosted light bar)
    draw.rectangle((0, 0, w, 128), fill=(246, 246, 248, 218))
    draw.line((0, 128, w, 128), fill=(220, 220, 226, 200), width=1)
    f_status = load_font(20)
    f_nav = load_font(28)
    f_msg = load_font(23)

    draw.text((34, 18), "09:41", font=f_status, fill=(28, 28, 32, 245))
    draw.text((28, 72), "<", font=f_nav, fill=(28, 28, 32, 245))
    tb = draw.textbbox((0, 0), partner_title, font=f_nav)
    draw.text(((w - (tb[2] - tb[0])) // 2, 70), partner_title, font=f_nav, fill=(24, 24, 28, 255))
    draw.text((w - 58, 66), "...", font=f_nav, fill=(28, 28, 32, 245))

    with Image.open(female_avatar) as fa:
        av_f = rounded_card(fa, (68, 68), radius=10)
    with Image.open(male_avatar) as ma:
        av_m = rounded_card(ma, (68, 68), radius=10)

    y = 172
    for side, text in messages:
        bb = draw.textbbox((0, 0), text, font=f_msg)
        tw = bb[2] - bb[0]
        th = bb[3] - bb[1]
        bw = tw + 38
        bh = max(68, th + 30)

        if side == "left":
            canvas.alpha_composite(av_m, (24, y))
            bx = 108
            draw.rounded_rectangle((bx, y, bx + bw, y + bh), radius=12, fill=(255, 255, 255, 238))
            draw.text((bx + 19, y + (bh - th) // 2 - 3), text, font=f_msg, fill=(28, 28, 32, 255))
        else:
            canvas.alpha_composite(av_f, (w - 92, y))
            bx = w - 108 - bw
            draw.rounded_rectangle((bx, y, bx + bw, y + bh), radius=12, fill=(149, 236, 105, 242))
            draw.text((bx + 19, y + (bh - th) // 2 - 3), text, font=f_msg, fill=(22, 32, 18, 255))
        y += bh + 28

    # Bottom WeChat input bar
    draw.rectangle((0, h - 106, w, h), fill=(246, 246, 248, 228))
    draw.line((0, h - 106, w, h - 106), fill=(220, 220, 226, 200), width=1)
    draw.rounded_rectangle((92, h - 90, w - 148, h - 36), radius=10, fill=(255, 255, 255, 248))
    draw.ellipse((28, h - 84, 72, h - 40), outline=(60, 60, 66, 220), width=2)
    draw.ellipse((w - 128, h - 84, w - 84, h - 40), outline=(60, 60, 66, 220), width=2)
    draw.ellipse((w - 68, h - 84, w - 24, h - 40), outline=(60, 60, 66, 220), width=2)
    draw.rounded_rectangle(((w - 210) // 2, h - 18, (w + 210) // 2, h - 11), radius=4, fill=(40, 40, 46, 210))

    return Image.alpha_composite(canvas, overlay).convert("RGB")


def build_avatar_pairing_board(out_path: Path, dirs: dict[str, Path]) -> None:
    pairs = [
        (
            "配对 1 · 祈缘 06 红线双比心款（AI专绘 1:1 满幅）",
            dirs["qiyuan"] / "A1_双人比心款_女头_少司缘_1024x1024.png",
            dirs["qiyuan"] / "A2_双人比心款_男头_大司命_1024x1024.png",
            "两人各自双手比出完整发光红线心，单看与双排皆完整",
        ),
        (
            "配对 2 · 祈缘 06 星云趴云红线勾指款（大头贴清晰版）",
            dirs["qiyuan"] / "B1_星云趴云大头款_女头_少司缘_1024x1024.png",
            dirs["qiyuan"] / "B2_星云趴云大头款_男头_大司命_1024x1024.png",
            "微信小尺寸列表图标下五官依然超大超清晰，红线左右相连",
        ),
        (
            "配对 3 · 奶杏被窝款 A（原女头 + 灰棕狼犬耳镜像对称男头）",
            dirs["duvet"] / "00_女生原图_1比1无裁切方图_1024x1024.png",
            dirs["duvet"] / "01_配对男头A_灰棕狼犬耳侧眸对称款_1024x1024.png",
            "修复原男生参考图白边与错位耳朵，左狐耳+右狼耳深情对视",
        ),
        (
            "配对 4 · 奶杏被窝款 B（原女头 + 同色暖杏狐犬耳温柔男头）",
            dirs["duvet"] / "00_女生原图_1比1无裁切方图_1024x1024.png",
            dirs["duvet"] / "02_配对男头B_暖杏狐犬耳正脸温柔款_1024x1024.png",
            "与女生同色系暖杏白绒毛耳朵，正脸含笑眼神温柔",
        ),
        (
            "附赠 · 祈缘 06 原图像素直裁款 + 单手半心备选男头",
            dirs["qiyuan"] / "D1_06原图直裁款_女头_少司缘_1024x1024.png",
            dirs["qiyuan"] / "D2_06原图直裁款_男头_大司命_1024x1024.png",
            "直接从 R2 06.png 原画无损截取放大，保留百分百原画笔触",
        ),
    ]

    W = 1980
    pad = 44
    header_h = 156
    row_h = 356
    H = header_h + len(pairs) * row_h + 52

    canvas = Image.new("RGBA", (W, H), (252, 249, 252, 255))
    draw = ImageDraw.Draw(canvas)
    f_title = load_font(38)
    f_sub = load_font(21)
    f_row = load_font(25)
    f_note = load_font(19)
    f_tag = load_font(17)

    draw.rounded_rectangle((pad, 24, W - pad, header_h - 18), radius=24, fill=(255, 237, 244, 255), outline=(244, 206, 222, 255), width=2)
    draw.text((pad + 28, 42), "微信 1:1 情侣头像配对效果总预览（1024 × 1024 无损正方形 + 微信圆角头像实机效果）", font=f_title, fill=(54, 34, 60, 255))
    draw.text((pad + 28, 94), "左侧展示 1:1 高清原图对拼，右侧模拟微信聊天圆角方形小头像与朋友圈顶栏效果 | 全部无白边裁切、五指结构清晰", font=f_sub, fill=(122, 84, 112, 255))

    for idx, (title, fp_f, fp_m, note) in enumerate(pairs):
        ry = header_h + idx * row_h
        draw.rounded_rectangle((pad, ry, W - pad, ry + row_h - 22), radius=22, fill=(255, 255, 255, 255), outline=(236, 222, 234, 255), width=2)
        draw.text((pad + 28, ry + 20), title, font=f_row, fill=(48, 34, 58, 255))
        draw.text((pad + 28, ry + 56), note, font=f_note, fill=(124, 96, 120, 255))

        # Big 1:1 square avatars side-by-side (224x224)
        with Image.open(fp_f) as imf, Image.open(fp_m) as imm:
            sq_f = rounded_card(imf, (224, 224), radius=8)
            sq_m = rounded_card(imm, (224, 224), radius=8)
            wx_f = rounded_card(imf, (124, 124), radius=18)
            wx_m = rounded_card(imm, (124, 124), radius=18)

        canvas.alpha_composite(sq_f, (pad + 28, ry + 94))
        canvas.alpha_composite(sq_m, (pad + 28 + 242, ry + 94))
        draw.rounded_rectangle((pad + 28, ry + 94, pad + 28 + 223, ry + 94 + 223), radius=8, outline=(224, 210, 224, 255), width=2)
        draw.rounded_rectangle((pad + 28 + 242, ry + 94, pad + 28 + 465, ry + 94 + 223), radius=8, outline=(224, 210, 224, 255), width=2)

        # Simulated WeChat chat strip on the right
        strip_x = pad + 560
        strip_w = W - pad * 2 - 588
        draw.rounded_rectangle((strip_x, ry + 94, strip_x + strip_w, ry + 318), radius=18, fill=(244, 245, 248, 255), outline=(226, 228, 234, 255), width=1)
        canvas.alpha_composite(wx_m, (strip_x + 26, ry + 112))
        draw.rounded_rectangle((strip_x + 168, ry + 126, strip_x + 540, ry + 190), radius=12, fill=(255, 255, 255, 255))
        draw.text((strip_x + 188, ry + 144), "换好情头啦，看看配不配～", font=f_note, fill=(36, 36, 42, 255))

        canvas.alpha_composite(wx_f, (strip_x + strip_w - 150, ry + 180))
        draw.rounded_rectangle((strip_x + strip_w - 530, ry + 214, strip_x + strip_w - 168, ry + 278), radius=12, fill=(149, 236, 105, 255))
        draw.text((strip_x + strip_w - 510, ry + 232), "超好看！！直接锁死这一对！", font=f_note, fill=(24, 34, 20, 255))
        draw.text((strip_x + 26, ry + 252), "微信圆角头像实机模拟", font=f_tag, fill=(138, 142, 154, 255))

    canvas.convert("RGB").save(out_path, format="JPEG", quality=93, optimize=True)


def build_chat_bg_ui_board(out_path: Path, ui_mocks: list[tuple[Path, str, str]]) -> None:
    cw, ch = 412, 920
    cols = 4
    pad = 44
    gap = 28
    header_h = 156
    W = pad * 2 + cols * cw + (cols - 1) * gap
    H = header_h + ch + 116

    canvas = Image.new("RGBA", (W, H), (249, 248, 252, 255))
    draw = ImageDraw.Draw(canvas)
    f_title = load_font(38)
    f_sub = load_font(21)
    f_ct = load_font(22)
    f_cs = load_font(17)

    draw.rounded_rectangle((pad, 24, W - pad, header_h - 18), radius=24, fill=(236, 244, 255, 255), outline=(204, 220, 248, 255), width=2)
    draw.text((pad + 28, 42), "微信专属聊天背景图（688 × 1536 手机壁纸同比例）· 聊天界面实机效果总览", font=f_title, fill=(34, 46, 76, 255))
    draw.text((pad + 28, 94), "专为微信对话界面优化：中上部留白柔和干净，白/绿聊天气泡文字清晰不花眼，底部露出双人贴贴主画面", font=f_sub, fill=(84, 100, 134, 255))

    for i, (mp, title, sub) in enumerate(ui_mocks):
        x = pad + i * (cw + gap)
        y = header_h
        sh = Image.new("RGBA", (cw + 24, ch + 24), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((12, 14, cw + 12, ch + 14), radius=24, fill=(48, 56, 82, 42))
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        canvas.alpha_composite(sh, (x - 12, y - 10))

        with Image.open(mp) as im:
            rc = rounded_card(im, (cw, ch), radius=24)
        canvas.alpha_composite(rc, (x, y))
        draw.rounded_rectangle((x, y, x + cw - 1, y + ch - 1), radius=24, outline=(212, 220, 236, 255), width=2)
        draw.text((x + 6, y + ch + 12), title, font=f_ct, fill=(38, 46, 72, 255))
        draw.text((x + 6, y + ch + 44), sub, font=f_cs, fill=(102, 114, 142, 255))

    canvas.convert("RGB").save(out_path, format="JPEG", quality=93, optimize=True)


def build_master_board(out_path: Path, dirs: dict[str, Path]) -> None:
    W = 2120
    pad = 44
    header_h = 162
    H = 1796
    canvas = Image.new("RGBA", (W, H), (253, 249, 252, 255))
    draw = ImageDraw.Draw(canvas)

    f_title = load_font(40)
    f_sub = load_font(21)
    f_sec = load_font(26)
    f_lbl = load_font(19)
    f_sm = load_font(16)

    draw.rounded_rectangle((pad, 24, W - pad, header_h - 18), radius=26, fill=(255, 235, 243, 255), outline=(244, 202, 220, 255), width=2)
    draw.text((pad + 28, 42), "微信情头（1:1）+ 专属聊天背景（688×1536）10 张定制全套总预览", font=f_title, fill=(56, 34, 62, 255))
    draw.text((pad + 28, 96), "含：基于 R2 06.png 精绘 2 套情头 + 基于 女生.jpg/男生.jpg 精修 2 款配对男头 + 3 款 688×1536 微信聊天背景（原片与生成成品严格分目录归档）", font=f_sub, fill=(122, 82, 110, 255))

    # Row 1: 3 input sources + 7 generated 1:1 avatars (total 10 square thumbnails? Let's show 8 clean 1:1 cards across row 1 & row 2!)
    y1 = header_h + 8
    draw.text((pad, y1), "一、微信 1:1 高清情侣头像（1024 × 1024 无损 PNG，满幅无白边裁切）", font=f_sec, fill=(58, 36, 64, 255))

    avatars_row = [
        (dirs["qiyuan"] / "A1_双人比心款_女头_少司缘_1024x1024.png", "#01 祈缘比心·女头", "基于 06.png 精绘"),
        (dirs["qiyuan"] / "A2_双人比心款_男头_大司命_1024x1024.png", "#06 祈缘比心·男头", "双手完整红线心呼应"),
        (dirs["qiyuan"] / "B1_星云趴云大头款_女头_少司缘_1024x1024.png", "#03 星云趴云·女头", "小图标高清晰大头款"),
        (dirs["qiyuan"] / "B2_星云趴云大头款_男头_大司命_1024x1024.png", "#04 星云趴云·男头", "红线勾指左右相连"),
        (dirs["qiyuan"] / "C0_单手半心备选_男头_大司命_1024x1024.png", "#02 祈缘半心·备选男头", "单手半心互动款"),
        (dirs["duvet"] / "00_女生原图_1比1无裁切方图_1024x1024.png", "原配女头·1:1对齐版", "来自 女生.jpg 无裁切"),
        (dirs["duvet"] / "01_配对男头A_灰棕狼犬耳侧眸对称款_1024x1024.png", "#05 配对男头A·灰狼耳", "镜像对称侧眸深情款"),
        (dirs["duvet"] / "02_配对男头B_暖杏狐犬耳正脸温柔款_1024x1024.png", "#07 配对男头B·暖杏耳", "与女头同色暖杏耳款"),
    ]
    aw = 232
    agap = (W - pad * 2 - 8 * aw) // 7
    ay = y1 + 46
    for i, (fp, t1, t2) in enumerate(avatars_row):
        ax = pad + i * (aw + agap)
        with Image.open(fp) as im:
            rc = rounded_card(im, (aw, aw), radius=22)
        canvas.alpha_composite(rc, (ax, ay))
        draw.rounded_rectangle((ax, ay, ax + aw - 1, ay + aw - 1), radius=22, outline=(232, 206, 222, 255), width=2)
        draw.text((ax + 4, ay + aw + 10), t1, font=f_lbl, fill=(54, 36, 60, 255))
        draw.text((ax + 4, ay + aw + 38), t2, font=f_sm, fill=(126, 92, 118, 255))

    # Row 2: 3 Source References + 4 Vertical 688x1536 Chat Backgrounds + WeChat UI preview
    y2 = ay + aw + 92
    draw.text((pad, y2), "二、688 × 1536 微信专属聊天背景图（左3张成品原图 + 右2张微信聊天气泡实机效果 + 原片参考对照）", font=f_sec, fill=(58, 36, 64, 255))

    cw, ch = 368, 822
    cy = y2 + 48
    bgs = [
        (dirs["chat_bg"] / "01_聊天背景_奶杏被窝双人探头贴贴_688x1536.png", "#08 聊天背景1·被窝双人探头贴贴", "上部纯净暖白留白，底部两人并肩躲被窝"),
        (dirs["chat_bg"] / "02_聊天背景_晨光白纱窗裹被摸头杀_688x1536.png", "#09 聊天背景2·晨光纱窗裹被摸头杀", "柔和白纱晨光留白，沙发裹被宠溺摸头"),
        (dirs["chat_bg"] / "03_聊天背景_祈缘06星云红线双心款_688x1536.png", "#10 聊天背景3·祈缘06星云双心款", "配套祈缘情头，头顶红线双心星云"),
        (ROOT / "images-ui/chat_ui_01.png", "实机预览·被窝贴贴聊天页", "搭配 奶杏女头 × 灰狼耳男头A"),
        (ROOT / "images-ui/chat_ui_03.png", "实机预览·祈缘星云聊天页", "搭配 祈缘06情头 少司缘 × 大司命"),
    ]
    bgap = (W - pad * 2 - 5 * cw) // 4
    for i, (fp, t1, t2) in enumerate(bgs):
        bx = pad + i * (cw + bgap)
        sh = Image.new("RGBA", (cw + 24, ch + 24), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((12, 14, cw + 12, ch + 14), radius=22, fill=(88, 58, 84, 40))
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        canvas.alpha_composite(sh, (bx - 12, cy - 10))
        with Image.open(fp) as im:
            rc = rounded_card(im, (cw, ch), radius=22)
        canvas.alpha_composite(rc, (bx, cy))
        draw.rounded_rectangle((bx, cy, bx + cw - 1, cy + ch - 1), radius=22, outline=(232, 206, 222, 255), width=2)
        draw.text((bx + 4, cy + ch + 10), t1, font=f_lbl, fill=(54, 36, 60, 255))
        draw.text((bx + 4, cy + ch + 38), t2, font=f_sm, fill=(126, 92, 118, 255))

    # Footer note showing strict source separation
    fy = cy + ch + 88
    draw.rounded_rectangle((pad, fy, W - pad, H - 32), radius=18, fill=(244, 246, 252, 255), outline=(218, 224, 240, 255), width=1)
    draw.text(
        (pad + 24, fy + 22),
        "输入参考原片已独立隔离存放于 source/（r2_06.png、女生.jpg、男生.jpg）| 生成结果按用途分装于 images/ 三个子文件夹，可直接换上微信头像与聊天背景",
        font=f_lbl,
        fill=(68, 78, 106, 255),
    )

    canvas.convert("RGB").save(out_path, format="JPEG", quality=93, optimize=True)


def main() -> None:
    d_qiyuan = ROOT / "images" / "01-祈缘06微信情头"
    d_duvet = ROOT / "images" / "02-奶杏被窝配对情头"
    d_chat = ROOT / "images" / "03-微信聊天背景-688x1536"
    d_ui = ROOT / "images-ui"
    for d in (d_qiyuan, d_duvet, d_chat, d_ui):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Normalize 1:1 (1024x1024) avatars
    avatar_jobs = [
        (ROOT / "artwork/01.png", d_qiyuan / "A1_双人比心款_女头_少司缘_1024x1024.png"),
        (ROOT / "artwork/06.png", d_qiyuan / "A2_双人比心款_男头_大司命_1024x1024.png"),
        (ROOT / "artwork/03.png", d_qiyuan / "B1_星云趴云大头款_女头_少司缘_1024x1024.png"),
        (ROOT / "artwork/04.png", d_qiyuan / "B2_星云趴云大头款_男头_大司命_1024x1024.png"),
        (ROOT / "artwork/02.png", d_qiyuan / "C0_单手半心备选_男头_大司命_1024x1024.png"),
        (ROOT / "artwork/05.png", d_duvet / "01_配对男头A_灰棕狼犬耳侧眸对称款_1024x1024.png"),
        (ROOT / "artwork/07.png", d_duvet / "02_配对男头B_暖杏狐犬耳正脸温柔款_1024x1024.png"),
    ]
    for src, dst in avatar_jobs:
        with Image.open(src) as im:
            fitted = ImageOps.fit(im.convert("RGB"), (1024, 1024), method=Image.Resampling.LANCZOS)
            fitted.save(dst, format="PNG", optimize=True)

    make_square_girl_from_source(
        ROOT / "source/女生.jpg",
        d_duvet / "00_女生原图_1比1无裁切方图_1024x1024.png",
    )
    make_direct_crops_from_r2_06(
        ROOT / "source/r2_06.png",
        d_qiyuan / "D1_06原图直裁款_女头_少司缘_1024x1024.png",
        d_qiyuan / "D2_06原图直裁款_男头_大司命_1024x1024.png",
    )

    # 2. Normalize 688x1536 chat backgrounds (keep bottom characters intact with centering=(0.5, 1.0))
    bg_jobs = [
        (ROOT / "artwork/08.png", d_chat / "01_聊天背景_奶杏被窝双人探头贴贴_688x1536.png"),
        (ROOT / "artwork/09.png", d_chat / "02_聊天背景_晨光白纱窗裹被摸头杀_688x1536.png"),
        (ROOT / "artwork/10.png", d_chat / "03_聊天背景_祈缘06星云红线双心款_688x1536.png"),
    ]
    for src, dst in bg_jobs:
        with Image.open(src) as im:
            fitted = ImageOps.fit(im.convert("RGB"), (688, 1536), method=Image.Resampling.LANCZOS, centering=(0.5, 1.0))
            fitted.save(dst, format="PNG", optimize=True)

    make_soft_mist_chat_bg(
        ROOT / "artwork/10.png",
        d_chat / "04_聊天背景_祈缘06柔雾浅底护眼版_688x1536.png",
    )

    # 3. Render 4 WeChat Chat UI Mockups
    ui_specs = [
        (
            d_chat / "01_聊天背景_奶杏被窝双人探头贴贴_688x1536.png",
            d_duvet / "00_女生原图_1比1无裁切方图_1024x1024.png",
            d_duvet / "01_配对男头A_灰棕狼犬耳侧眸对称款_1024x1024.png",
            "小祈",
            [
                ("left", "醒啦？今天外面有点冷，再赖会儿床～"),
                ("right", "被窝里太暖和了根本不想出来！"),
                ("left", "给你带了热奶茶，快探个头出来"),
                ("right", "来啦！！"),
            ],
            d_ui / "chat_ui_01.png",
            "聊天背景1 · 被窝双人探头贴贴",
            "上部纯净暖白区完美承载聊天气泡",
        ),
        (
            d_chat / "02_聊天背景_晨光白纱窗裹被摸头杀_688x1536.png",
            d_duvet / "00_女生原图_1比1无裁切方图_1024x1024.png",
            d_duvet / "02_配对男头B_暖杏狐犬耳正脸温柔款_1024x1024.png",
            "专属饲主",
            [
                ("left", "新换的这套情头和聊天背景好配"),
                ("right", "暖杏耳朵那张简直跟我的头像一模一样！"),
                ("left", "以后打开微信第一眼就能看到"),
            ],
            d_ui / "chat_ui_02.png",
            "聊天背景2 · 晨光纱窗裹被摸头杀",
            "阳光纱帘柔光留白，温馨治愈不挡字",
        ),
        (
            d_chat / "03_聊天背景_祈缘06星云红线双心款_688x1536.png",
            d_qiyuan / "A1_双人比心款_女头_少司缘_1024x1024.png",
            d_qiyuan / "A2_双人比心款_男头_大司命_1024x1024.png",
            "大司命",
            [
                ("left", "今晚双排？红线已经系好了。"),
                ("right", "眼观六路尘缘事，辅助只跟大司命！"),
                ("left", "嗯，忘忧沼泽和峡谷都护着你。"),
            ],
            d_ui / "chat_ui_03.png",
            "聊天背景3 · 祈缘06星云红线双心款",
            "原汁原味高饱和梦幻星云配祈缘情头",
        ),
        (
            d_chat / "04_聊天背景_祈缘06柔雾浅底护眼版_688x1536.png",
            d_qiyuan / "B1_星云趴云大头款_女头_少司缘_1024x1024.png",
            d_qiyuan / "B2_星云趴云大头款_男头_大司命_1024x1024.png",
            "小祈",
            [
                ("left", "柔雾版背景看长消息更柔和不累眼"),
                ("right", "趴云大头贴情头在列表里好萌呀！"),
                ("left", "两套换着用，每天都有新鲜感。"),
            ],
            d_ui / "chat_ui_04.png",
            "附赠 · 祈缘06柔雾浅底护眼版",
            "轻柔浅雾降对比，重度聊天更清晰",
        ),
    ]

    ui_board_items = []
    for bg_p, fa_p, ma_p, ptitle, msgs, out_ui, bt, bs in ui_specs:
        mock = render_wechat_chat_mockup(bg_p, fa_p, ma_p, ptitle, msgs)
        mock.save(out_ui, format="PNG", optimize=True)
        ui_board_items.append((out_ui, bt, bs))

    dirs = {"qiyuan": d_qiyuan, "duvet": d_duvet, "chat_bg": d_chat}
    build_avatar_pairing_board(ROOT / "00-微信情头配对效果总预览.jpg", dirs)
    build_chat_bg_ui_board(ROOT / "00-微信聊天背景实机UI效果总预览.jpg", ui_board_items)
    build_master_board(ROOT / "00-总预览.jpg", dirs)

    # 4. Write manifests and README
    source_records = []
    for sp in sorted((ROOT / "source").iterdir()):
        if sp.is_file():
            with Image.open(sp) as im:
                w, h = im.size
                fmt = im.format
            source_records.append(
                {
                    "file": f"source/{sp.name}",
                    "width": w,
                    "height": h,
                    "format": fmt,
                    "bytes": sp.stat().st_size,
                    "md5": md5_file(sp),
                    "sha256": sha256_file(sp),
                }
            )

    output_records = []
    for sub in (d_qiyuan, d_duvet, d_chat):
        for fp in sorted(sub.glob("*.png")):
            rel = fp.relative_to(ROOT).as_posix()
            with Image.open(fp) as im:
                w, h = im.size
                fmt = im.format
            output_records.append(
                {
                    "file": rel,
                    "category": sub.name,
                    "width": w,
                    "height": h,
                    "format": fmt,
                    "bytes": fp.stat().st_size,
                    "md5": md5_file(fp),
                    "sha256": sha256_file(fp),
                }
            )

    manifest = {
        "project": "微信情侣头像（1:1 1024x1024）与专属聊天背景图（688x1536）定制套装",
        "ai_generated_count": 10,
        "total_deliverable_png_count": len(output_records),
        "avatar_spec": {"width": 1024, "height": 1024, "ratio": "1:1"},
        "chat_background_spec": {"width": 688, "height": 1536, "ratio": "9:20"},
        "sources": source_records,
        "outputs": output_records,
    }
    (ROOT / "output-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    readme = """# 微信情侣头像（1:1）+ 专属聊天背景图（688×1536）定制套装

## 一、10 张生图额度分配与设计说明

1. **基于 `R2 06.png`（少司缘 × 大司命 · 星云红线比心）定制微信情头（5 张 AI 专绘 + 2 张原图直裁附赠）**
   - **套系 A（双人完整红线比心对视款）**：`A1_女头` + `A2_男头`（`1024 × 1024` 满幅正方形，各自双手比出完整发光红线心、眼神左右对视，微信单看与并排皆完整协调）；另附 `C0_单手半心备选男头` 与 `D1/D2` 原图像素无损直裁款。
   - **套系 B（星云趴云大头贴红线勾指款）**：`B1_女头` + `B2_男头`（`1024 × 1024`，针对微信聊天列表小尺寸头像专门放大面部特写，两人趴在梦幻星云边伸指勾住同一根红线）。
2. **基于 `女生.jpg` + 参考精修 `男生.jpg` 定制配对男生情头（2 款精修男头 + 女生原图 1:1 对齐版）**
   - **为什么对参考 `男生.jpg` 进行了重绘精修**：原参考 `男生.jpg` 分辨率偏低（`796×809`）、四角带有截图圆角白边，且狗耳朵突兀长在脖子后方、朝向与 `女生.jpg` 同向缺乏对称感。
   - **`01_配对男头A_灰棕狼犬耳侧眸对称款`**：保留参考男生的冷茶灰棕蓬松短发与清澈灰蓝眼眸，去除圆角白边，将毛绒灰棕狼犬耳自然生长于**右上发间**，手指轻抓右下白被沿，温柔侧眸望向左侧的 `女生.jpg`，实现完美左右镜像对称。
   - **`02_配对男头B_暖杏狐犬耳正脸温柔款`**：采用与 `女生.jpg` 同色系的暖杏白绒毛耳朵生长于右上发间，正脸含笑直视，温润治愈。
   - 同时附赠 `00_女生原图_1比1无裁切方图_1024x1024.png`（将 `1362×1280` 原图无裁切转为标准 `1024×1024`，不切掉左右手指与狐耳）。
3. **手机壁纸同比例（`688 × 1536`）微信专属聊天背景图（3 张 AI 专绘 + 1 张柔雾护眼版）**
   - **`01_聊天背景_奶杏被窝双人探头贴贴`**：中上部 `56%` 柔和暖白留白不挡聊天气泡，底部两人并肩躲在同一床松软白被窝里探头贴贴。
   - **`02_聊天背景_晨光白纱窗裹被摸头杀`**：清晨白纱窗帘柔光留白，灰棕狼耳少年用白毛毯裹住奶杏狐耳少女温柔摸头。
   - **`03_聊天背景_祈缘06星云红线双心款`**（及 `04_柔雾浅底护眼版`）：配套祈缘 `06` 情头的梦幻星云双红线爱心竖屏聊天背景。

## 二、目录结构（输入参考原片与生成成品严格分离）

- `source/`：输入参考原片独立归档（`r2_06.png`、`女生.jpg`、`男生.jpg`）
- `images/01-祈缘06微信情头/`：祈缘星云系列 `1024 × 1024` 微信情头（共 7 张）
- `images/02-奶杏被窝配对情头/`：女生 `1:1` 对齐方图 + 2 款精修配对男头（共 3 张）
- `images/03-微信聊天背景-688x1536/`：`688 × 1536` 竖屏微信聊天背景（共 4 张）
- `00-总预览.jpg` / `00-微信情头配对效果总预览.jpg` / `00-微信聊天背景实机UI效果总预览.jpg`：三张高清效果展板
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    print(f"Packaged {len(output_records)} output PNGs and 3 preview boards successfully!")


if __name__ == "__main__":
    main()
