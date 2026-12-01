"""Actions-only downloader for official Honor of Kings couple wallpapers from pvp.qq.com.

Queries the official wallpaper.shtml JSON feed (apps.game.qq.com workList_inc.cgi)
and hero skin metadata (pvp.qq.com herolist.json), downloads verified separate solo
official HD wallpapers for 10 canonical couple / couple-skin pairs (20 files total),
and enforces full image decode, host allowlisting, and distinct-artwork verification.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import unquote, urlencode, urlparse
import urllib.request

from PIL import Image

ROOT = Path('deliveries/hok-couples-mobile-10')
ALLOWED_HOSTS = frozenset({
    'pvp.qq.com',
    'apps.game.qq.com',
    'shp.qpic.cn',
    'game.gtimg.cn',
})
ISHOW_ENDPOINT = 'https://apps.game.qq.com/cgi-bin/ams/module/ishow/V1.0/query/workList_inc.cgi'
HEROLIST_URL = 'https://pvp.qq.com/web201605/js/herolist.json'
MAX_SINGLE_BYTES = 12 * 1024 * 1024
MAX_TOTAL_BYTES = 85 * 1024 * 1024
MIN_DISTINCT_MAD = 8.0


def normalize_https_url(raw_url: str) -> str:
    url = raw_url.strip()
    if url.startswith('//'):
        url = 'https:' + url
    elif url.startswith('http://'):
        parsed_http = urlparse(url)
        if parsed_http.hostname in ALLOWED_HOSTS:
            url = 'https://' + url[len('http://'):]
    parsed = urlparse(url)
    if (
        parsed.scheme != 'https'
        or parsed.hostname not in ALLOWED_HOSTS
        or parsed.username
        or parsed.password
    ):
        raise ValueError(f'Disallowed URL host or scheme: {parsed.scheme}://{parsed.hostname}')
    return url


def http_get_bytes(url: str, max_bytes: int = MAX_SINGLE_BYTES) -> bytes:
    safe_url = normalize_https_url(url)
    req = urllib.request.Request(
        safe_url,
        headers={
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) CraftAnything-HoKWallpaper/1.0',
            'Referer': 'https://pvp.qq.com/web201605/wallpaper.shtml',
        },
    )
    with urllib.request.urlopen(req, timeout=35) as resp:
        data = resp.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f'Response exceeds {max_bytes} byte cap')
    return data


def parse_ishow_payload(text: str) -> dict:
    stripped = text.strip()
    if not stripped.startswith('{'):
        left = stripped.find('(')
        right = stripped.rfind(')')
        if left == -1 or right == -1 or right <= left:
            raise ValueError('Malformed JSONP response from workList_inc.cgi')
        stripped = stripped[left + 1:right]
    return json.loads(stripped)


def normalize_token(text: str) -> str:
    cleaned = re.sub(r'[\s\-—_·•●:：()（）]+', '', text or '')
    if cleaned.endswith('壁纸'):
        cleaned = cleaned[:-2]
    return cleaned


def hd_ishow_image_url(encoded_url: str) -> str:
    decoded = unquote(encoded_url or '').strip()
    if not decoded:
        return ''
    if decoded.endswith('/200'):
        decoded = decoded[:-4] + '/0'
    return normalize_https_url(decoded)


def extract_ishow_entry(raw_item: dict) -> dict:
    prod_name = unquote(raw_item.get('sProdName', '')).strip()
    urls = {}
    for slot in ('sProdImgNo_6', 'sProdImgNo_7', 'sProdImgNo_8', 'sProdImgNo_5'):
        raw_slot = raw_item.get(slot, '')
        if raw_slot:
            try:
                candidate = hd_ishow_image_url(raw_slot)
                if candidate:
                    urls[slot] = candidate
            except ValueError:
                continue
    return {
        'prod_id': str(raw_item.get('iProdId', '')),
        'prod_name': prod_name,
        'norm_name': normalize_token(prod_name),
        'input_dt': unquote(raw_item.get('dtInputDT', '')).strip(),
        'urls': urls,
    }


def _fetch_ishow_page(page: int, fetch_bytes_fn=http_get_bytes) -> dict:
    query = urlencode({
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
    raw = fetch_bytes_fn(f'{ISHOW_ENDPOINT}?{query}', max_bytes=2 * 1024 * 1024)
    return parse_ishow_payload(raw.decode('utf-8', errors='replace'))


def fetch_ishow_catalog(fetch_bytes_fn=http_get_bytes) -> list[dict]:
    first_payload = _fetch_ishow_page(0, fetch_bytes_fn=fetch_bytes_fn)
    total_pages = min(80, max(1, int(first_payload.get('iTotalPages', 1))))
    payloads = [first_payload]
    if total_pages > 1:
        with ThreadPoolExecutor(max_workers=8) as pool:
            rest = list(pool.map(lambda p: _fetch_ishow_page(p, fetch_bytes_fn=fetch_bytes_fn), range(1, total_pages)))
        payloads.extend(rest)

    catalog = []
    seen_ids = set()
    for payload in payloads:
        for item in payload.get('List', []):
            parsed = extract_ishow_entry(item)
            key = (parsed['prod_id'], parsed['prod_name'])
            if parsed['prod_name'] and parsed['urls'] and key not in seen_ids:
                seen_ids.add(key)
                catalog.append(parsed)
    return catalog


def match_ishow_entry(catalog: list[dict], hero_cname: str, skin_name: str) -> dict | None:
    norm_hero = normalize_token(hero_cname)
    norm_skin = normalize_token(skin_name)
    tier1 = [
        entry for entry in catalog
        if norm_hero in entry['norm_name'] and norm_skin in entry['norm_name']
    ]
    if tier1:
        exact_pair = [
            entry for entry in tier1
            if entry['norm_name'] in (norm_hero + norm_skin, norm_skin + norm_hero)
        ]
        return exact_pair[0] if exact_pair else tier1[0]
    if len(norm_skin) >= 2:
        tier2 = [entry for entry in catalog if entry['norm_name'] == norm_skin]
        if len(tier2) == 1:
            return tier2[0]
    return None


def resolve_bigskin_url(herolist: list[dict], ename: int, skin_name: str, fetch_bytes_fn=http_get_bytes) -> str | None:
    norm_skin = normalize_token(skin_name)
    for hero in herolist:
        if int(hero.get('ename', -1)) == int(ename):
            skins = [s.strip() for s in str(hero.get('skin_name', '')).split('|') if s.strip()]
            for idx, sname in enumerate(skins, 1):
                if normalize_token(sname) == norm_skin:
                    return f'https://game.gtimg.cn/images/yxzj/img201606/skin/hero-info/{ename}/{ename}-bigskin-{idx}.jpg'
    detail_url = f'https://pvp.qq.com/web201605/herodetail/{ename}.shtml'
    try:
        html = fetch_bytes_fn(detail_url, max_bytes=2 * 1024 * 1024).decode('gbk', errors='ignore')
        match = re.search(r'data-imgname="([^"]+)"', html)
        if match:
            parts = [p.split('&')[0].strip() for p in match.group(1).split('|')]
            for idx, sname in enumerate(parts, 1):
                if normalize_token(sname) == norm_skin:
                    return f'https://game.gtimg.cn/images/yxzj/img201606/skin/hero-info/{ename}/{ename}-bigskin-{idx}.jpg'
    except Exception:
        return None
    return None


def decode_and_fingerprint(data: bytes) -> tuple[dict, list[int]]:
    with Image.open(io.BytesIO(data)) as img:
        img.verify()
    with Image.open(io.BytesIO(data)) as img:
        img.load()
        width, height = img.size
        fmt = (img.format or '').lower()
        thumb = img.convert('L').resize((32, 32), Image.Resampling.BILINEAR)
        signature = list(thumb.tobytes())
    if fmt not in ('jpeg', 'png', 'webp'):
        raise ValueError(f'Unsupported image format: {fmt}')
    if width < 1000 or height < 500:
        raise ValueError(f'Wallpaper resolution too small: {width}x{height}')
    ext = 'jpg' if fmt == 'jpeg' else fmt
    meta = {
        'width': width,
        'height': height,
        'format': fmt,
        'ext': ext,
        'bytes': len(data),
        'md5': hashlib.md5(data).hexdigest(),
        'sha256': hashlib.sha256(data).hexdigest(),
    }
    return meta, signature


def compute_signature_mad(sig_a: list[int], sig_b: list[int]) -> float:
    if len(sig_a) != len(sig_b) or not sig_a:
        raise ValueError('Signature length mismatch')
    return sum(abs(a - b) for a, b in zip(sig_a, sig_b)) / len(sig_a)


def download_partner_wallpaper(
    partner: dict,
    catalog: list[dict],
    herolist: list[dict],
    prefer_channel: str = 'ishow',
    fetch_bytes_fn=http_get_bytes,
) -> tuple[bytes, dict, list[int]]:
    cname = partner['cname']
    skin = partner['skin']
    ename = int(partner['ename'])

    attempts = []
    ishow_entry = match_ishow_entry(catalog, cname, skin)
    if ishow_entry:
        for slot in ('sProdImgNo_6', 'sProdImgNo_7', 'sProdImgNo_8', 'sProdImgNo_5'):
            if slot in ishow_entry['urls']:
                attempts.append((
                    'wallpaper.shtml:workList_inc.cgi',
                    ishow_entry['urls'][slot],
                    slot,
                    ishow_entry,
                ))
    bigskin_url = resolve_bigskin_url(herolist, ename, skin, fetch_bytes_fn=fetch_bytes_fn)
    if bigskin_url:
        attempts.append((
            'pvp.qq.com:herodetail_bigskin',
            bigskin_url,
            'bigskin',
            None,
        ))
    if prefer_channel == 'bigskin':
        attempts.sort(key=lambda item: 0 if item[0].endswith('bigskin') else 1)

    last_err = None
    for channel, url, slot, entry in attempts:
        try:
            data = fetch_bytes_fn(url)
            meta, sig = decode_and_fingerprint(data)
            info = {
                'cname': cname,
                'id_name': partner['id_name'],
                'ename': ename,
                'skin': skin,
                'source_channel': channel,
                'resolution_slot': slot,
                'source_url': url,
                'ishow_prod_id': entry['prod_id'] if entry else None,
                'ishow_prod_name': entry['prod_name'] if entry else None,
                'ishow_input_dt': entry['input_dt'] if entry else None,
                **meta,
            }
            return data, info, sig
        except Exception as exc:
            last_err = exc
            continue
    raise RuntimeError(f'Failed to download {cname}-{skin}: {last_err}')


def select_and_download_couples(
    seed: dict,
    catalog: list[dict],
    herolist: list[dict],
    fetch_bytes_fn=http_get_bytes,
) -> tuple[list[dict], list[dict]]:
    target_count = int(seed.get('target_pair_count', 10))
    selected = []
    skipped = []
    used_couple_titles = set()

    for candidate in seed['candidates']:
        if len(selected) >= target_count:
            break
        # Avoid duplicate hero couple unless needed after first pass
        couple_title = candidate['couple_title']
        if couple_title in used_couple_titles:
            continue

        chosen = None
        for prefer in ('ishow', 'bigskin'):
            try:
                f_bytes, f_info, f_sig = download_partner_wallpaper(
                    candidate['female'], catalog, herolist, prefer_channel=prefer, fetch_bytes_fn=fetch_bytes_fn
                )
                m_bytes, m_info, m_sig = download_partner_wallpaper(
                    candidate['male'], catalog, herolist, prefer_channel=prefer, fetch_bytes_fn=fetch_bytes_fn
                )
                mad = round(compute_signature_mad(f_sig, m_sig), 3)
                if f_info['sha256'] != m_info['sha256'] and mad >= MIN_DISTINCT_MAD:
                    chosen = (f_bytes, f_info, m_bytes, m_info, mad)
                    break
                skipped.append({
                    'slug': candidate['slug'],
                    'prefer_channel': prefer,
                    'reason': f'shared_or_near_identical_splash (mad={mad})',
                })
            except Exception as exc:
                skipped.append({
                    'slug': candidate['slug'],
                    'prefer_channel': prefer,
                    'reason': f'{type(exc).__name__}: {str(exc)[:120]}',
                })
        if chosen:
            used_couple_titles.add(couple_title)
            selected.append({
                'candidate': candidate,
                'female_bytes': chosen[0],
                'female_info': chosen[1],
                'male_bytes': chosen[2],
                'male_info': chosen[3],
                'pair_visual_mad': chosen[4],
            })

    if len(selected) < target_count:
        raise RuntimeError(f'Only verified {len(selected)}/{target_count} distinct couple wallpaper pairs')
    return selected, skipped


def main():
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('Download is allowed only on GitHub Actions')
    seed = json.loads((ROOT / 'couple-seed.json').read_text(encoding='utf-8'))
    catalog = fetch_ishow_catalog()
    herolist = json.loads(http_get_bytes(HEROLIST_URL, max_bytes=3 * 1024 * 1024).decode('utf-8'))
    selected, skipped = select_and_download_couples(seed, catalog, herolist)

    total_bytes = 0
    manifest_pairs = []
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for index, item in enumerate(selected, 1):
            cand = item['candidate']
            f_info = dict(item['female_info'])
            m_info = dict(item['male_info'])
            f_name = f"{index:02d}-female-{f_info['id_name']}.{f_info['ext']}"
            m_name = f"{index:02d}-male-{m_info['id_name']}.{m_info['ext']}"
            total_bytes += len(item['female_bytes']) + len(item['male_bytes'])
            if total_bytes > MAX_TOTAL_BYTES:
                raise ValueError('Total downloaded wallpaper bytes exceed safety cap')

            (stage / f_name).write_bytes(item['female_bytes'])
            (stage / m_name).write_bytes(item['male_bytes'])
            f_ext_clean = {k: v for k, v in f_info.items() if k != 'ext'}
            m_ext_clean = {k: v for k, v in m_info.items() if k != 'ext'}
            f_ext_clean['file'] = f'source/{f_name}'
            m_ext_clean['file'] = f'source/{m_name}'

            manifest_pairs.append({
                'pair_index': index,
                'slug': cand['slug'],
                'couple_title': cand['couple_title'],
                'theme_title': cand['theme_title'],
                'relationship': cand['relationship'],
                'separate_wallpapers_verified': True,
                'pair_visual_mad': item['pair_visual_mad'],
                'female': f_ext_clean,
                'male': m_ext_clean,
            })
            print(
                f"Pair {index:02d} {cand['couple_title']} ({cand['theme_title']}): "
                f"{f_name} [{f_info['width']}x{f_info['height']}, {f_info['source_channel']}] + "
                f"{m_name} [{m_info['width']}x{m_info['height']}, {m_info['source_channel']}], "
                f"MAD={item['pair_visual_mad']}",
                flush=True,
            )

        source_dir = ROOT / 'source'
        source_dir.mkdir(parents=True, exist_ok=True)
        for existing in list(source_dir.iterdir()):
            if existing.is_file() and existing.name not in {p.name for p in stage.iterdir()}:
                existing.unlink()
        for staged in sorted(stage.iterdir()):
            (source_dir / staged.name).write_bytes(staged.read_bytes())

    ishow_count = sum(
        1 for pair in manifest_pairs
        for role in ('female', 'male')
        if pair[role]['source_channel'] == 'wallpaper.shtml:workList_inc.cgi'
    )
    manifest = {
        'schema_version': 1,
        'source_page': seed['source_page'],
        'ishow_api': seed['ishow_api'],
        'herolist_api': seed['herolist_api'],
        'status': 'downloaded_pending_visual_review',
        'run_id': os.environ.get('GITHUB_RUN_ID'),
        'branch': os.environ.get('GITHUB_REF_NAME'),
        'ishow_catalog_entries_indexed': len(catalog),
        'pairs_verified': len(manifest_pairs),
        'source_images_verified': len(manifest_pairs) * 2,
        'ishow_direct_source_images': ishow_count,
        'total_source_bytes': total_bytes,
        'target_mobile_size': seed['target_mobile_size'],
        'pairs': manifest_pairs,
        'skipped_candidates': skipped,
    }
    (ROOT / 'source-manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    (ROOT / 'download-status.json').write_text(
        json.dumps(
            {
                'status': 'downloaded_pending_visual_review',
                'run_id': os.environ.get('GITHUB_RUN_ID'),
                'branch': os.environ.get('GITHUB_REF_NAME'),
                'ishow_catalog_entries_indexed': len(catalog),
                'pairs_verified': len(manifest_pairs),
                'source_images_verified': len(manifest_pairs) * 2,
                'ishow_direct_source_images': ishow_count,
                'total_source_bytes': total_bytes,
            },
            ensure_ascii=False,
            indent=2,
        )
        + '\n',
        encoding='utf-8',
    )


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        ROOT.mkdir(parents=True, exist_ok=True)
        (ROOT / 'download-status.json').write_text(
            json.dumps(
                {
                    'status': 'blocked_source_download',
                    'error_type': type(exc).__name__,
                    'error': str(exc)[:220],
                    'run_id': os.environ.get('GITHUB_RUN_ID'),
                    'source_page': 'https://pvp.qq.com/web201605/wallpaper.shtml',
                    'images_verified': False,
                },
                ensure_ascii=False,
                indent=2,
            )
            + '\n',
            encoding='utf-8',
        )
        raise
