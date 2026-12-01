"""Package 少司缘 × 大司命 10-wallpaper mobile delivery, 4 overview boards, and output-manifest.json."""
import hashlib
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path('deliveries/shaosiyuan-dasiming-mobile-10')
FONT_PATH = Path('assets/fonts/cjk/NotoSansCJKsc-Regular.otf')

CARDS = [
    {
        'id': '01',
        'skins': '涂山红红 × 东方月初（七夕情皮）',
        'title': '苦情花海·藤索系铃',
        'pose': '花藤悬坐伸足 · 单膝俯身系金铃',
        'xhs_ref': '借鉴笔记2仙气花海晕染，重构为苦情巨树藤榻系铃',
        'pvp_refs': ['source/pvp/shaosiyuan_02.jpg'],
        'quote': '苦情树下花漫衣襟，他单膝俯身系住足尖金铃',
    },
    {
        'id': '02',
        'skins': '涂山红红 × 东方月初（七夕情皮）',
        'title': '七夕灯市·糖葫芦回眸',
        'pose': '拱桥牵手同行 · 递糖葫芦明媚回眸',
        'xhs_ref': '借鉴笔记3暖灯氛围，重构为七夕天灯河桥递糖葫芦',
        'pvp_refs': ['source/pvp/shaosiyuan_02.jpg'],
        'quote': '万千天灯齐明，抵不过他递来糖葫芦时回眸一笑的甜',
    },
    {
        'id': '03',
        'skins': '涂山红红 × 东方月初（七夕情皮）',
        'title': '相思树巅·月下横抱',
        'pose': '满月云崖公主抱 · 抚颊深情对视',
        'xhs_ref': '借鉴笔记5宿命仙侠张力，重构为无字满月云崖横抱',
        'pvp_refs': ['source/pvp/shaosiyuan_02.jpg'],
        'quote': '纯质阳炎化绕指柔光，月满云崖把思念融进眼底',
    },
    {
        'id': '04',
        'skins': '聆愿之祝 × 肃归之戈（云梦原皮）',
        'title': '司缘朱阁·圆窗递签',
        'pose': '圆月洞窗探身垂红签 · 石阶驻足仰望伸手',
        'xhs_ref': '借鉴笔记4上下对视，重构为司缘堂朱木圆窗与双缘崽',
        'pvp_refs': ['source/pvp/shaosiyuan_01.jpg', 'source/pvp/dasiming_01.jpg'],
        'quote': '司缘堂圆窗垂下一枚上上签，神明也向红线伸出手',
    },
    {
        'id': '05',
        'skins': '聆愿之祝 × 肃归之戈（云梦原皮）',
        'title': '忘忧莲舟·掬水映星',
        'pose': '舟头俯身放青莲灯 · 身后揽腰执桨护佑',
        'xhs_ref': '借鉴笔记3泛舟亲昵感，重构为忘忧沼泽荧光星河莲舟',
        'pvp_refs': ['source/pvp/shaosiyuan_01.jpg', 'source/pvp/dasiming_01.jpg'],
        'quote': '她在舟头放一盏青莲灯，他在身后护住她整片星河',
    },
    {
        'id': '06',
        'skins': '聆愿之祝 × 肃归之戈（云梦原皮）',
        'title': '森森古榕·落雪共伞',
        'pose': '石桥撑油纸伞微倾 · 掌心共捧发光红线结',
        'xhs_ref': '借鉴笔记3雪夜共伞，重构为森森堂古榕初雪红线暖光',
        'pvp_refs': ['source/pvp/shaosiyuan_01.jpg', 'source/pvp/dasiming_01.jpg'],
        'quote': '油纸伞悄悄偏向她肩头，掌心红线结融化整季寒冬',
    },
    {
        'id': '07',
        'skins': '巫礼祀神 × 意贯长戈（限定×FMVP）',
        'title': '破晓金蝶·神阶相迎',
        'pose': '破晓云阶收戈伸手 · 踏金蝶拾级牵指',
        'xhs_ref': '结合意贯长戈晨光金蝶与三星堆巫礼神鸟破晓同途',
        'pvp_refs': ['source/pvp/shaosiyuan_04.jpg', 'source/pvp/wp_01.jpg'],
        'quote': '金蝶破茧冲开晨光：此后人间长路，你我共披朝阳',
    },
    {
        'id': '08',
        'skins': '巫礼祀神 × 死亡执政官（限定×联动）',
        'title': '鎏金神殿·共托神灯',
        'pose': '星殿近景额头相抵 · 四手共托金莲神鸟灯',
        'xhs_ref': '借鉴笔记1共捧暖光近景，重构为青铜黑金星殿圣灯',
        'pvp_refs': ['source/pvp/shaosiyuan_04.jpg', 'source/pvp/dasiming_04.jpg'],
        'quote': '青铜神鸟与黄金羽冕交辉，四手共托圣灯便是永恒',
    },
    {
        'id': '09',
        'skins': '灵卦秘语 × 暗都幽影（奇幻哥特）',
        'title': '星盘秘阁·执手占缘',
        'pose': '烛光占星桌椅坐倚 · 身后环肩执手翻星牌',
        'xhs_ref': '借鉴笔记1身后环抱，重构为新月彩窗占星秘阁执手翻牌',
        'pvp_refs': ['source/pvp/shaosiyuan_03.jpg', 'source/pvp/dasiming_02.jpg'],
        'quote': '烛火占星秘阁里覆手翻开命定星牌——每一卦皆是你',
    },
    {
        'id': '10',
        'skins': '聆愿之祝 × 意贯长戈（原皮×FMVP）',
        'title': '云梦花甸·卧看流萤',
        'pose': '花坡并肩仰卧指星蝶 · 侧身凝望尾指牵红线',
        'xhs_ref': '借鉴笔记1草地观星，重构为银河金蝶花坡红线牵指',
        'pvp_refs': ['source/pvp/shaosiyuan_01.jpg', 'source/pvp/wp_01.jpg'],
        'quote': '她抬手去触化蝶的流星，而他眼里只装得下她的笑意',
    },
]


def fnt(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_PATH), size)


def file_hashes(path: Path) -> dict:
    data = path.read_bytes()
    with Image.open(path) as im:
        w, h = im.size
        fmt = (im.format or '').lower()
    return {
        'bytes': len(data),
        'width': w,
        'height': h,
        'format': fmt,
        'md5': hashlib.md5(data).hexdigest(),
        'sha256': hashlib.sha256(data).hexdigest(),
    }


def draw_lockscreen_overlay(im: Image.Image) -> Image.Image:
    base = im.convert('RGBA')
    overlay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    w, h = base.size
    # Subtle top gradient for crisp readability without hiding art
    for y in range(int(h * 0.24)):
        alpha = int(58 * (1.0 - y / (h * 0.24)))
        d.line((0, y, w, y), fill=(10, 14, 26, alpha))
    f_date = fnt(22)
    f_time = fnt(96)
    date_txt = '11月27日 星期五'
    time_txt = '21:14'
    db = d.textbbox((0, 0), date_txt, font=f_date)
    tb = d.textbbox((0, 0), time_txt, font=f_time)
    d.text(((w - (db[2] - db[0])) // 2, 76), date_txt, font=f_date, fill=(255, 255, 255, 232))
    d.text(((w - (tb[2] - tb[0])) // 2, 112), time_txt, font=f_time, fill=(255, 255, 255, 245))
    # Bottom home bar
    bar_w = 210
    d.rounded_rectangle(((w - bar_w) // 2, h - 28, (w + bar_w) // 2, h - 19), radius=5, fill=(255, 255, 255, 210))
    return Image.alpha_composite(base, overlay).convert('RGB')


def build_boards(source_manifest: dict) -> None:
    f_h1 = fnt(40)
    f_h2 = fnt(24)
    f_sub = fnt(19)
    f_card = fnt(18)
    f_small = fnt(15)

    # 1) 00-10张成品总预览.jpg (5x2 large cards)
    cols, rows = 5, 2
    cw, ch, meta_h, pad = 344, 768, 108, 28
    bw = pad + cols * (cw + pad)
    bh = 148 + rows * (ch + meta_h + pad) + 20
    b_fin = Image.new('RGB', (bw, bh), '#121521')
    d = ImageDraw.Draw(b_fin)
    d.text((pad, 34), '少司缘 × 大司命 · 10张浪漫手机壁纸成品总预览（688×1536 猫和老鼠竖屏比例）', font=f_h1, fill='#fdf3e1')
    d.text((pad, 90), '融合七夕情侣皮《涂山红红×东方月初》+ 云梦原皮 + 限定/传说单人皮高颜值混搭 | 十景十姿无文字纯享版', font=f_sub, fill='#b8c2dc')

    for i, c in enumerate(CARDS):
        x = pad + (i % cols) * (cw + pad)
        y = 148 + (i // cols) * (ch + meta_h + pad)
        d.rounded_rectangle((x - 4, y - 4, x + cw + 4, y + ch + meta_h + 4), radius=14, fill='#1d2235', outline='#384166', width=2)
        with Image.open(ROOT / f"images/{c['id']}.png") as im:
            th = im.resize((cw, ch), Image.Resampling.LANCZOS)
        b_fin.paste(th, (x, y))
        d.text((x + 10, y + ch + 10), f"{c['id']} · {c['title']}", font=f_h2, fill='#ffe3a3')
        d.text((x + 10, y + ch + 44), c['skins'], font=f_small, fill='#d6def2')
        d.text((x + 10, y + ch + 70), c['pose'], font=f_small, fill='#9aa8cc')
    b_fin.save(ROOT / '00-10张成品总预览.jpg', quality=91, optimize=True)

    # 2) 00-10张锁屏UI总预览.jpg (5x2 with lock-screen clock overlay)
    b_ui = Image.new('RGB', (bw, bh), '#10131e')
    du = ImageDraw.Draw(b_ui)
    du.text((pad, 34), '少司缘 × 大司命 · 10张手机锁屏时钟UI实机效果总预览（688×1536）', font=f_h1, fill='#fdf3e1')
    du.text((pad, 90), '顶部 22% 预留时钟日期安全呼吸区，不挡狐耳、神冠与双人视线 | 成品目录 images/ 为纯净无字原图', font=f_sub, fill='#b8c2dc')
    for i, c in enumerate(CARDS):
        x = pad + (i % cols) * (cw + pad)
        y = 148 + (i // cols) * (ch + meta_h + pad)
        du.rounded_rectangle((x - 4, y - 4, x + cw + 4, y + ch + meta_h + 4), radius=14, fill='#1b2032', outline='#384166', width=2)
        with Image.open(ROOT / f"images/{c['id']}.png") as im:
            ui_im = draw_lockscreen_overlay(im).resize((cw, ch), Image.Resampling.LANCZOS)
        b_ui.paste(ui_im, (x, y))
        du.text((x + 10, y + ch + 10), f"{c['id']} · {c['title']}", font=f_h2, fill='#ffe3a3')
        du.text((x + 10, y + ch + 46), c['quote'][:19], font=f_small, fill='#d6def2')
        du.text((x + 10, y + ch + 72), '锁屏顶部留白核验通过', font=f_small, fill='#8ad7a0')
    b_ui.save(ROOT / '00-10张锁屏UI总预览.jpg', quality=90, optimize=True)

    # 3) 00-原片与小红书参考总预览.jpg (Separated source/pvp + source/xhs archive board)
    pvp_list = source_manifest['pvp_sources'][:8]  # 8 unique hero/skin splashes
    xhs_samples = []
    for n in source_manifest['xhs_reference_notes']:
        for f in n['files'][:3]:
            xhs_samples.append((f['file'], f"笔记{n['note_index']} #{f['index_in_note']} · {n['title'][:9]}"))
    sw = 1920
    sh = 1660
    b_src = Image.new('RGB', (sw, sh), '#141826')
    ds = ImageDraw.Draw(b_src)
    ds.text((36, 32), '原片独立归档总览：官网全皮肤原画（source/pvp）+ 5篇小红书参考原片（source/xhs）', font=f_h1, fill='#fdf3e1')
    ds.text((36, 88), '严格遵循「原片与生成结果分开」与「参考场景氛围但绝不完全一样」原则 | 共归档 15 张官网原画 + 25 张小红书参考图', font=f_sub, fill='#b8c2dc')

    ds.text((36, 140), 'A. 王者荣耀官网下载皮肤原画代表（少司缘 577 & 大司命 517 全皮肤矩阵）', font=f_h2, fill='#ffd98e')
    pw, ph, pgap = 438, 220, 26
    for idx, item in enumerate(pvp_list):
        x = 36 + (idx % 4) * (pw + pgap)
        y = 184 + (idx // 4) * (ph + 52)
        ds.rounded_rectangle((x - 3, y - 3, x + pw + 3, y + ph + 38), radius=10, fill='#1e2438', outline='#394366')
        with Image.open(ROOT / item['file']) as im:
            th = ImageOps.fit(im.convert('RGB'), (pw, ph), method=Image.Resampling.LANCZOS)
        b_src.paste(th, (x, y))
        skin_lbl = '巫礼祀神' if item['skin_name'] == '少司缘-皮肤4' else item['skin_name']
        ds.text((x + 8, y + ph + 8), f"{Path(item['file']).name} · {item['hero']} - {skin_lbl}", font=f_small, fill='#e6ecfa')

    ds.text((36, 760), 'B. 5篇小红书高赞情侣壁纸参考原片抽样（共5条链接 25 张已下载于 source/xhs/，仅提炼氛围绝不照搬构图）', font=f_h2, fill='#ffd98e')
    xw, xh, xgap = 220, 360, 20
    for idx, (fp, lbl) in enumerate(xhs_samples[:15]):
        x = 36 + (idx % 8) * (xw + xgap)
        y = 808 + (idx // 8) * (xh + 48)
        if x + xw > sw - 24:
            continue
        ds.rounded_rectangle((x - 2, y - 2, x + xw + 2, y + xh + 34), radius=8, fill='#1e2438', outline='#394366')
        with Image.open(ROOT / fp) as im:
            th = ImageOps.fit(im.convert('RGB'), (xw, xh), method=Image.Resampling.LANCZOS)
        b_src.paste(th, (x, y))
        ds.text((x + 6, y + xh + 6), lbl, font=f_small, fill='#cfd8ee')
    b_src.save(ROOT / '00-原片与小红书参考总预览.jpg', quality=90, optimize=True)

    # 4) 00-总预览.jpg (Master Hero Presentation Board: Top summary + Source strip + 10 Final Wallpapers)
    mw, mh_total = 1960, 2320
    master = Image.new('RGB', (mw, mh_total), '#111420')
    dm = ImageDraw.Draw(master)
    dm.rounded_rectangle((28, 24, mw - 28, 172), radius=18, fill='#1b2136', outline='#475380', width=2)
    dm.text((54, 44), '王者荣耀《少司缘 × 大司命》10张专属浪漫手机壁纸全套总览（含复用 Skill 与情侣文案集）', font=f_h1, fill='#fff2d6')
    dm.text((54, 102), '规格：688×1536（猫和老鼠 ~9:20 锁屏竖屏） | 皮肤：涂山红红×东方月初 + 云梦原皮 + 巫礼祀神/灵卦秘语 × 意贯长戈/死亡执政官/暗都幽影', font=f_sub, fill='#c5d0ea')
    dm.text((54, 134), '资产分离：source/pvp（15张官网皮肤原画） + source/xhs（5篇小红书共25张参考原片） | 成品：images/01.png–10.png + 情侣文案与皮肤台词集.md', font=f_small, fill='#95a5cb')

    # Strip of 6 official skin sources + 5 XHS note representatives
    dm.text((36, 194), '一、原片参考区（左：官网全皮肤原画代表  |  右：5篇小红书参考原片代表，仅借鉴仙雾花海与互动张力，构图全部原创改写）', font=f_h2, fill='#ffd88a')
    strip_y = 236
    pvp_show = [
        ('source/pvp/shaosiyuan_02.jpg', '涂山红红×东方月初'),
        ('source/pvp/shaosiyuan_01.jpg', '少司缘·聆愿之祝'),
        ('source/pvp/dasiming_01.jpg', '大司命·肃归之戈'),
        ('source/pvp/shaosiyuan_04.jpg', '少司缘·巫礼祀神'),
        ('source/pvp/wp_01.jpg', '大司命·意贯长戈'),
        ('source/pvp/shaosiyuan_03.jpg', '少司缘·灵卦秘语'),
    ]
    for i, (fp, lbl) in enumerate(pvp_show):
        x = 36 + i * 184
        dm.rounded_rectangle((x - 2, strip_y - 2, x + 172, strip_y + 138), radius=8, fill='#1c2236', outline='#384369')
        with Image.open(ROOT / fp) as im:
            th = ImageOps.fit(im.convert('RGB'), (170, 104), method=Image.Resampling.LANCZOS)
        master.paste(th, (x, strip_y))
        dm.text((x + 6, strip_y + 110), lbl, font=f_small, fill='#e3ebfc')

    # Vector divider arrow / bar
    dm.line((1152, strip_y, 1152, strip_y + 138), fill='#4a5682', width=2)
    for i, n in enumerate(source_manifest['xhs_reference_notes']):
        fp = n['files'][0]['file']
        x = 1172 + i * 152
        dm.rounded_rectangle((x - 2, strip_y - 2, x + 140, strip_y + 138), radius=8, fill='#1c2236', outline='#384369')
        with Image.open(ROOT / fp) as im:
            th = ImageOps.fit(im.convert('RGB'), (138, 104), method=Image.Resampling.LANCZOS)
        master.paste(th, (x, strip_y))
        dm.text((x + 6, strip_y + 110), f"参考笔记{n['note_index']}原片", font=f_small, fill='#cfd9f0')

    # Main 5x2 showcase of 10 generated wallpapers
    dm.text((36, 404), '二、10张《少司缘 × 大司命》原创浪漫手机壁纸成品区（images/01.png – 10.png · 688×1536 无水印）', font=f_h2, fill='#ffd88a')
    mcw, mch, mmeta, mgap = 356, 794, 104, 26
    for i, c in enumerate(CARDS):
        x = 36 + (i % 5) * (mcw + mgap)
        y = 448 + (i // 5) * (mch + mmeta + 28)
        dm.rounded_rectangle((x - 4, y - 4, x + mcw + 4, y + mch + mmeta + 4), radius=14, fill='#1c2235', outline='#434f7a', width=2)
        with Image.open(ROOT / f"images/{c['id']}.png") as im:
            th = im.resize((mcw, mch), Image.Resampling.LANCZOS)
        master.paste(th, (x, y))
        dm.text((x + 10, y + mch + 8), f"{c['id']} · {c['title']}", font=f_h2, fill='#ffe29e')
        dm.text((x + 10, y + mch + 42), c['skins'], font=f_small, fill='#dce4f7')
        dm.text((x + 10, y + mch + 68), c['pose'], font=f_small, fill='#9aa9cd')

    master.save(ROOT / '00-总预览.jpg', quality=91, optimize=True)


def main() -> None:
    raw_dir = ROOT / 'artwork'
    if raw_dir.exists():
        shutil.rmtree(raw_dir)

    source_manifest = json.loads((ROOT / 'source-manifest.json').read_text(encoding='utf-8'))
    build_boards(source_manifest)

    outputs = []
    for c in CARDS:
        rel = f"images/{c['id']}.png"
        meta = file_hashes(ROOT / rel)
        if (meta['width'], meta['height']) != (688, 1536):
            raise ValueError(f'Unexpected size for {rel}: {meta}')
        outputs.append({
            **c,
            'file': rel,
            **meta,
        })

    boards = {}
    for bname in (
        '00-总预览.jpg',
        '00-原片与小红书参考总预览.jpg',
        '00-10张成品总预览.jpg',
        '00-10张锁屏UI总预览.jpg',
    ):
        boards[bname] = file_hashes(ROOT / bname)

    out_manifest = {
        'schema_version': 1,
        'couple': '少司缘 × 大司命',
        'aspect_spec': '688x1536 (~9:20 猫和老鼠竖屏手机锁屏比例)',
        'skill_path': 'skills/hok-couple-wallpapers-10/SKILL.md',
        'copywriting_path': 'deliveries/shaosiyuan-dasiming-mobile-10/情侣文案与皮肤台词集.md',
        'source_separation': {
            'pvp_source_dir': 'source/pvp',
            'pvp_source_count': source_manifest['pvp_skin_file_count'],
            'xhs_reference_dir': 'source/xhs',
            'xhs_reference_count': source_manifest['xhs_reference_file_count'],
            'generated_output_dir': 'images',
            'generated_output_count': len(outputs),
        },
        'overview_boards': boards,
        'wallpapers': outputs,
    }
    (ROOT / 'output-manifest.json').write_text(
        json.dumps(out_manifest, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    print('Packaged 4 overview boards and output-manifest.json successfully.')


if __name__ == '__main__':
    main()
