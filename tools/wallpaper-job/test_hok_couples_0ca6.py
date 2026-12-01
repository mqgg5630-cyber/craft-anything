"""Offline unit tests for Honor of Kings official couple wallpaper downloader."""
import io
import json
import unittest

from PIL import Image, ImageDraw

from download_hok_couples_0ca6 import (
    compute_signature_mad,
    decode_and_fingerprint,
    extract_ishow_entry,
    hd_ishow_image_url,
    match_ishow_entry,
    normalize_https_url,
    parse_ishow_payload,
    select_and_download_couples,
)


def make_test_jpeg(color_left: tuple[int, int, int], color_right: tuple[int, int, int]) -> bytes:
    img = Image.new('RGB', (1920, 1080), color_left)
    draw = ImageDraw.Draw(img)
    draw.rectangle((960, 0, 1920, 1080), fill=color_right)
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=90)
    return buf.getvalue()


class TestHoKCouplesDownloader(unittest.TestCase):
    def test_url_allowlist_and_http_upgrade(self):
        self.assertEqual(
            normalize_https_url('http://shp.qpic.cn/ishow/2735/test_sProdImgNo_6.jpg/0'),
            'https://shp.qpic.cn/ishow/2735/test_sProdImgNo_6.jpg/0',
        )
        with self.assertRaises(ValueError):
            normalize_https_url('https://evil.example.com/a.jpg')
        with self.assertRaises(ValueError):
            normalize_https_url('https://user:pass@pvp.qq.com/a.jpg')

    def test_hd_ishow_url_converts_200_suffix_only(self):
        encoded = 'https%3A%2F%2Fshp%2Eqpic%2Ecn%2Fishow%2F2735081214%2F1723445094%5F200%5FsProdImgNo%5F6%2Ejpg%2F200'
        self.assertEqual(
            hd_ishow_image_url(encoded),
            'https://shp.qpic.cn/ishow/2735081214/1723445094_200_sProdImgNo_6.jpg/0',
        )

    def test_parse_jsonp_and_match_reversed_names(self):
        jsonp = 'jQuery171_123({"iTotalPages":"1","List":[' + json.dumps({
            'iProdId': '2406',
            'sProdName': '%E5%B0%91%E5%8F%B8%E7%BC%98%2D%E6%B6%82%E5%B1%B1%E7%BA%A2%E7%BA%A2',
            'dtInputDT': '2024%2D08%2D12%2014%3A44%3A59',
            'sProdImgNo_6': 'https%3A%2F%2Fshp%2Eqpic%2Ecn%2Fishow%2F2735%2Fa%5FsProdImgNo%5F6%2Ejpg%2F200',
        }) + ',' + json.dumps({
            'iProdId': '2379',
            'sProdName': '%E8%8A%B1%E5%90%88%E6%96%97%2D%E4%B8%8D%E7%9F%A5%E7%81%AB%E8%88%9E',
            'dtInputDT': '2024%2D06%2D28%2018%3A19%3A10',
            'sProdImgNo_6': 'https%3A%2F%2Fshp%2Eqpic%2Ecn%2Fishow%2F2735%2Fb%5FsProdImgNo%5F6%2Ejpg%2F200',
        }) + ']})'
        payload = parse_ishow_payload(jsonp)
        catalog = [extract_ishow_entry(item) for item in payload['List']]
        m1 = match_ishow_entry(catalog, '少司缘', '涂山红红')
        self.assertIsNotNone(m1)
        self.assertEqual(m1['prod_id'], '2406')
        m2 = match_ishow_entry(catalog, '不知火舞', '花合斗')
        self.assertIsNotNone(m2)
        self.assertEqual(m2['prod_id'], '2379')

    def test_shared_splash_rejected_and_distinct_selected(self):
        shared_jpg = make_test_jpeg((220, 40, 60), (240, 180, 90))
        solo_f_jpg = make_test_jpeg((230, 50, 80), (250, 210, 180))
        solo_m_jpg = make_test_jpeg((20, 40, 120), (80, 190, 230))

        _, sig_a = decode_and_fingerprint(solo_f_jpg)
        _, sig_b = decode_and_fingerprint(solo_m_jpg)
        self.assertGreater(compute_signature_mad(sig_a, sig_b), 20.0)

        catalog = [
            {
                'prod_id': '100',
                'prod_name': '朵莉亚-心动手记',
                'norm_name': '朵莉亚心动手记',
                'input_dt': '2024-05-20',
                'urls': {'sProdImgNo_6': 'https://shp.qpic.cn/ishow/shared_f.jpg/0'},
            },
            {
                'prod_id': '101',
                'prod_name': '海诺-心动手记',
                'norm_name': '海诺心动手记',
                'input_dt': '2024-05-20',
                'urls': {'sProdImgNo_6': 'https://shp.qpic.cn/ishow/shared_m.jpg/0'},
            },
            {
                'prod_id': '2406',
                'prod_name': '少司缘-涂山红红',
                'norm_name': '少司缘涂山红红',
                'input_dt': '2024-08-12',
                'urls': {'sProdImgNo_6': 'https://shp.qpic.cn/ishow/solo_f.jpg/0'},
            },
            {
                'prod_id': '2405',
                'prod_name': '大司命-东方月初',
                'norm_name': '大司命东方月初',
                'input_dt': '2024-08-12',
                'urls': {'sProdImgNo_6': 'https://shp.qpic.cn/ishow/solo_m.jpg/0'},
            },
        ]
        url_map = {
            'https://shp.qpic.cn/ishow/shared_f.jpg/0': shared_jpg,
            'https://shp.qpic.cn/ishow/shared_m.jpg/0': shared_jpg,
            'https://shp.qpic.cn/ishow/solo_f.jpg/0': solo_f_jpg,
            'https://shp.qpic.cn/ishow/solo_m.jpg/0': solo_m_jpg,
        }
        seed = {
            'target_pair_count': 1,
            'candidates': [
                {
                    'slug': 'shared-pair',
                    'couple_title': '朵莉亚 × 海诺',
                    'theme_title': '心动手记',
                    'relationship': 'CP',
                    'female': {'cname': '朵莉亚', 'id_name': 'duoliya', 'ename': 159, 'skin': '心动手记'},
                    'male': {'cname': '海诺', 'id_name': 'hainuo', 'ename': 563, 'skin': '心动手记'},
                },
                {
                    'slug': 'distinct-pair',
                    'couple_title': '少司缘 × 大司命',
                    'theme_title': '涂山红红 · 东方月初',
                    'relationship': 'CP',
                    'female': {'cname': '少司缘', 'id_name': 'shaosiyuan', 'ename': 577, 'skin': '涂山红红'},
                    'male': {'cname': '大司命', 'id_name': 'dasiming', 'ename': 517, 'skin': '东方月初'},
                },
            ],
        }
        selected, skipped = select_and_download_couples(
            seed,
            catalog,
            herolist=[],
            fetch_bytes_fn=lambda url, max_bytes=0: url_map[url],
        )
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0]['candidate']['slug'], 'distinct-pair')
        self.assertTrue(any(s['slug'] == 'shared-pair' for s in skipped))


if __name__ == '__main__':
    unittest.main()
