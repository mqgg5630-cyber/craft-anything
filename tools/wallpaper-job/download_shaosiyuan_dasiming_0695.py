"""Actions-only official skin & Xiaohongshu reference downloader for 少司缘 × 大司命 (10-wallpaper suite).

1. Queries https://pvp.qq.com/web201605/js/herolist.json + gtimg hero-info bigskin splashes
   AND https://pvp.qq.com/web201605/wallpaper.shtml (workList_inc.cgi) to download all
   official hero & skin wallpapers for 少司缘 (ename=577) and 大司命 (ename=517), including
   base skins, pretty skins (灵卦秘语, 巫礼祀神, 死亡执政官, 意贯长戈, etc.), and their
   couple skins (涂山红红 × 东方月初), into source/pvp/.
2. Downloads verified public reference scene/pose images across all 5 Xiaohongshu links
   into source/xhs/ using public initial-state refresh + seed URL fallback without
   cookies, credentials, or forged tokens.
"""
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

from PIL import Image

ROOT = Path('deliveries/shaosiyuan-dasiming-mobile-10')
GALLERY_URL = 'https://pvp.qq.com/web201605/wallpaper.shtml'
HEROLIST_URL = 'https://pvp.qq.com/web201605/js/herolist.json'
WORKLIST_API = 'https://apps.game.qq.com/cgi-bin/ams/module/ishow/V1.0/query/workList_inc.cgi'

ALLOWED_PVP_DOMAINS = ('qq.com', 'qpic.cn', 'gtimg.cn')
ALLOWED_XHS_DOMAINS = ('rednotecdn.com', 'xhscdn.com', 'xiaohongshu.com', 'rednote.com', 'xhslink.cn')

MAX_SINGLE_BYTES = 12 * 1024 * 1024
MAX_TOTAL_BYTES = 45 * 1024 * 1024
PAGE_CAP = 8 * 1024 * 1024

PVP_KEYWORDS = (
    '少司缘', '涂山红红', '灵卦秘语', '巫礼祀神', '聆愿之祝',
    '大司命', '东方月初', '肃归之戈', '暗都幽影', '死亡执政官', '意贯长戈',
)


def is_allowed_domain(url: str, domains: tuple[str, ...]) -> bool:
    p = urlparse(url)
    if p.scheme != 'https' or p.username or p.password or not p.hostname:
        return False
    host = p.hostname.lower()
    return any(host == d or host.endswith('.' + d) for d in domains)


def http_get(url: str, referer: str, allowed_domains: tuple[str, ...], cap: int = MAX_SINGLE_BYTES) -> bytes:
    if not is_allowed_domain(url, allowed_domains):
        raise ValueError(f'Disallowed URL: {url}')
    req = urllib.request.Request(
        url,
        headers={'User-Agent': 'Mozilla/5.0 CraftAnything/1.0', 'Referer': referer},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read(cap + 1)
    if len(data) > cap:
        raise ValueError(f'Payload exceeds cap for {url}')
    return data


def decode_image(data: bytes, min_side: int = 300) -> dict:
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        width, height = im.size
        fmt = (im.format or '').lower()
    if min(width, height) < min_side or fmt not in ('jpeg', 'png', 'webp'):
        raise ValueError(f'Invalid image decoded: {width}x{height} {fmt}')
    return {
        'width': width,
        'height': height,
        'format': fmt,
        'bytes': len(data),
        'md5': hashlib.md5(data).hexdigest(),
        'sha256': hashlib.sha256(data).hexdigest(),
    }


def ishow_fullsize_url(raw_encoded: str) -> str:
    decoded = urllib.parse.unquote(raw_encoded or '').strip()
    if decoded.startswith('http://'):
        decoded = 'https://' + decoded[len('http://'):]
    if decoded.endswith('/200'):
        decoded = decoded[:-4] + '/0'
    return decoded


def slugify_skin(index: int, hero_tag: str) -> str:
    return f'{hero_tag}_{index:02d}'


def try_xhs_public_refresh(share_url: str, note_id: str) -> list[list[str]] | None:
    try:
        req = urllib.request.Request(
            share_url,
            headers={'User-Agent': 'CraftAnything-dev', 'Referer': 'https://www.xiaohongshu.com/'},
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw = resp.read(PAGE_CAP + 1)
        if len(raw) > PAGE_CAP:
            return None
        html = raw.decode('utf-8', errors='replace')
        match = re.search(r'window\.__INITIAL_STATE__\s*=\s*(.*?)</script>', html, re.S)
        if not match:
            return None
        state = json.loads(re.sub(r'\bundefined\b', 'null', match.group(1).strip().rstrip(';')))
        details = state.get('note', {}).get('noteDetailMap', {})
        for entry in details.values():
            note = entry.get('note', {})
            if note.get('noteId') != note_id:
                continue
            image_list = note.get('imageList') or []
            grouped = []
            for item in image_list:
                cands = [item.get('urlDefault', '')] + [
                    info.get('url', '') for info in (item.get('infoList') or [])
                ]
                cleaned = [
                    ('https://' + u[7:] if u.startswith('http://') else u)
                    for u in cands
                    if u
                ]
                cleaned = list(dict.fromkeys(u for u in cleaned if is_allowed_domain(u, ALLOWED_XHS_DOMAINS)))
                if cleaned:
                    grouped.append(cleaned)
            if grouped:
                return grouped
        return None
    except (OSError, ValueError, json.JSONDecodeError):
        return None


def collect_pvp_sources(stage_pvp: Path) -> tuple[list[dict], int]:
    records = []
    seen_sha: set[str] = set()
    total_bytes = 0

    herolist_raw = http_get(HEROLIST_URL, GALLERY_URL, ALLOWED_PVP_DOMAINS)
    herolist = json.loads(herolist_raw.decode('utf-8-sig'))
    by_ename = {int(h['ename']): h for h in herolist if 'ename' in h}

    # 1. Download official gtimg bigskin splashes for 少司缘 (577) & 大司命 (517), probing up to index 8
    for ename, tag, fallback_hero in ((577, 'shaosiyuan', '少司缘'), (517, 'dasiming', '大司命')):
        hinfo = by_ename.get(ename, {})
        hero_name = hinfo.get('cname', fallback_hero)
        skin_names = [s.strip() for s in (hinfo.get('skin_name') or '').split('|') if s.strip()]
        for skin_idx in range(1, max(len(skin_names), 6) + 3):
            url = f'https://game.gtimg.cn/images/yxzj/img201606/skin/hero-info/{ename}/{ename}-bigskin-{skin_idx}.jpg'
            try:
                data = http_get(url, GALLERY_URL, ALLOWED_PVP_DOMAINS)
                meta = decode_image(data, min_side=500)
            except (OSError, ValueError):
                continue
            if meta['sha256'] in seen_sha:
                continue
            seen_sha.add(meta['sha256'])
            total_bytes += len(data)
            skin_label = skin_names[skin_idx - 1] if skin_idx <= len(skin_names) else f'{hero_name}-皮肤{skin_idx}'
            ext = 'jpg' if meta['format'] == 'jpeg' else meta['format']
            fname = f'{slugify_skin(skin_idx, tag)}.{ext}'
            (stage_pvp / fname).write_bytes(data)
            records.append({
                'file': f'source/pvp/{fname}',
                'hero': hero_name,
                'ename': ename,
                'skin_index': skin_idx,
                'skin_name': skin_label,
                'origin': 'gtimg_hero_bigskin',
                'source_url': url,
                **meta,
            })
            print(f'[PVP bigskin] {fname}: {hero_name}-{skin_label} {meta["width"]}x{meta["height"]}', flush=True)

    # 2. Scan wallpaper.shtml workList_inc.cgi pages for any additional official wallpapers (including 涂山红红/东方月初/巫礼祀神/意贯长戈)
    page = 0
    total_pages = 1
    wp_counter = 0
    while page < total_pages and page < 60:
        params = urllib.parse.urlencode({
            'activityId': '2735',
            'sVerifyCode': 'ABCD',
            'sDataType': 'JSON',
            'iListNum': '20',
            'totalpage': '0',
            'page': str(page),
            'iOrder': '0',
            'iSortNumClose': '1',
            'iAMSActivityId': '51991',
            '_everyRead': 'true',
            'iTypeId': '2',
            'iFlowId': '267733',
            'iActId': '2735',
            'iModuleId': '2735',
        })
        payload = json.loads(http_get(f'{WORKLIST_API}?{params}', GALLERY_URL, ALLOWED_PVP_DOMAINS).decode('utf-8', errors='replace'))
        if page == 0:
            total_pages = int(payload.get('iTotalPages') or 1)
        for raw in payload.get('List') or []:
            prod_name = urllib.parse.unquote(raw.get('sProdName', '')).strip()
            if not any(k in prod_name for k in PVP_KEYWORDS):
                continue
            for slot in ('sProdImgNo_6', 'sProdImgNo_4', 'sProdImgNo_3', 'sProdImgNo_2', 'sProdImgNo_7', 'sProdImgNo_8'):
                u = ishow_fullsize_url(raw.get(slot, ''))
                if not u or not is_allowed_domain(u, ALLOWED_PVP_DOMAINS):
                    continue
                try:
                    data = http_get(u, GALLERY_URL, ALLOWED_PVP_DOMAINS)
                    meta = decode_image(data, min_side=600)
                    if meta['width'] >= meta['height']:
                        if meta['sha256'] not in seen_sha:
                            seen_sha.add(meta['sha256'])
                            wp_counter += 1
                            total_bytes += len(data)
                            ext = 'jpg' if meta['format'] == 'jpeg' else meta['format']
                            fname = f'wp_{wp_counter:02d}.{ext}'
                            (stage_pvp / fname).write_bytes(data)
                            records.append({
                                'file': f'source/pvp/{fname}',
                                'hero': '少司缘/大司命',
                                'skin_name': prod_name,
                                'official_prod_id': str(raw.get('iProdId', '')),
                                'origin': 'wallpaper_shtml_ishow',
                                'source_url': u,
                                **meta,
                            })
                            print(f'[PVP ishow] {fname}: {prod_name} {meta["width"]}x{meta["height"]}', flush=True)
                        break
                except (OSError, ValueError):
                    continue
        page += 1

    if len(records) < 6:
        raise RuntimeError(f'Too few official PVP skin wallpapers fetched ({len(records)})')
    return records, total_bytes


def collect_xhs_references(seed_notes: list[dict], stage_xhs: Path) -> tuple[list[dict], int]:
    note_manifests = []
    seen_sha: set[str] = set()
    total_bytes = 0

    for note in seed_notes:
        code = note['code']
        share_url = note['share_url']
        note_id = note['note_id']
        max_items = int(note.get('max_download_items', 6))
        seed_urls = note['carousel_urls']

        refreshed = try_xhs_public_refresh(share_url, note_id)
        if refreshed and len(refreshed) == len(seed_urls):
            groups = [list(dict.fromkeys(g + [su])) for g, su in zip(refreshed, seed_urls)]
            refresh_mode = 'refreshed_from_public_initial_state'
        else:
            groups = [[su] for su in seed_urls]
            refresh_mode = 'seed_public_cdn_urls'

        downloaded_items = []
        for idx, candidates in enumerate(groups[:max_items], start=1):
            chosen = None
            for u in candidates:
                try:
                    data = http_get(u, 'https://www.xiaohongshu.com/', ALLOWED_XHS_DOMAINS)
                    meta = decode_image(data, min_side=300)
                    chosen = (data, meta, u)
                    break
                except (OSError, ValueError):
                    continue
            if chosen is None:
                continue
            data, meta, chosen_url = chosen
            if meta['sha256'] in seen_sha:
                continue
            seen_sha.add(meta['sha256'])
            total_bytes += len(data)
            ext = 'jpg' if meta['format'] == 'jpeg' else meta['format']
            fname = f'{code}_{len(downloaded_items) + 1:02d}.{ext}'
            (stage_xhs / fname).write_bytes(data)
            downloaded_items.append({
                'index_in_note': idx,
                'file': f'source/xhs/{fname}',
                'source_url': chosen_url,
                'source_quality': 'public_web_cdn_display_image',
                **meta,
            })
            print(f'[XHS {code}] {fname}: {meta["width"]}x{meta["height"]} {meta["format"]}', flush=True)

        if not downloaded_items:
            raise RuntimeError(f'Zero images downloaded for XHS note {code} ({share_url})')

        note_manifests.append({
            'note_index': note['note_index'],
            'code': code,
            'share_url': share_url,
            'note_id': note_id,
            'author': note['author'],
            'title': note['title'],
            'copywriting': note['copywriting'],
            'total_carousel_count_in_note': len(seed_urls),
            'downloaded_reference_count': len(downloaded_items),
            'refresh_mode': refresh_mode,
            'files': downloaded_items,
        })

    return note_manifests, total_bytes


def main() -> None:
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('Public network download is allowed only on GitHub Actions')

    seed = json.loads((ROOT / 'source-seed.json').read_text(encoding='utf-8'))
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        stage_pvp = stage / 'pvp'
        stage_xhs = stage / 'xhs'
        stage_pvp.mkdir(parents=True)
        stage_xhs.mkdir(parents=True)

        pvp_records, pvp_bytes = collect_pvp_sources(stage_pvp)
        xhs_notes, xhs_bytes = collect_xhs_references(seed['xhs_reference_notes'], stage_xhs)
        if pvp_bytes + xhs_bytes > MAX_TOTAL_BYTES:
            raise ValueError('Combined source bytes exceed safety cap')

        dest_pvp = ROOT / 'source/pvp'
        dest_xhs = ROOT / 'source/xhs'
        dest_pvp.mkdir(parents=True, exist_ok=True)
        dest_xhs.mkdir(parents=True, exist_ok=True)

        for f in stage_pvp.iterdir():
            (dest_pvp / f.name).write_bytes(f.read_bytes())
        for f in stage_xhs.iterdir():
            (dest_xhs / f.name).write_bytes(f.read_bytes())

    xhs_total_files = sum(n['downloaded_reference_count'] for n in xhs_notes)
    manifest = {
        'schema_version': 1,
        'status': 'downloaded_verified_pvp_skins_and_5_xhs_notes',
        'run_id': os.environ.get('GITHUB_RUN_ID', 'actions'),
        'branch': os.environ.get('GITHUB_REF_NAME', 'arena/069516c5-craft-anything'),
        'pvp_gallery_url': GALLERY_URL,
        'pvp_skin_file_count': len(pvp_records),
        'xhs_note_count': len(xhs_notes),
        'xhs_reference_file_count': xhs_total_files,
        'total_bytes': pvp_bytes + xhs_bytes,
        'pvp_sources': pvp_records,
        'xhs_reference_notes': xhs_notes,
    }
    (ROOT / 'source-manifest.json').write_bytes(
        (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    )
    print(f'SUCCESS: {len(pvp_records)} PVP skin sources + {xhs_total_files} XHS scene references.', flush=True)


if __name__ == '__main__':
    main()
