"""Unit tests verifying the Honor of Kings 10 Couple Mobile Wallpapers delivery."""
import hashlib
import json
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


class TestPvpCouplesDelivery(unittest.TestCase):
    def test_twenty_distinct_official_sources_and_shaosiyuan_dasiming(self) -> None:
        src_manifest = json.loads((ROOT / 'source-manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(src_manifest['couple_count'], 10)
        self.assertEqual(src_manifest['individual_wallpaper_count'], 20)
        self.assertIn('pvp.qq.com/web201605/wallpaper.shtml', src_manifest['gallery_url'])

        pair01 = src_manifest['couples'][0]
        self.assertIn('少司缘', pair01['couple_title'])
        self.assertIn('大司命', pair01['couple_title'])

        seen_sha = set()
        for couple in src_manifest['couples']:
            self.assertGreaterEqual(couple['perceptual_rgb_distance'], 28.0)
            for partner in couple['partners']:
                p = ROOT / partner['file']
                self.assertTrue(p.is_file(), f'Missing source file: {p}')
                data = p.read_bytes()
                self.assertEqual(hashlib.md5(data).hexdigest(), partner['md5'])
                self.assertEqual(hashlib.sha256(data).hexdigest(), partner['sha256'])
                seen_sha.add(partner['sha256'])
                with Image.open(p) as im:
                    self.assertEqual(list(im.size), [partner['width'], partner['height']])
        self.assertEqual(len(seen_sha), 20)

    def test_ten_couple_wallpapers_match_tom_jerry_mobile_aspect_ratio(self) -> None:
        with Image.open(REPO / 'deliveries/tom-jerry/02-复刻无手机UI/01-沙发停战.png') as tj_im:
            tom_jerry_size = tj_im.size
        self.assertEqual(tom_jerry_size, (688, 1536))

        out_manifest = json.loads((ROOT / 'output-manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(out_manifest['generated_clean_count'], 10)
        self.assertEqual(tuple(out_manifest['target_dimensions']), tom_jerry_size)

        seen_sha = set()
        for idx, rec in enumerate(out_manifest['files'], start=1):
            p = ROOT / rec['file']
            self.assertEqual(rec['file'], f'images/{idx:02d}.png')
            self.assertTrue(p.is_file())
            self.assertFalse(rec['interpolated_upscale'])
            data = p.read_bytes()
            self.assertEqual(hashlib.md5(data).hexdigest(), rec['md5'])
            seen_sha.add(rec['sha256'])
            with Image.open(p) as im:
                self.assertEqual(im.size, tom_jerry_size)
                self.assertEqual(im.format, 'PNG')
        self.assertEqual(len(seen_sha), 10)

    def test_overview_boards_and_cloud_verification_and_no_local_path_leaks(self) -> None:
        for board in (
            '00-总预览.jpg',
            '00-原片总预览.jpg',
            '00-10张成品总预览.jpg',
            '00-10张锁屏UI总预览.jpg',
        ):
            bp = ROOT / board
            self.assertTrue(bp.is_file(), f'Missing overview board: {board}')
            with Image.open(bp) as im:
                self.assertGreater(im.width, 1000)
                self.assertGreater(im.height, 900)

        cloud = json.loads((ROOT / 'cloud-verification.json').read_text(encoding='utf-8'))
        self.assertEqual(cloud['status'], 'passed')
        self.assertEqual(cloud['verified_file_count'], 37)
        self.assertEqual(cloud['pending_file_count'], 0)
        self.assertNotEqual(
            cloud['separated_subfolders']['original_sources']['id'],
            cloud['separated_subfolders']['merged_couple_wallpapers']['id'],
        )

        for doc in ('README.md', 'source-manifest.json', 'output-manifest.json', 'cloud-verification.json', 'local-verification.json'):
            text = (ROOT / doc).read_text(encoding='utf-8')
            self.assertNotIn('/home/' + 'user', text, f'Local path leak in {doc}')


if __name__ == '__main__':
    unittest.main()
