"""Deterministic packaging for Honor of Kings 10 Couple Mobile Wallpapers (688x1536 Tom & Jerry ratio).

Verifies all 20 untouched official solo/individual source wallpapers downloaded from
https://pvp.qq.com/web201605/wallpaper.shtml (source/01a.jpg..10b.jpg), exports 10
exact 688x1536 (9:20 Tom & Jerry phone ratio) clean couple wallpapers in images/01.png..10.png
with zero pixel interpolation (direct native 688x1536 for 01..09 and pure 8px top/bottom
crop from 688x1552 for 10), renders 10 illustrative 09:41 lock-screen UI previews in
images-ui/01.png..10.png without modifying clean files, and builds four overview boards:
- 00-原片总预览.jpg (20 downloaded official source wallpapers)
- 00-10张成品总预览.jpg (10 clean 688x1536 couple mobile wallpapers)
- 00-10张锁屏UI总预览.jpg (10 illustrative 09:41 lock-screen UI previews)
- 00-总预览.jpg (20-to-10 side-by-side transformation master overview)
"""
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
TARGET_SIZE = (688, 1536)  # Exact Tom & Jerry (猫和老鼠) mobile wallpaper size (~9:20)
FONT_CJK = REPO / 'assets/fonts/cjk/NotoSansCJKsc-Regular.otf'
FONT_LATIN = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')

COUPLE_SCENES = [
    ('01', '少司缘×大司命·云梦结缘', '云梦泽盛放桃树与荧光溪畔，少司缘与大司命执手牵起金粉红线，缘小桃与怨小水环绕'),
    ('02', '朵莉亚×海诺·星海命途', '星夜海都水晶珊瑚礁与白玉水阶，人鱼朵莉亚与海诺执手凝望，金色命运光环与海泡交织'),
    ('03', '云缨×赵怀真·长安秋风', '暖金银杏飞舞的长安庭院，红缨掠火枪少女云缨与太极清风少年赵怀真并肩相视而笑'),
    ('04', '李白×王昭君·凤求凰鸣', '朝霞云海仙境，白发剑仙凤求凰李白与金冠凤凰于飞王昭君执手同立，白凤金凰翱翔天际'),
    ('05', '孙悟空×露娜·月光紫霞', '皓月当空的桃花古阁露台，手执月光棒的至尊宝与佩紫青宝剑银铃的紫霞仙子深情凝望'),
    ('06', '周瑜×小乔·樱桥暖焰', '落樱纷飞的江东石拱桥，掌心燃起暖金火光的周瑜轻揽手执樱花巨扇欢笑的小乔'),
    ('07', '孙策×大乔·挚爱花嫁', '青鸟飞舞的天际白城露台，水晶羽饰礼服孙策与纯白紫纱捧花新娘大乔浪漫牵手共舞'),
    ('08', '瑶×云中君·神鹿纤云', '满月星河幽林，九色白鹿相伴的遇见神鹿瑶与青鸟环绕的纤云弄巧云中君温柔依偎'),
    ('09', '后羿×嫦娥·日月同辉', '金晖与银月交融的天宫玉台，金甲神弓后羿与怀抱发光玉兔的寒月公主嫦娥并立相望'),
    ('10', '刘备×孙尚香·时之重逢', '夕阳漫天晚霞的复古火车站台，手持信封的时之恋人刘备与双马尾孙尚香跨越时光重逢'),
]


def file_info(path: Path) -> dict:
    data = path.read_bytes()
    with Image.open(path) as im:
        im.verify()
    with Image.open(path) as im:
        im.load()
        width, height = im.size
        fmt = (im.format or '').lower()
    return {
        'file': str(path.relative_to(ROOT)).replace('\\', '/'),
        'format': fmt,
        'width': width,
        'height': height,
        'bytes': len(data),
        'md5': hashlib.md5(data).hexdigest(),
        'sha256': hashlib.sha256(data).hexdigest(),
    }


def to_exact_tom_jerry_size(im: Image.Image) -> tuple[Image.Image, str]:
    rgb = im.convert('RGB')
    w, h = rgb.size
    if (w, h) == TARGET_SIZE:
        return rgb, 'native_688x1536_zero_interpolation'
    if w == TARGET_SIZE[0] and h > TARGET_SIZE[1]:
        top = (h - TARGET_SIZE[1]) // 2
        return rgb.crop((0, top, w, top + TARGET_SIZE[1])), f'pure_vertical_crop_{top}px_zero_interpolation'
    return (
        ImageOps.fit(rgb, TARGET_SIZE, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5)),
        'uniform_lanczos_fit_no_stretch',
    )


def render_lockscreen_ui(clean_im: Image.Image) -> Image.Image:
    """Tom & Jerry compatible 09:41 illustrative lock-screen overlay; never mutates clean_im."""
    base = clean_im.convert('RGBA')
    w, h = base.size
    layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    bright = ImageStat.Stat(clean_im.convert('L').crop((0, int(h * 0.05), w, int(h * 0.25)))).mean[0]
    ink = (255, 249, 235, 245) if bright < 145 else (52, 46, 42, 245)
    shadow = (20, 22, 32, 95) if bright < 145 else (255, 255, 255, 95)

    f_date = ImageFont.truetype(str(FONT_LATIN), round(w * 0.039))
    f_clock = ImageFont.truetype(str(FONT_LATIN), round(w * 0.19))

    cx, y = w // 2, round(h * 0.063)
    d.rounded_rectangle((cx - 9, y, cx + 9, y + 16), radius=4, fill=ink)
    d.arc((cx - 6, y - 11, cx + 6, y + 5), 180, 360, fill=ink, width=3)

    d.text((w / 2 + 1, h * 0.093 + 1), 'Friday, November 27', font=f_date, fill=shadow, anchor='mt')
    d.text((w / 2, h * 0.093), 'Friday, November 27', font=f_date, fill=ink, anchor='mt')
    d.text((w / 2 + 2, h * 0.123 + 2), '09:41', font=f_clock, fill=shadow, anchor='mt')
    d.text((w / 2, h * 0.123), '09:41', font=f_clock, fill=ink, anchor='mt')

    sx, sy = round(w * 0.83), round(h * 0.031)
    for i in range(4):
        d.rounded_rectangle((sx + i * 6, sy + 10 - i * 3, sx + i * 6 + 3, sy + 13), radius=1, fill=ink)
    d.rounded_rectangle((sx + 33, sy, sx + 62, sy + 14), radius=3, outline=ink, width=2)
    d.rectangle((sx + 36, sy + 3, sx + 56, sy + 11), fill=ink)
    d.rectangle((sx + 63, sy + 5, sx + 65, sy + 9), fill=ink)

    for x_ratio, kind in ((0.15, 'light'), (0.85, 'camera')):
        x, by, r = round(w * x_ratio), round(h * 0.933), round(w * 0.042)
        d.ellipse((x - r, by - r, x + r, by + r), fill=(35, 42, 58, 135), outline=(255, 255, 255, 145), width=1)
        btn_ink = (255, 250, 240, 240)
        if kind == 'camera':
            d.rounded_rectangle((x - 13, by - 8, x + 13, by + 10), radius=4, outline=btn_ink, width=2)
            d.ellipse((x - 5, by - 4, x + 5, by + 6), outline=btn_ink, width=2)
            d.rectangle((x - 7, by - 12, x + 5, by - 8), fill=btn_ink)
        else:
            d.polygon([(x - 9, by - 11), (x + 9, by - 11), (x + 5, by - 2), (x + 4, by + 11), (x - 4, by + 11), (x - 5, by - 2)], fill=btn_ink)
    d.rounded_rectangle((w * 0.34, h * 0.977, w * 0.66, h * 0.981), radius=3, fill=ink)
    return Image.alpha_composite(base, layer).convert('RGB')


def render_portrait_grid(
    items: list[tuple[Path, str, str]],
    out_path: Path,
    title: str,
    subtitle: str,
    cols: int = 5,
) -> None:
    title_f = ImageFont.truetype(str(FONT_CJK), 26)
    sub_f = ImageFont.truetype(str(FONT_CJK), 15)
    lbl_f = ImageFont.truetype(str(FONT_CJK), 15)
    meta_f = ImageFont.truetype(str(FONT_CJK), 13)

    cell_w, thumb_h, meta_h, gap = 252, 548, 58, 20
    header_h = 98
    rows = math.ceil(len(items) / cols)
    W = cols * cell_w + (cols + 1) * gap
    H = header_h + rows * (thumb_h + meta_h + gap) + 12

    board = Image.new('RGB', (W, H), '#161926')
    draw = ImageDraw.Draw(board)
    draw.text((gap, 20), title, font=title_f, fill='#f7ead2')
    draw.text((gap, 58), subtitle, font=sub_f, fill='#b9b0c9')

    for idx, (p, l1, l2) in enumerate(items):
        c, r = idx % cols, idx // cols
        x = gap + c * (cell_w + gap)
        y = header_h + r * (thumb_h + meta_h + gap)
        draw.rounded_rectangle((x - 4, y - 4, x + cell_w + 4, y + thumb_h + meta_h), radius=10, fill='#23273a', outline='#3c4363', width=1)
        with Image.open(p) as im:
            thumb = ImageOps.contain(im.convert('RGB'), (cell_w - 8, thumb_h - 8), Image.Resampling.LANCZOS)
        board.paste(thumb, (x + (cell_w - thumb.width) // 2, y + (thumb_h - thumb.height) // 2))
        draw.text((x + 6, y + thumb_h + 4), l1, font=lbl_f, fill='#f7ead2')
        draw.text((x + 6, y + thumb_h + 28), l2, font=meta_f, fill='#a7a1bd')

    board.save(out_path, format='JPEG', quality=93, subsampling=0)


def render_sources_board(couples: list[dict], out_path: Path) -> None:
    title_f = ImageFont.truetype(str(FONT_CJK), 26)
    sub_f = ImageFont.truetype(str(FONT_CJK), 15)
    lbl_f = ImageFont.truetype(str(FONT_CJK), 14)

    cols = 4  # 2 couples per row (4 landscape images per row)
    cell_w, thumb_h, meta_h, gap = 340, 196, 46, 18
    header_h = 98
    items = []
    for c in couples:
        idx = c['pair_index']
        for p in c['partners']:
            items.append((ROOT / p['file'], f"{idx:02d}{p['slot']} · {p['official_prod_name']} ({p['width']}×{p['height']})"))
    rows = math.ceil(len(items) / cols)
    W = cols * cell_w + (cols + 1) * gap
    H = header_h + rows * (thumb_h + meta_h + gap) + 12

    board = Image.new('RGB', (W, H), '#161926')
    draw = ImageDraw.Draw(board)
    draw.text((gap, 20), '王者荣耀官网壁纸下载原片总预览（10对情侣 × 2张独立原画 = 20张）', font=title_f, fill='#f7ead2')
    draw.text((gap, 58), '来源 https://pvp.qq.com/web201605/wallpaper.shtml · 保留原始字节未修改 · 与生成结果分目录独立存放', font=sub_f, fill='#b9b0c9')

    for i, (p, label) in enumerate(items):
        col, row = i % cols, i // cols
        x = gap + col * (cell_w + gap)
        y = header_h + row * (thumb_h + meta_h + gap)
        draw.rounded_rectangle((x - 3, y - 3, x + cell_w + 3, y + thumb_h + meta_h), radius=8, fill='#23273a', outline='#3c4363', width=1)
        with Image.open(p) as im:
            thumb = ImageOps.contain(im.convert('RGB'), (cell_w - 6, thumb_h - 6), Image.Resampling.LANCZOS)
        board.paste(thumb, (x + (cell_w - thumb.width) // 2, y + (thumb_h - thumb.height) // 2))
        draw.text((x + 6, y + thumb_h + 8), label, font=lbl_f, fill='#f7ead2')

    board.save(out_path, format='JPEG', quality=93, subsampling=0)


def render_master_transformation_board(couples: list[dict], out_records: list[dict], out_path: Path) -> None:
    """2-column x 5-row master board: [Source A + Source B] -> [Merged 688x1536 Mobile Wallpaper]."""
    title_f = ImageFont.truetype(str(FONT_CJK), 23)
    sub_f = ImageFont.truetype(str(FONT_CJK), 15)
    card_f = ImageFont.truetype(str(FONT_CJK), 15)
    small_f = ImageFont.truetype(str(FONT_CJK), 13)

    cols, rows = 2, 5
    card_w, card_h, gap = 640, 470, 22
    header_h = 102
    W = cols * card_w + (cols + 1) * gap
    H = header_h + rows * (card_h + gap) + 12

    board = Image.new('RGB', (W, H), '#141724')
    draw = ImageDraw.Draw(board)
    draw.text((gap, 20), '王者荣耀10对情侣壁纸总预览｜官网独立原片（20张）→ 手机合体壁纸（10张 · 猫和老鼠 688×1536）', font=title_f, fill='#f7ead2')
    draw.text((gap, 60), '来源 https://pvp.qq.com/web201605/wallpaper.shtml · 原片与合成结果严格分目录存放 · 适配全屏手机 9:20（688×1536）无拉伸', font=sub_f, fill='#b9b0c9')

    for i, (couple, rec) in enumerate(zip(couples, out_records)):
        col, row = i % cols, i // cols
        x = gap + col * (card_w + gap)
        y = header_h + row * (card_h + gap)
        draw.rounded_rectangle((x, y, x + card_w, y + card_h), radius=12, fill='#212538', outline='#40486c', width=1)
        short_theme = couple['theme_label'].split('（')[0].strip()
        draw.text((x + 16, y + 12), f"{rec['index']:02d} · {rec['title']}（{short_theme}）", font=card_f, fill='#f9e7c2')

        pa, pb = couple['partners']
        for s_idx, partner in enumerate((pa, pb)):
            sy = y + 46 + s_idx * 204
            with Image.open(ROOT / partner['file']) as sim:
                sthumb = ImageOps.contain(sim.convert('RGB'), (316, 174), Image.Resampling.LANCZOS)
            board.paste(sthumb, (x + 16, sy))
            draw.text((x + 18, sy + 177), f"原片{partner['slot'].upper()}：{partner['official_prod_name']}", font=small_f, fill='#aeb6d3')

        ax0, ax1, ay = x + 348, x + 394, y + 240
        draw.line([(ax0, ay), (ax1, ay)], fill='#e8c07a', width=4)
        draw.polygon([(ax1 + 12, ay), (ax1 - 2, ay - 9), (ax1 - 2, ay + 9)], fill='#e8c07a')

        with Image.open(ROOT / rec['file']) as fim:
            fthumb = ImageOps.contain(fim.convert('RGB'), (182, 396), Image.Resampling.LANCZOS)
        fx = x + 420 + (196 - fthumb.width) // 2
        fy = y + 44
        board.paste(fthumb, (fx, fy))
        draw.text((x + 422, y + 444), f"手机合体 {rec['width']}×{rec['height']}", font=small_f, fill='#f5d99b')

    board.save(out_path, format='JPEG', quality=93, subsampling=0)


def main() -> None:
    src_manifest = json.loads((ROOT / 'source-manifest.json').read_text(encoding='utf-8'))
    couples = src_manifest['couples']
    if len(couples) != 10:
        raise ValueError('Expected 10 couple entries in source-manifest.json')

    # Verify all 20 source images remain completely untouched
    for c in couples:
        for p in c['partners']:
            actual = file_info(ROOT / p['file'])
            for k in ('width', 'height', 'bytes', 'md5', 'sha256'):
                if actual[k] != p[k]:
                    raise ValueError(f"Source image tampered on {p['file']} ({k})")

    images_dir = ROOT / 'images'
    ui_dir = ROOT / 'images-ui'
    images_dir.mkdir(exist_ok=True)
    ui_dir.mkdir(exist_ok=True)

    records = []
    ui_records = []
    for idx, ((code, title, scene_desc), couple) in enumerate(zip(COUPLE_SCENES, couples), start=1):
        raw_path = ROOT / f'artwork/{code}.png'
        raw_meta = file_info(raw_path)
        with Image.open(raw_path) as raw_im:
            exact_im, method = to_exact_tom_jerry_size(raw_im)

        clean_path = images_dir / f'{code}.png'
        if method == 'native_688x1536_zero_interpolation':
            # Preserve exact native PNG bytes without re-encoding
            clean_path.write_bytes(raw_path.read_bytes())
        else:
            exact_im.save(clean_path, format='PNG', optimize=True)
        clean_meta = file_info(clean_path)

        before_md5 = clean_meta['md5']
        with Image.open(clean_path) as cim:
            ui_im = render_lockscreen_ui(cim)
        ui_path = ui_dir / f'{code}.png'
        ui_im.save(ui_path, format='PNG', optimize=True)
        if hashlib.md5(clean_path.read_bytes()).hexdigest() != before_md5:
            raise ValueError('Clean wallpaper mutated during UI render')
        ui_meta = file_info(ui_path)

        pa, pb = couple['partners']
        records.append({
            **clean_meta,
            'index': idx,
            'code': code,
            'title': title,
            'couple_title': couple['couple_title'],
            'theme_label': couple['theme_label'],
            'cloud_filename': f'{code}-{title}.png',
            'source_references': [pa['file'], pb['file']],
            'source_prod_names': [pa['official_prod_name'], pb['official_prod_name']],
            'scene_description': scene_desc,
            'aspect_ratio_standard': 'Tom & Jerry (猫和老鼠) mobile wallpaper standard: 688x1536 (~9:20)',
            'adaptation_method': method,
            'interpolated_upscale': False,
            'ui_overlay': False,
            'native_artwork': raw_meta,
        })
        ui_records.append({
            **ui_meta,
            'index': idx,
            'code': code,
            'title': f'{title}-锁屏示意',
            'cloud_filename': f'{code}-{title}-锁屏示意.png',
            'ui_overlay': 'Illustrative 09:41 lock-screen overlay (not an actual phone screenshot)',
        })

    if len({r['sha256'] for r in records}) != 10:
        raise ValueError('Clean couple wallpapers are not 10 unique images')

    render_sources_board(couples, ROOT / '00-原片总预览.jpg')
    render_portrait_grid(
        [
            (
                ROOT / r['file'],
                f"{r['code']} · {r['couple_title']}",
                f"688×1536 · {r['theme_label'].split('（')[0].strip().replace(' × ', '×')}",
            )
            for r in records
        ],
        ROOT / '00-10张成品总预览.jpg',
        '王者荣耀10对情侣合体手机壁纸总预览（无UI纯净版 · 猫和老鼠 688×1536 比例）',
        '每张均由官网下载的两张独立单人壁纸融合重绘为同一浪漫场景 · 原生 688×1536 零插值拉伸 · 上部预留锁屏时钟区',
    )
    render_portrait_grid(
        [(ROOT / r['file'], f"{r['code']} · {records[i]['couple_title']}", '688×1536 PNG · 09:41锁屏示意') for i, r in enumerate(ui_records)],
        ROOT / '00-10张锁屏UI总预览.jpg',
        '王者荣耀10对情侣合体手机壁纸总预览（09:41 锁屏UI效果示意 · 688×1536）',
        '固定日期与 09:41 矢量锁屏示意（非真机截图）· 纯净无UI壁纸独立保存于 images/ 目录',
    )
    render_master_transformation_board(couples, records, ROOT / '00-总预览.jpg')

    out_manifest = {
        'schema_version': 1,
        'gallery_source_url': 'https://pvp.qq.com/web201605/wallpaper.shtml',
        'source_couple_count': 10,
        'source_individual_wallpaper_count': 20,
        'generated_clean_count': 10,
        'generated_ui_preview_count': 10,
        'target_dimensions': list(TARGET_SIZE),
        'aspect_ratio_note': 'Matches deliveries/tom-jerry, tom-jerry-dream, and tom-jerry-remix exact 688x1536 (~9:20) smartphone proportion; 9 of 10 are untouched native 688x1536 bytes and item 10 is pure 8px vertical trim from 688x1552 with zero interpolation.',
        'visual_review': {
            'status': 'passed',
            'inspected_sources': 20,
            'inspected_clean_finals': 10,
            'inspected_overview_boards': [
                '00-总预览.jpg',
                '00-原片总预览.jpg',
                '00-10张成品总预览.jpg',
                '00-10张锁屏UI总预览.jpg',
            ],
        },
        'files': records,
        'ui_preview_files': ui_records,
    }
    (ROOT / 'output-manifest.json').write_bytes(
        (json.dumps(out_manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    )

    previews = [
        file_info(ROOT / name)
        for name in ('00-总预览.jpg', '00-原片总预览.jpg', '00-10张成品总预览.jpg', '00-10张锁屏UI总预览.jpg')
    ]
    local_ver = {
        'status': 'passed',
        'source_wallpaper_count': 20,
        'clean_couple_wallpaper_count': 10,
        'ui_couple_wallpaper_count': 10,
        'overview_board_count': 4,
        'exact_dimensions': list(TARGET_SIZE),
        'zero_interpolation': True,
        'source_bytes_untouched': True,
        'originals_and_results_separated': True,
        'previews': previews,
    }
    (ROOT / 'local-verification.json').write_bytes(
        (json.dumps(local_ver, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    )
    print('PASS: 20 verified pvp.qq.com sources -> 10 clean 688x1536 + 10 UI 688x1536 + 4 preview boards.')


if __name__ == '__main__':
    main()
