"""Offline unit tests for tools/wallpaper-job/download_shaosiyuan_dasiming_0695.py."""
import json
import unittest
from pathlib import Path

import download_shaosiyuan_dasiming_0695 as mod


class TestShaosiyuanDasimingDownloader(unittest.TestCase):
    def test_domain_allowlists_reject_http_and_unknown_hosts(self) -> None:
        self.assertTrue(mod.is_allowed_domain('https://game.gtimg.cn/a.jpg', mod.ALLOWED_PVP_DOMAINS))
        self.assertTrue(mod.is_allowed_domain('https://shp.qpic.cn/ishow/0', mod.ALLOWED_PVP_DOMAINS))
        self.assertFalse(mod.is_allowed_domain('http://game.gtimg.cn/a.jpg', mod.ALLOWED_PVP_DOMAINS))
        self.assertTrue(mod.is_allowed_domain('https://sns-web-i10.rednotecdn.com/x.webp', mod.ALLOWED_XHS_DOMAINS))
        self.assertFalse(mod.is_allowed_domain('https://evil.example.com/x.webp', mod.ALLOWED_XHS_DOMAINS))

    def test_seed_contains_all_five_xhs_links_and_valid_cdn_urls(self) -> None:
        seed_path = Path('deliveries/shaosiyuan-dasiming-mobile-10/source-seed.json')
        seed = json.loads(seed_path.read_text(encoding='utf-8'))
        notes = seed['xhs_reference_notes']
        self.assertEqual(len(notes), 5)
        expected_codes = [
            '6sphnxfjqUH',
            '8JS2zzyeumm',
            '6ktfXhRhwXa',
            '4ZYn9GhBCpc',
            '444aLAem0Ez',
        ]
        for note, code in zip(notes, expected_codes):
            self.assertIn(code, note['share_url'])
            self.assertGreater(len(note['carousel_urls']), 0)
            for u in note['carousel_urls']:
                self.assertTrue(mod.is_allowed_domain(u, mod.ALLOWED_XHS_DOMAINS), u)


if __name__ == '__main__':
    unittest.main()
