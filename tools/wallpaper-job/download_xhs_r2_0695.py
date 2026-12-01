"""Actions-only downloader for Round-2 6 new Xiaohongshu high-aesthetic couple wallpaper notes."""
import json
import os
from pathlib import Path
import tempfile

from download_shaosiyuan_dasiming_0695 import (
    ALLOWED_XHS_DOMAINS,
    decode_image,
    http_get,
    try_xhs_public_refresh,
)

ROOT = Path('deliveries/shaosiyuan-dasiming-mobile-10-r2')
MAX_TOTAL_BYTES = 35 * 1024 * 1024


def main() -> None:
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('Public network download is allowed only on GitHub Actions')

    seed = json.loads((ROOT / 'xhs-r2-seed.json').read_text(encoding='utf-8'))
    seen_sha: set[str] = set()
    total_bytes = 0
    note_manifests = []

    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / 'xhs-r2'
        stage.mkdir(parents=True)

        for note in seed['xhs_reference_notes_r2']:
            code = note['code']
            share_url = note['share_url']
            note_id = note['note_id']
            seed_urls = note['carousel_urls']

            refreshed = try_xhs_public_refresh(share_url, note_id)
            if refreshed and len(refreshed) == len(seed_urls):
                groups = [list(dict.fromkeys(g + [su])) for g, su in zip(refreshed, seed_urls)]
                refresh_mode = 'refreshed_from_public_initial_state'
            else:
                groups = [[su] for su in seed_urls]
                refresh_mode = 'seed_public_cdn_urls'

            items = []
            for idx, cands in enumerate(groups, start=1):
                chosen = None
                for u in cands:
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
                if total_bytes > MAX_TOTAL_BYTES:
                    raise ValueError('R2 XHS reference bytes exceed safety cap')
                ext = 'jpg' if meta['format'] == 'jpeg' else meta['format']
                fname = f'{code}_{len(items) + 1:02d}.{ext}'
                (stage / fname).write_bytes(data)
                items.append({
                    'index_in_note': idx,
                    'file': f'source/xhs-r2/{fname}',
                    'source_url': chosen_url,
                    **meta,
                })
                print(f'[{code}] {fname}: {meta["width"]}x{meta["height"]}', flush=True)

            if not items:
                raise RuntimeError(f'Zero images downloaded for {code} ({share_url})')

            note_manifests.append({
                'note_index': note['note_index'],
                'code': code,
                'share_url': share_url,
                'note_id': note_id,
                'author': note['author'],
                'title': note['title'],
                'downloaded_count': len(items),
                'refresh_mode': refresh_mode,
                'files': items,
            })

        dest = ROOT / 'source/xhs-r2'
        dest.mkdir(parents=True, exist_ok=True)
        for f in stage.iterdir():
            (dest / f.name).write_bytes(f.read_bytes())

    total_files = sum(n['downloaded_count'] for n in note_manifests)
    manifest = {
        'schema_version': 1,
        'status': 'downloaded_6_new_xhs_reference_notes',
        'run_id': os.environ.get('GITHUB_RUN_ID', 'actions'),
        'note_count': len(note_manifests),
        'total_file_count': total_files,
        'total_bytes': total_bytes,
        'notes': note_manifests,
    }
    (ROOT / 'xhs-r2-manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    print(f'SUCCESS: downloaded {total_files} R2 XHS reference images across 6 notes.', flush=True)


if __name__ == '__main__':
    main()
