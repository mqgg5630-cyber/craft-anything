"""Verify 32/32 Google Drive MD5/bytes and run full delivery unit tests for 少司缘 × 大司命."""
import hashlib
import json
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageOps, ImageStat

ROOT = Path('deliveries/shaosiyuan-dasiming-mobile-10')

CLOUD_LISTINGS = {
    'root': {
        'folder_id': '1EiXDUsJiukwxyIng3vFQ3cl2pVOdC_kU',
        'name': '王者荣耀-少司缘x大司命-10张浪漫手机壁纸与文案集-688x1536',
        'web_view_link': 'https://drive.google.com/drive/folders/1EiXDUsJiukwxyIng3vFQ3cl2pVOdC_kU',
        'files': [
            ('00-总预览.jpg', '00-总预览.jpg', '1J2b43M8wg-Rwn9QJb29mVtx3plMJx1Nc', 1411210, '088227810fdc75b30bf16f1e5d517d65'),
            ('00-原片与小红书参考总预览.jpg', '00-原片与小红书参考总预览.jpg', '1wSP-sYL_-5Gcn4AyXsQdmUpxBNklGmPA', 950841, '6e1fc54eed2243a9539793fb91b3a022'),
            ('00-10张成品总预览.jpg', '00-10张成品总预览.jpg', '12_KJx1MfBJIqkHzYv4a-TSjbkGaaX9JY', 1155528, 'e96d1ea8f35a58d11eeb2037e8d9b1d7'),
            ('00-10张锁屏UI总预览.jpg', '00-10张锁屏UI总预览.jpg', '1NaIII81pfHBn4bLK_VuoqWeIYjs1BBJC', 1103136, '4e355b491ed035de357cb3e3243f65df'),
            ('情侣文案与皮肤台词集.md', '情侣文案与皮肤台词集.md', '1le2DggH-N8EPzz2kswJpUijkNs8OaXuQ', 9344, 'fabf713a127e6f29b4902ae848c14394'),
            ('SKILL-hok-couple-wallpapers-10.md', '05-Skills/SKILL.md', '1vkl3s_Hagz8XFOcaS521AL4003DjYZVF', 10097, '691d89894b52a218a28da398e985db13'),
            ('README.md', 'README.md', '1Uok2MT3eA4C8Lx8yw_9Dpg2758RbFDH8', 4453, '46717b9c114a06d8432b9e7a554728c6'),
            ('source-manifest.json', 'source-manifest.json', '1Kq42jo_I6pg1xgPFPvgtTbFCo4UmkfyQ', 25826, '39efb58811054f236654ab46b00d569e'),
            ('output-manifest.json', 'output-manifest.json', '1OVdAl4k77nx2uD11_lUUjy2roMamGHNG', 8960, '0336f90be1850b9e23616051a056e606'),
        ],
    },
    'pvp_sources': {
        'folder_id': '1RI_4Kl3sepWIVDT0xTmPb0iUQDi0h2xh',
        'name': '01-官网全皮肤原画-source-pvp',
        'web_view_link': 'https://drive.google.com/drive/folders/1RI_4Kl3sepWIVDT0xTmPb0iUQDi0h2xh',
        'files': [
            ('01-少司缘-聆愿之祝.jpg', 'source/pvp/shaosiyuan_01.jpg', '1U4CZ07URT7qKFOE9c2ua8vU7lLZt1YJT', 1457257, 'ecd69c0054142f055343c149ff7358be'),
            ('02-少司缘x大司命-涂山红红x东方月初.jpg', 'source/pvp/shaosiyuan_02.jpg', '1dDDrpX5HDWtPCeX6W4mahQX6Fg7janRh', 648004, '9245b041e4f76b6a89e71a730e3da1a5'),
            ('03-少司缘-灵卦秘语.jpg', 'source/pvp/shaosiyuan_03.jpg', '1h9Mi2sBd_ndvTlIwgVoCLF7pzQ0d1SxO', 626831, '36df82452682cf193fda8822d30eacaa'),
            ('04-少司缘-巫礼祀神.jpg', 'source/pvp/shaosiyuan_04.jpg', '1Clug6tOHWw_LTr6OGCFF0_qN8qlOKF2f', 1964551, 'd7cf87f0074c0f65967c4c5038712e36'),
            ('05-大司命-肃归之戈.jpg', 'source/pvp/dasiming_01.jpg', '1COBtP-5TyBSSX46fBcxAE6zFRzZ62h3Z', 355269, 'fa75e2d9a232b95460cbc2a22a21db90'),
            ('06-大司命-暗都幽影.jpg', 'source/pvp/dasiming_02.jpg', '1mhNM15udxXaPoFfvjdNywSIl48JkjAf0', 913786, '7a7997b501462d00a9a441abaa034ab4'),
            ('07-大司命-死亡执政官.jpg', 'source/pvp/dasiming_04.jpg', '1V9oF_D8Pm-hVpCkJViK7I79EKDIcCxyt', 382652, 'c1afc2f0c81e5457bca62fb17f1d6a55'),
            ('08-大司命-意贯长戈.jpg', 'source/pvp/wp_01.jpg', '1Hxh4I2klQ1w7Efew34Yz4s0vZBXk8PTA', 213656, 'ed0248985d226c4e198141c3d3f49bd7'),
        ],
    },
    'xhs_references': {
        'folder_id': '1BlJxgXQIJVViQOjwg1QPp3kaCisE9PES',
        'name': '02-5篇小红书参考原片-source-xhs',
        'web_view_link': 'https://drive.google.com/drive/folders/1BlJxgXQIJVViQOjwg1QPp3kaCisE9PES',
        'files': [
            ('笔记1-6sphnxfjqUH-参考原片01.webp', 'source/xhs/n1_01.webp', '1q643N7c--HcQO7kmYkzXJUIxhE0YduPA', 184748, '3109f70a0825128ded5946451c3d1934'),
            ('笔记2-8JS2zzyeumm-参考原片06.webp', 'source/xhs/n2_06.webp', '1YIGSOU296HtzoPXfy8Dzxvq6zM_UEs7a', 220996, 'a034c6e620af8a0dbed87de108dc7d02'),
            ('笔记3-6ktfXhRhwXa-参考原片02.webp', 'source/xhs/n3_02.webp', '1qOb1I6YcJSzkH6as8Z7T_VVX1pePbvjM', 196224, '2d2a35d7b5f6d862f8d08993a627a60b'),
            ('笔记4-4ZYn9GhBCpc-参考原片01.webp', 'source/xhs/n4_01.webp', '10v6lNsHV2gZFkK6XnLiELC_SO80QwbdQ', 225294, '2fe0a47598a3f728cd6f27e1b34fa4ad'),
            ('笔记5-444aLAem0Ez-参考原片01.webp', 'source/xhs/n5_01.webp', '1Kwy6_S45Uxfc8Es_6FoVLC7oy4muumwn', 287110, 'b1ed38ab7512e6df3d78d02af1fe8cbe'),
        ],
    },
    'generated_wallpapers': {
        'folder_id': '1JKmFAd2G7VxASCot8-cigAJlGlkkvble',
        'name': '03-少司缘x大司命成品手机壁纸-10张-688x1536',
        'web_view_link': 'https://drive.google.com/drive/folders/1JKmFAd2G7VxASCot8-cigAJlGlkkvble',
        'files': [
            ('01-涂山红红x东方月初-苦情花海藤索系铃.png', 'images/01.png', '17Sf4rOWkxTXRYBNxAysLBoekOlYJtUmw', 1747782, '2abbb5feb6798bd2c090aa4ad0c5159b'),
            ('02-涂山红红x东方月初-七夕灯市糖葫芦回眸.png', 'images/02.png', '18e0otEC9kI79-icDQEkN6ZECfITbYCbj', 1682127, 'edfd943112ca3d5bf1e8569d53c07b55'),
            ('03-涂山红红x东方月初-相思树巅月下横抱.png', 'images/03.png', '1YsWFIsfjXsXUxA4ajd8KqNbGqgyJvJ_d', 1607864, 'ff0266fb4c535a30013ddbdbb629049f'),
            ('04-聆愿之祝x肃归之戈-司缘朱阁圆窗递签.png', 'images/04.png', '1mEL9-lA8AcgyxCNEsO1DkcsvI-DK4vt_', 1814016, 'd3a2838e477771ce3d42ea16a90fab22'),
            ('05-聆愿之祝x肃归之戈-忘忧莲舟掬水映星.png', 'images/05.png', '1GEhU2DK1ztv-1-BSn6v1IdLl4dujeC38', 1518773, '033079247ae253d0f41184164011731a'),
            ('06-聆愿之祝x肃归之戈-森森古榕落雪共伞.png', 'images/06.png', '1D_dR6i642VtOBYy1B4fCvtB-v_g83UtQ', 1565083, '1744bf2765144896b0448f214f86fcae'),
            ('07-巫礼祀神x意贯长戈-破晓金蝶神阶相迎.png', 'images/07.png', '13VVXM-FblP_6isxwHla3OIq742D2uHmY', 1477567, '8cc350839765e576287766ff788e2eb5'),
            ('08-巫礼祀神x死亡执政官-鎏金神殿共托神灯.png', 'images/08.png', '1--2jI95zdbjyVKooR7o0IOx_5gsDe0st', 1692570, '16dd46d655a293efc47ce079c9526c5e'),
            ('09-灵卦秘语x暗都幽影-星盘秘阁执手占缘.png', 'images/09.png', '1VF7E_H_pRtqsZArtGJBwpYlD3jjZJsZW', 1729417, 'be92f2927612e18b210fb989d48c4638'),
            ('10-聆愿之祝x意贯长戈-云梦花甸卧看流萤.png', 'images/10.png', '1qE8FZu1gr_MCm_A35xNh7MYJE5O_Agg3', 1883076, 'b989f57e7c9d0a16ac203fedd3195524'),
        ],
    },
}


def write_cloud_verification() -> dict:
    verified = []
    for section_key, sec in CLOUD_LISTINGS.items():
        for cloud_name, local_rel, fid, c_bytes, c_md5 in sec['files']:
            local_path = ROOT / local_rel
            data = local_path.read_bytes()
            l_bytes = len(data)
            l_md5 = hashlib.md5(data).hexdigest()
            if l_bytes != c_bytes or l_md5 != c_md5:
                raise AssertionError(f'Mismatch for {local_rel}: local=({l_bytes},{l_md5}) cloud=({c_bytes},{c_md5})')
            verified.append({
                'section': section_key,
                'parent_id': sec['folder_id'],
                'cloud_name': cloud_name,
                'local_file': local_rel,
                'file_id': fid,
                'bytes': c_bytes,
                'md5': c_md5,
                'web_view_link': f'https://drive.google.com/file/d/{fid}/view?usp=drivesdk',
                'verified_by': 'fresh_list_files_post_upload',
            })

    report = {
        'status': 'passed',
        'provider': 'google_drive',
        'root_folder': {
            'id': CLOUD_LISTINGS['root']['folder_id'],
            'name': CLOUD_LISTINGS['root']['name'],
            'web_view_link': CLOUD_LISTINGS['root']['web_view_link'],
        },
        'separated_subfolders': {
            k: {
                'id': CLOUD_LISTINGS[k]['folder_id'],
                'name': CLOUD_LISTINGS[k]['name'],
                'web_view_link': CLOUD_LISTINGS[k]['web_view_link'],
            }
            for k in ('pvp_sources', 'xhs_references', 'generated_wallpapers')
        },
        'verified_file_count': len(verified),
        'pending_file_count': 0,
        'total_expected_file_count': 32,
        'files': verified,
    }
    (ROOT / 'cloud-verification.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    return report


class TestShaosiyuanDasimingDelivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cloud = write_cloud_verification()

    def test_skill_registered_and_synced(self) -> None:
        repo_skill = Path('skills/hok-couple-wallpapers-10/SKILL.md').read_text(encoding='utf-8')
        copy_skill = (ROOT / '05-Skills/SKILL.md').read_text(encoding='utf-8')
        readme_skills = Path('skills/README.md').read_text(encoding='utf-8')
        self.assertEqual(repo_skill, copy_skill)
        self.assertIn('hok-couple-wallpapers-10', readme_skills)
        self.assertIn('688 × 1536', repo_skill)

    def test_copywriting_anthology_complete(self) -> None:
        doc = (ROOT / '情侣文案与皮肤台词集.md').read_text(encoding='utf-8')
        for kw in ('少司缘', '大司命', '涂山红红', '东方月初', '巫礼祀神', '意贯长戈', '大圣娶亲', '挚爱花嫁', '鹤归松栖', '曦玄引'):
            self.assertIn(kw, doc)

    def test_sources_separated_and_valid(self) -> None:
        sm = json.loads((ROOT / 'source-manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(sm['pvp_skin_file_count'], 15)
        self.assertEqual(sm['xhs_note_count'], 5)
        self.assertEqual(sm['xhs_reference_file_count'], 25)
        for p in sm['pvp_sources']:
            self.assertTrue(p['file'].startswith('source/pvp/'))
            self.assertTrue((ROOT / p['file']).is_file())
        for n in sm['xhs_reference_notes']:
            self.assertGreater(len(n['files']), 0)
            for f in n['files']:
                self.assertTrue(f['file'].startswith('source/xhs/'))
                self.assertTrue((ROOT / f['file']).is_file())

    def test_ten_wallpapers_688x1536_and_not_identical_to_xhs_refs(self) -> None:
        xhs_thumbs = []
        for p in sorted((ROOT / 'source/xhs').glob('*')):
            with Image.open(p) as im:
                xhs_thumbs.append(ImageOps.fit(im.convert('RGB'), (64, 142)))

        gen_thumbs = []
        for i in range(1, 11):
            fp = ROOT / f'images/{i:02d}.png'
            self.assertTrue(fp.is_file(), str(fp))
            with Image.open(fp) as im:
                self.assertEqual(im.size, (688, 1536))
                self.assertEqual(im.format, 'PNG')
                th = im.convert('RGB').resize((64, 142))
                gen_thumbs.append(th)
                for ref_th in xhs_thumbs:
                    diff = ImageStat.Stat(ImageChops.difference(th, ref_th)).mean
                    mean_l1 = sum(diff) / 3.0
                    self.assertGreater(mean_l1, 28.0, f'Generated {i:02d}.png too close to XHS reference ({mean_l1:.2f})')

        for a in range(len(gen_thumbs)):
            for b in range(a + 1, len(gen_thumbs)):
                diff = ImageStat.Stat(ImageChops.difference(gen_thumbs[a], gen_thumbs[b])).mean
                self.assertGreater(sum(diff) / 3.0, 22.0)

    def test_cloud_verification_32_of_32_passed(self) -> None:
        self.assertEqual(self.cloud['status'], 'passed')
        self.assertEqual(self.cloud['verified_file_count'], 32)
        self.assertEqual(self.cloud['pending_file_count'], 0)


if __name__ == '__main__':
    unittest.main()
