"""Actions-only public official wallpaper downloader for pvp.qq.com couples (0695).

Queries the official Honor of Kings wallpaper gallery feed backing
https://pvp.qq.com/web201605/wallpaper.shtml (apps.game.qq.com workList_inc.cgi)
and official hero list (pvp.qq.com/web201605/js/herolist.json), selects 10
canonical couples / official couple-skin pairs (starting with 少司缘 × 大司命)
where both partners have distinct individual wallpapers, verifies full Pillow
decode, and writes 20 untouched source wallpapers (01a..10b) to
deliveries/pvp-couples-mobile-10/source/.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import os
from pathlib import Path
import re
import tempfile
import urllib.parse
import urllib.request
from urllib.parse import urlparse

from PIL import Image, ImageChops, ImageStat

ROOT = Path('deliveries/pvp-couples-mobile-10')
GALLERY_PAGE_URL = 'https://pvp.qq.com/web201605/wallpaper.shtml'
WORKLIST_API_TMPL = (
    'https://apps.game.qq.com/cgi-bin/ams/module/ishow/V1.0/query/workList_inc.cgi'
    '?activityId=2735&sVerifyCode=ABCD&sDataType=JSON&iListNum=20&totalpage=0'
    '&page={page}&iOrder=0&iSortNumClose=1&iAMSActivityId=51991&_everyRead=true'
    '&iTypeId=2&iFlowId=267733&iActId=2735&iModuleId=2735'
)
HEROLIST_URL = 'https://pvp.qq.com/web201605/js/herolist.json'
BIGSKIN_TMPL = 'https://game.gtimg.cn/images/yxzj/img201606/skin/hero-info/{ename}/{ename}-bigskin-{idx}.jpg'

ALLOWED_DOMAINS = ('pvp.qq.com', 'apps.game.qq.com', 'shp.qpic.cn', 'qpic.cn', 'game.gtimg.cn')
JSON_CAP = 2 * 1024 * 1024
IMAGE_CAP = 12 * 1024 * 1024
TOTAL_CAP = 65 * 1024 * 1024
MAX_PAGES = 80

# Priority roster of canonical Honor of Kings couples & official couple-skin pairs.
# Pair #1 is locked to 少司缘 × 大司命 per user request.
COUPLE_ROSTER = [
    {
        'couple_key': 'shaosiyuan_dasiming',
        'couple_title': '少司缘 × 大司命',
        'relationship': '云梦泽司缘与司命官配CP · 狐妖小红娘情侣皮肤',
        'variants': [
            (('少司缘', '涂山红红'), ('大司命', '东方月初'), '涂山红红 × 东方月初（情侣皮肤）'),
            (('少司缘', '聆愿之祝'), ('大司命', '肃归之戈'), '聆愿之祝 × 肃归之戈（英雄伴生原画）'),
            (('少司缘', '灵卦秘语'), ('大司命', '暗都幽影'), '灵卦秘语 × 暗都幽影（伴生皮肤）'),
        ],
    },
    {
        'couple_key': 'duoliya_hainuo',
        'couple_title': '朵莉亚 × 海诺',
        'relationship': '人鱼之歌与命运之引官配CP · 520心动手记情侣皮肤',
        'variants': [
            (('朵莉亚', '心动手记'), ('海诺', '心动手记'), '心动手记（520限定情侣皮肤）'),
            (('朵莉亚', '人鱼之歌'), ('海诺', '命运之引'), '人鱼之歌 × 命运之引（官配原画）'),
        ],
    },
    {
        'couple_key': 'yunying_zhaohuaizhen',
        'couple_title': '云缨 × 赵怀真',
        'relationship': '长安青梅竹马官配CP · 七夕鹤归松栖情侣皮肤',
        'variants': [
            (('云缨', '鹤归松栖'), ('赵怀真', '鹤归松栖'), '鹤归松栖（七夕限定情侣皮肤）'),
            (('云缨', '燎原之心'), ('赵怀真', '自在之心'), '燎原之心 × 自在之心（官配原画）'),
        ],
    },
    {
        'couple_key': 'libai_wangzhaojun',
        'couple_title': '李白 × 王昭君',
        'relationship': '凤求凰与凤凰于飞官方情侣皮肤',
        'variants': [
            (('李白', '凤求凰'), ('王昭君', '凤凰于飞'), '凤求凰 × 凤凰于飞（经典情侣皮肤）'),
        ],
    },
    {
        'couple_key': 'sunwukong_luna',
        'couple_title': '孙悟空 × 露娜',
        'relationship': '至尊宝与紫霞仙子 / 大圣娶亲与一生所爱官方情侣皮肤',
        'variants': [
            (('孙悟空', '至尊宝'), ('露娜', '紫霞仙子'), '至尊宝 × 紫霞仙子（情人节情侣皮肤）'),
            (('孙悟空', '大圣娶亲'), ('露娜', '一生所爱'), '大圣娶亲 × 一生所爱（情人节情侣皮肤）'),
        ],
    },
    {
        'couple_key': 'zhouyu_xiaoqiao',
        'couple_title': '周瑜 × 小乔',
        'relationship': '江东官配夫妻 · 音你心动 / 真爱花嫁 / 原画情侣',
        'variants': [
            (('周瑜', '音你心动'), ('小乔', '音你心动'), '音你心动（520情侣皮肤）'),
            (('周瑜', '铁血都督'), ('小乔', '恋之微风'), '铁血都督 × 恋之微风（官配独立原画）'),
        ],
    },
    {
        'couple_key': 'sunce_daqiao',
        'couple_title': '孙策 × 大乔',
        'relationship': '江东官配夫妻 · 挚爱花嫁 / 猫狗日记情侣皮肤',
        'variants': [
            (('孙策', '挚爱之约'), ('大乔', '挚爱花嫁'), '挚爱之约 × 挚爱花嫁（520婚礼情侣皮肤）'),
            (('孙策', '猫狗日记'), ('大乔', '猫狗日记'), '猫狗日记（情侣皮肤）'),
            (('孙策', '光明之海'), ('大乔', '沧海之曜'), '光明之海 × 沧海之曜（官配原画）'),
        ],
    },
    {
        'couple_key': 'yao_yunzhongjun',
        'couple_title': '瑶 × 云中君',
        'relationship': '云梦泽鹿灵与神鸟官配CP · 时之祈愿情人节皮肤',
        'variants': [
            (('瑶', '时之祈愿'), ('云中君', '时之祈愿'), '时之祈愿（情人节情侣皮肤）'),
            (('瑶', '遇见神鹿'), ('云中君', '纤云弄巧'), '遇见神鹿 × 纤云弄巧'),
            (('瑶', '鹿灵守心'), ('云中君', '流云之翼'), '鹿灵守心 × 流云之翼（官配原画）'),
        ],
    },
    {
        'couple_key': 'houyi_change',
        'couple_title': '后羿 × 嫦娥',
        'relationship': '月宫神话官配CP · 如梦令情人节情侣皮肤',
        'variants': [
            (('后羿', '如梦令'), ('嫦娥', '如梦令'), '如梦令（情人节限定情侣皮肤）'),
            (('后羿', '半神之弓'), ('嫦娥', '寒月公主'), '半神之弓 × 寒月公主（官配原画）'),
        ],
    },
    {
        'couple_key': 'liubei_sunshangxiang',
        'couple_title': '刘备 × 孙尚香',
        'relationship': '蜀汉官配夫妻 · 时之恋人520情侣皮肤',
        'variants': [
            (('刘备', '时之恋人'), ('孙尚香', '时之恋人'), '时之恋人（520情侣皮肤）'),
            (('刘备', '仁德义枪'), ('孙尚香', '千金重弩'), '仁德义枪 × 千金重弩（官配原画）'),
        ],
    },
    {
        'couple_key': 'xiangyu_yuji',
        'couple_title': '项羽 × 虞姬',
        'relationship': '楚汉官配CP · 无限倾心 / 霸王别姬情侣皮肤',
        'variants': [
            (('项羽', '无限倾心'), ('虞姬', '无限倾心'), '无限倾心（情人节情侣皮肤）'),
            (('项羽', '霸王别姬'), ('虞姬', '霸王别姬'), '霸王别姬（经典情侣皮肤）'),
            (('项羽', '霸王'), ('虞姬', '森之风灵'), '霸王 × 森之风灵（官配原画）'),
        ],
    },
    {
        'couple_key': 'lanlingwang_huamulan',
        'couple_title': '兰陵王 × 花木兰',
        'relationship': '双兰CP · 默契交锋情人节情侣皮肤',
        'variants': [
            (('兰陵王', '默契交锋'), ('花木兰', '默契交锋'), '默契交锋（情人节情侣皮肤）'),
            (('兰陵王', '暗隐猎兽者'), ('花木兰', '水晶猎龙者'), '暗隐猎兽者 × 水晶猎龙者'),
        ],
    },
    {
        'couple_key': 'lvbu_diaochan',
        'couple_title': '吕布 × 貂蝉',
        'relationship': '经典官配CP · 曦玄引 / 圣诞情侣皮肤',
        'variants': [
            (('吕布', '曦玄引'), ('貂蝉', '曦玄引'), '曦玄引（情人节情侣皮肤）'),
            (('吕布', '圣诞狂欢'), ('貂蝉', '圣诞恋歌'), '圣诞狂欢 × 圣诞恋歌（情侣皮肤）'),
        ],
    },
    {
        'couple_key': 'yase_anqila',
        'couple_title': '亚瑟 × 安琪拉',
        'relationship': '追逃游戏 / 心灵战警×心灵骇客官方情侣皮肤',
        'variants': [
            (('亚瑟', '追逃游戏'), ('安琪拉', '追逃游戏'), '追逃游戏（520情侣皮肤）'),
            (('亚瑟', '心灵战警'), ('安琪拉', '心灵骇客'), '心灵战警 × 心灵骇客（情侣皮肤）'),
        ],
    },
]


def is_allowed_public_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in ('https', 'http') or parsed.username or parsed.password or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    return any(host == d or host.endswith('.' + d) for d in ALLOWED_DOMAINS)


def normalize_Https(url: str) -> str:
    url = url.strip()
    if url.startswith('http://'):
        url = 'https://' + url[len('http://'):]
    return url


def ishow_fullsize_url(raw_encoded_url: str) -> str:
    decoded = urllib.parse.unquote(raw_encoded_url or '').strip()
    if not decoded:
        return ''
    decoded = normalize_Https(decoded)
    return re.sub(r'/200$', '/0', decoded)


def norm_token(text: str) -> str:
    cleaned = re.sub(r'[\s\-—－·•:：_]+', '', (text or '').strip())
    return cleaned


def matches_hero_skin(prod_name: str, hero: str, skin: str) -> int:
    """Return match score (2 = exact hero+skin, 1 = exact skin with hero substring, 0 = no match)."""
    p = norm_token(prod_name)
    h = norm_token(hero)
    s = norm_token(skin)
    if p == h + s or p == s + h:
        return 3
    if h in p and s in p:
        return 2
    if p == s and len(s) >= 3:
        return 1
    return 0


def fetch_bytes(url: str, cap: int) -> bytes:
    if not is_allowed_public_url(url):
        raise ValueError(f'Disallowed domain in URL: {url}')
    req = urllib.request.Request(
        url,
        headers={
            'User-Agent': 'CraftAnything-dev',
            'Referer': GALLERY_PAGE_URL,
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read(cap + 1)
    if len(data) > cap:
        raise ValueError('Response exceeded byte cap')
    return data


def decode_image(data: bytes) -> dict:
    with Image.open(io.BytesIO(data)) as im:
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        width, height = im.size
        fmt = (im.format or '').lower()
    if min(width, height) < 500 or fmt not in ('jpeg', 'png', 'webp'):
        raise ValueError(f'Unexpected image size/format: {width}x{height} {fmt}')
    return {
        'width': width,
        'height': height,
        'format': fmt,
        'bytes': len(data),
        'md5': hashlib.md5(data).hexdigest(),
        'sha256': hashlib.sha256(data).hexdigest(),
    }


def perceptual_distance(bytes_a: bytes, bytes_b: bytes) -> float:
    """Mean channel abs difference on 64x64 RGB; rejects duplicate shared splashes."""
    with Image.open(io.BytesIO(bytes_a)) as ia, Image.open(io.BytesIO(bytes_b)) as ib:
        ta = ia.convert('RGB').resize((64, 64), Image.Resampling.BILINEAR)
        tb = ib.convert('RGB').resize((64, 64), Image.Resampling.BILINEAR)
        diff = ImageChops.difference(ta, tb)
        stat = ImageStat.Stat(diff)
        return sum(stat.mean) / 3.0


def fetch_worklist_catalog() -> list[dict]:
    first_raw = fetch_bytes(WORKLIST_API_TMPL.format(page=0), JSON_CAP)
    first_json = json.loads(first_raw.decode('utf-8', errors='replace'))
    total_pages = min(int(first_json.get('iTotalPages', 1)), MAX_PAGES)
    entries = list(first_json.get('List') or [])

    def load_page(p: int) -> list[dict]:
        raw = fetch_bytes(WORKLIST_API_TMPL.format(page=p), JSON_CAP)
        obj = json.loads(raw.decode('utf-8', errors='replace'))
        return list(obj.get('List') or [])

    if total_pages > 1:
        with ThreadPoolExecutor(max_workers=8) as pool:
            for items in pool.map(load_page, range(1, total_pages)):
                entries.extend(items)

    catalog = []
    for item in entries:
        prod_name = urllib.parse.unquote(item.get('sProdName', '')).strip()
        prod_id = str(item.get('iProdId', '')).strip()
        slot_urls = []
        # Prefer 1920x1080 / 1920x1200 / 2K slots (6, 7, 5, 8, 4) over smaller ones; never slot 1 (215x120 thumb)
        for slot in (6, 7, 5, 8, 4, 3, 2):
            u = ishow_fullsize_url(item.get(f'sProdImgNo_{slot}', ''))
            if u and is_allowed_public_url(u) and u not in slot_urls:
                slot_urls.append(u)
        if prod_name and slot_urls:
            catalog.append({
                'prod_id': prod_id,
                'prod_name': prod_name,
                'dt': urllib.parse.unquote(item.get('dtInputDT', '')).strip(),
                'candidate_urls': slot_urls,
                'origin': 'wallpaper_shtml_ishow',
            })
    return catalog


def fetch_herolist_fallback() -> dict[tuple[str, str], str]:
    raw = fetch_bytes(HEROLIST_URL, JSON_CAP)
    heroes = json.loads(raw.decode('utf-8-sig', errors='replace'))
    mapping: dict[tuple[str, str], str] = {}
    for h in heroes:
        cname = (h.get('cname') or '').strip()
        ename = h.get('ename')
        skins = [s.strip() for s in (h.get('skin_name') or '').split('|') if s.strip()]
        if not cname or not ename:
            continue
        for idx, sname in enumerate(skins, start=1):
            mapping[(norm_token(cname), norm_token(sname))] = BIGSKIN_TMPL.format(ename=ename, idx=idx)
    return mapping


def download_best_candidate(
    hero: str,
    skin: str,
    catalog: list[dict],
    herolist_map: dict[tuple[str, str], str],
) -> tuple[bytes, dict, dict] | None:
    scored = []
    for entry in catalog:
        sc = matches_hero_skin(entry['prod_name'], hero, skin)
        if sc > 0:
            scored.append((sc, entry))
    scored.sort(key=lambda x: x[0], reverse=True)

    for _, entry in scored:
        best_landscape = None
        best_any = None
        for url in entry['candidate_urls'][:4]:
            try:
                data = fetch_bytes(url, IMAGE_CAP)
                meta = decode_image(data)
            except (OSError, ValueError):
                continue
            item = (meta['width'] * meta['height'], data, meta, url)
            if meta['width'] >= meta['height'] and meta['width'] >= 1600:
                if best_landscape is None or item[0] > best_landscape[0]:
                    best_landscape = item
                # 1920x1080 or 1920x1200 found immediately -> no need to probe more slots
                if meta['width'] >= 1920:
                    break
            if best_any is None or item[0] > best_any[0]:
                best_any = item
        chosen = best_landscape or best_any
        if chosen is not None:
            _, data, meta, url = chosen
            return data, meta, {
                'prod_id': entry['prod_id'],
                'prod_name': entry['prod_name'],
                'origin': entry['origin'],
                'source_url': url,
            }

    # Secondary official pvp.qq.com CDN fallback via herolist.json
    fb_url = herolist_map.get((norm_token(hero), norm_token(skin)))
    if fb_url:
        try:
            data = fetch_bytes(fb_url, IMAGE_CAP)
            meta = decode_image(data)
            return data, meta, {
                'prod_id': f'herolist_{norm_token(hero)}_{norm_token(skin)}',
                'prod_name': f'{hero}-{skin}',
                'origin': 'pvp_herolist_bigskin',
                'source_url': fb_url,
            }
        except (OSError, ValueError):
            return None
    return None


def main() -> None:
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('Public official wallpaper download is allowed only on GitHub Actions')

    catalog = fetch_worklist_catalog()
    herolist_map = fetch_herolist_fallback()
    print(f'Loaded {len(catalog)} entries from wallpaper.shtml workList_inc.cgi and {len(herolist_map)} skin entries from herolist.json', flush=True)

    selected_pairs = []
    used_hashes: set[str] = set()
    total_bytes = 0

    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for couple in COUPLE_ROSTER:
            if len(selected_pairs) >= 10:
                break
            chosen_variant = None
            for (hero_a, skin_a), (hero_b, skin_b), theme_label in couple['variants']:
                res_a = download_best_candidate(hero_a, skin_a, catalog, herolist_map)
                if res_a is None:
                    continue
                res_b = download_best_candidate(hero_b, skin_b, catalog, herolist_map)
                if res_b is None:
                    continue
                data_a, meta_a, src_a = res_a
                data_b, meta_b, src_b = res_b
                if meta_a['sha256'] == meta_b['sha256']:
                    print(f'Skipping {hero_a}-{skin_a} / {hero_b}-{skin_b}: identical shared splash', flush=True)
                    continue
                if src_a['prod_id'] == src_b['prod_id']:
                    continue
                if meta_a['sha256'] in used_hashes or meta_b['sha256'] in used_hashes:
                    continue
                pdiff = perceptual_distance(data_a, data_b)
                if pdiff < 28.0:
                    print(f'Skipping {hero_a}-{skin_a} / {hero_b}-{skin_b}: near-identical splash (diff={pdiff:.2f})', flush=True)
                    continue
                chosen_variant = (
                    (hero_a, skin_a, data_a, meta_a, src_a),
                    (hero_b, skin_b, data_b, meta_b, src_b),
                    theme_label,
                    round(pdiff, 2),
                )
                break

            if chosen_variant is None:
                print(f'Could not find 2 distinct solo/individual wallpapers for {couple["couple_title"]}', flush=True)
                continue

            part_a, part_b, theme_label, pdiff = chosen_variant
            pair_idx = len(selected_pairs) + 1
            pair_entry = {
                'pair_index': pair_idx,
                'couple_key': couple['couple_key'],
                'couple_title': couple['couple_title'],
                'relationship': couple['relationship'],
                'theme_label': theme_label,
                'perceptual_rgb_distance': pdiff,
                'partners': [],
            }
            for suffix, (hero, skin, data, meta, src) in (('a', part_a), ('b', part_b)):
                ext = 'jpg' if meta['format'] == 'jpeg' else meta['format']
                fname = f'{pair_idx:02d}{suffix}.{ext}'
                total_bytes += len(data)
                if total_bytes > TOTAL_CAP:
                    raise ValueError('Total downloaded source wallpapers exceed 65 MiB cap')
                used_hashes.add(meta['sha256'])
                (stage / fname).write_bytes(data)
                partner_record = {
                    'slot': suffix,
                    'hero': hero,
                    'skin': skin,
                    'official_prod_name': src['prod_name'],
                    'official_prod_id': src['prod_id'],
                    'origin': src['origin'],
                    'file': f'source/{fname}',
                    'source_url': src['source_url'],
                    **meta,
                }
                pair_entry['partners'].append(partner_record)
                print(f'[{pair_idx:02d}{suffix}] {hero}-{skin} ({src["prod_name"]}): {meta["width"]}x{meta["height"]} {meta["bytes"]}B ({src["origin"]})', flush=True)

            selected_pairs.append(pair_entry)

        if len(selected_pairs) != 10:
            raise RuntimeError(f'Expected 10 verified couple pairs (20 wallpapers), got {len(selected_pairs)}')
        if selected_pairs[0]['couple_key'] != 'shaosiyuan_dasiming':
            raise RuntimeError('First couple pair must be 少司缘 × 大司命 per user specification')

        dest = ROOT / 'source'
        dest.mkdir(parents=True, exist_ok=True)
        for staged_file in sorted(stage.iterdir()):
            (dest / staged_file.name).write_bytes(staged_file.read_bytes())

    manifest = {
        'schema_version': 1,
        'gallery_url': GALLERY_PAGE_URL,
        'worklist_api': 'https://apps.game.qq.com/cgi-bin/ams/module/ishow/V1.0/query/workList_inc.cgi (iActId=2735, iFlowId=267733)',
        'status': 'downloaded_verified_20_individual_wallpapers',
        'run_id': os.environ.get('GITHUB_RUN_ID'),
        'branch': os.environ.get('GITHUB_REF_NAME'),
        'couple_count': len(selected_pairs),
        'individual_wallpaper_count': sum(len(p['partners']) for p in selected_pairs),
        'total_bytes': total_bytes,
        'couples': selected_pairs,
    }
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / 'source-manifest.json').write_bytes(
        (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    )
    (ROOT / 'download-status.json').write_bytes(
        (json.dumps({
            'status': 'downloaded_verified_20_individual_wallpapers',
            'run_id': os.environ.get('GITHUB_RUN_ID'),
            'branch': os.environ.get('GITHUB_REF_NAME'),
            'couple_count': len(selected_pairs),
            'individual_wallpaper_count': 20,
            'total_bytes': total_bytes,
        }, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    )


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        if os.environ.get('GITHUB_ACTIONS') == 'true':
            ROOT.mkdir(parents=True, exist_ok=True)
            (ROOT / 'download-status.json').write_bytes(
                (json.dumps({
                    'status': 'blocked_source_download',
                    'error_type': type(exc).__name__,
                    'error': str(exc),
                    'run_id': os.environ.get('GITHUB_RUN_ID'),
                }, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
            )
        raise
