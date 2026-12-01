"""Offline unit tests for download_pvp_couples_0695.py."""
import io
import unittest
from PIL import Image

import download_pvp_couples_0695 as mod


def make_jpeg(color: tuple[int, int, int], size: tuple[int, int] = (1920, 1080)) -> bytes:
    buf = io.BytesIO()
    Image.new('RGB', size, color).save(buf, format='JPEG', quality=85)
    return buf.getvalue()


class TestPvpCouplesDownloader(unittest.TestCase):
    def test_allowed_domains(self) -> None:
        self.assertTrue(mod.is_allowed_public_url('https://pvp.qq.com/web201605/wallpaper.shtml'))
        self.assertTrue(mod.is_allowed_public_url('https://shp.qpic.cn/ishow/2735/test.jpg/0'))
        self.assertTrue(mod.is_allowed_public_url('https://game.gtimg.cn/images/yxzj/img201606/skin/hero-info/577/577-bigskin-1.jpg'))
        self.assertFalse(mod.is_allowed_public_url('https://evil.example.com/pvp.qq.com/a.jpg'))
        self.assertFalse(mod.is_allowed_public_url('file:///etc/passwd'))

    def test_ishow_fullsize_url_unquotes_and_replaces_trailing_200(self) -> None:
        encoded = 'http%3A%2F%2Fshp%2Eqpic%2Ecn%2Fishow%2F27350200%2F1597_200_sProdImgNo_6%2Ejpg%2F200'
        full = mod.ishow_fullsize_url(encoded)
        self.assertEqual(full, 'https://shp.qpic.cn/ishow/27350200/1597_200_sProdImgNo_6.jpg/0')

    def test_matches_hero_skin(self) -> None:
        self.assertEqual(mod.matches_hero_skin('少司缘-涂山红红', '少司缘', '涂山红红'), 3)
        self.assertEqual(mod.matches_hero_skin('大司命 - 肃归之戈', '大司命', '肃归之戈'), 3)
        self.assertEqual(mod.matches_hero_skin('虞姬-愿照·岁时盈', '虞姬', '愿照岁时盈'), 3)
        self.assertEqual(mod.matches_hero_skin('孙尚香-时之恋人', '刘备', '时之恋人'), 0)

    def test_perceptual_distance_rejects_duplicate_accepts_distinct(self) -> None:
        img_red = make_jpeg((210, 40, 50))
        img_red_recompressed = make_jpeg((211, 40, 50))
        img_blue = make_jpeg((30, 90, 210))
        self.assertLess(mod.perceptual_distance(img_red, img_red_recompressed), 3.0)
        self.assertGreater(mod.perceptual_distance(img_red, img_blue), 50.0)

    def test_roster_starts_with_shaosiyuan_dasiming_and_has_unique_heroes(self) -> None:
        self.assertGreaterEqual(len(mod.COUPLE_ROSTER), 12)
        self.assertEqual(mod.COUPLE_ROSTER[0]['couple_key'], 'shaosiyuan_dasiming')
        seen_heroes = set()
        for entry in mod.COUPLE_ROSTER:
            h_a = entry['variants'][0][0][0]
            h_b = entry['variants'][0][1][0]
            self.assertNotIn(h_a, seen_heroes)
            self.assertNotIn(h_b, seen_heroes)
            seen_heroes.add(h_a)
            seen_heroes.add(h_b)


if __name__ == '__main__':
    unittest.main()
