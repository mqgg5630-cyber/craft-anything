"""Verify all 37 uploaded Google Drive files against local byte sizes and MD5 checksums."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

ROOT_FOLDER = {
    'id': '1UwT0GA0KcS9XhlYzJKk0bYuunOMHVUZX',
    'name': '王者荣耀-10对情侣合体手机壁纸-猫和老鼠比例-688x1536',
    'web_view_link': 'https://drive.google.com/drive/folders/1UwT0GA0KcS9XhlYzJKk0bYuunOMHVUZX',
}
SOURCE_FOLDER = {
    'id': '1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9',
    'name': '01-官网下载原片-20张',
    'web_view_link': 'https://drive.google.com/drive/folders/1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9',
}
RESULTS_FOLDER = {
    'id': '1askovkPtg8t8ShitJSkyxb8X0dVTbUrt',
    'name': '02-情侣合体手机壁纸-10张-688x1536',
    'web_view_link': 'https://drive.google.com/drive/folders/1askovkPtg8t8ShitJSkyxb8X0dVTbUrt',
}

# Exact fresh post-upload list_files snapshots across all 3 Drive folders
REMOTE_LISTED = [
    # Root folder (4 files)
    {'id': '1QCGCXlG3wyw9bzFcIVsatNVyiqz6dNe9', 'name': '00-总预览.jpg', 'parents': ['1UwT0GA0KcS9XhlYzJKk0bYuunOMHVUZX'], 'web_view_link': 'https://drive.google.com/file/d/1QCGCXlG3wyw9bzFcIVsatNVyiqz6dNe9/view?usp=drivesdk', 'md5_checksum': '00af9411b34d689685115226418bb317', 'size': '1438614'},
    {'id': '1owqbLPsS_UAas1zMxFONBPVhLSaXLUV6', 'name': 'output-manifest.json', 'parents': ['1UwT0GA0KcS9XhlYzJKk0bYuunOMHVUZX'], 'web_view_link': 'https://drive.google.com/file/d/1owqbLPsS_UAas1zMxFONBPVhLSaXLUV6/view?usp=drivesdk', 'md5_checksum': '481d9fac28250298e18edd56f8426468', 'size': '20321'},
    {'id': '13t4VEVaMezWsGrthS0QI_WnrZSCpwecX', 'name': 'README.md', 'parents': ['1UwT0GA0KcS9XhlYzJKk0bYuunOMHVUZX'], 'web_view_link': 'https://docs.google.com/document/d/13t4VEVaMezWsGrthS0QI_WnrZSCpwecX/edit?usp=drivesdk&ouid=108865329439224864146&rtpof=true&sd=true', 'md5_checksum': 'c7e61348c11049c8f51cb4aeaacdd7bf', 'size': '5749'},
    {'id': '1JqliF7Gk9Cafk0wTvS8X-GQFem_J58yo', 'name': 'source-manifest.json', 'parents': ['1UwT0GA0KcS9XhlYzJKk0bYuunOMHVUZX'], 'web_view_link': 'https://drive.google.com/file/d/1JqliF7Gk9Cafk0wTvS8X-GQFem_J58yo/view?usp=drivesdk', 'md5_checksum': '757261f1a8d149e6cf376768058ac8f3', 'size': '16680'},
    # 01-官网下载原片-20张 (21 files)
    {'id': '1o7IEdikiYGzYBXY8ZQA6u7ogue1yZp4s', 'name': '00-原片总预览.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1o7IEdikiYGzYBXY8ZQA6u7ogue1yZp4s/view?usp=drivesdk', 'md5_checksum': '642abd949c52a7df6c5c4cabe16ba101', 'size': '1020821'},
    {'id': '1OwoXnQm5gG1n02HgpICKnokRl78DrhBb', 'name': '01a-少司缘-聆愿之祝.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1OwoXnQm5gG1n02HgpICKnokRl78DrhBb/view?usp=drivesdk', 'md5_checksum': 'e684432bbc20ea1ad3a10b6e1ab68632', 'size': '1631495'},
    {'id': '1lSDJDVVclCJLg9p58BtgD4211-SaXDIZ', 'name': '01b-大司命-肃归之戈.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1lSDJDVVclCJLg9p58BtgD4211-SaXDIZ/view?usp=drivesdk', 'md5_checksum': '2afed0f4145ffdcfc0a4c8238970666d', 'size': '420094'},
    {'id': '12ZOtONzgRnQ9JdVFx2D1q6BtVSigkC0f', 'name': '02a-朵莉亚-人鱼之歌.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/12ZOtONzgRnQ9JdVFx2D1q6BtVSigkC0f/view?usp=drivesdk', 'md5_checksum': 'b27e662e1c48d1b966140df0eed77ca0', 'size': '420463'},
    {'id': '1aKMAXlgt_pZF1d-v39lmHwu5ZuS7nnmh', 'name': '02b-海诺-命运之引.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1aKMAXlgt_pZF1d-v39lmHwu5ZuS7nnmh/view?usp=drivesdk', 'md5_checksum': 'a79e3584fd52d7c1a89a9a27c2c28de7', 'size': '384954'},
    {'id': '1yhFwDA8FTWgmiUqe2SgY7fS5oozxPa6t', 'name': '03a-云缨-燎原之心.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1yhFwDA8FTWgmiUqe2SgY7fS5oozxPa6t/view?usp=drivesdk', 'md5_checksum': '0621e112141964123960f137debccd89', 'size': '1594984'},
    {'id': '1VDjuEvKUDSgU6_PRuzY_5hr5VUnnPv1g', 'name': '03b-赵怀真-自在之心.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1VDjuEvKUDSgU6_PRuzY_5hr5VUnnPv1g/view?usp=drivesdk', 'md5_checksum': '491160333f2bedd4a2e15ac01a52d8f2', 'size': '1167765'},
    {'id': '1g53iGYOh3WPqcV2MZzvnXfTZGmtk8ktY', 'name': '04a-李白-凤求凰.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1g53iGYOh3WPqcV2MZzvnXfTZGmtk8ktY/view?usp=drivesdk', 'md5_checksum': 'c17e75c8975d2079428646ab313eca0d', 'size': '358363'},
    {'id': '16EQ0Fxshn8TJJoKlrxUp0rSc2KBj07tQ', 'name': '04b-王昭君-凤凰于飞.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/16EQ0Fxshn8TJJoKlrxUp0rSc2KBj07tQ/view?usp=drivesdk', 'md5_checksum': '4cc59e86dc048432153e10a909a4e592', 'size': '403544'},
    {'id': '1_mIbcVwF2ikgCMqJJ9pJ1ge6KxMo2uoT', 'name': '05a-孙悟空-至尊宝.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1_mIbcVwF2ikgCMqJJ9pJ1ge6KxMo2uoT/view?usp=drivesdk', 'md5_checksum': '13633925d4d3a1ba7022843435cb8dbd', 'size': '1217406'},
    {'id': '1y5pREsM2bwC4imARBPau7R2gY7V9w6kO', 'name': '05b-露娜-紫霞仙子.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1y5pREsM2bwC4imARBPau7R2gY7V9w6kO/view?usp=drivesdk', 'md5_checksum': 'e55637b9dbaef604337d949c0507af0b', 'size': '1129652'},
    {'id': '1KsgDHN-oNhdcbHFEtNHlcnrN5H2P6bd5', 'name': '06a-周瑜-铁血都督.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1KsgDHN-oNhdcbHFEtNHlcnrN5H2P6bd5/view?usp=drivesdk', 'md5_checksum': 'c05f2028e52a62f4a5189ae9421cc82e', 'size': '1117231'},
    {'id': '1hHkaZQJDO07Zgd0gfHsiFN0-ao89rOXX', 'name': '06b-小乔-恋之微风.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1hHkaZQJDO07Zgd0gfHsiFN0-ao89rOXX/view?usp=drivesdk', 'md5_checksum': '21a2565c87f95ca77b0b494d445a0c33', 'size': '452357'},
    {'id': '1FUAOTcZI5psCrabK5Pqkk5vV0T968ct_', 'name': '07a-孙策-挚爱之约.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1FUAOTcZI5psCrabK5Pqkk5vV0T968ct_/view?usp=drivesdk', 'md5_checksum': '9f9b03636b16923645590203a000f1fd', 'size': '769195'},
    {'id': '1U8h-ilIKqXrHAjo1fyxpoeP0tn3O8d9I', 'name': '07b-大乔-挚爱花嫁.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1U8h-ilIKqXrHAjo1fyxpoeP0tn3O8d9I/view?usp=drivesdk', 'md5_checksum': 'a4bae58c5f74cc467a0352a42e2cee7b', 'size': '858034'},
    {'id': '1S7QMW0DgCQtrK1MWstG4Z0J_iwt75iP7', 'name': '08a-瑶-遇见神鹿.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1S7QMW0DgCQtrK1MWstG4Z0J_iwt75iP7/view?usp=drivesdk', 'md5_checksum': 'a75a4a073512e20d2cdaaf9575bdcc35', 'size': '1015969'},
    {'id': '18eziUBsSzDuiiNl4KtAS2eKOcf25HZvP', 'name': '08b-云中君-纤云弄巧.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/18eziUBsSzDuiiNl4KtAS2eKOcf25HZvP/view?usp=drivesdk', 'md5_checksum': '14f30de8ade3a34898d4be486522faa5', 'size': '1211292'},
    {'id': '1Od99u3tZ_rOFDmQEscEDviWrRUotYnE1', 'name': '09a-后羿-半神之弓.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1Od99u3tZ_rOFDmQEscEDviWrRUotYnE1/view?usp=drivesdk', 'md5_checksum': '09e8e8abc65b39f11b47262c4d419a2b', 'size': '1443252'},
    {'id': '1f3V34x7_yuplg4Bgpa9wQE-MYB30--kO', 'name': '09b-嫦娥-寒月公主.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1f3V34x7_yuplg4Bgpa9wQE-MYB30--kO/view?usp=drivesdk', 'md5_checksum': 'e01a527ff23e5624fd9002c3711c8631', 'size': '1338068'},
    {'id': '1vnv5mWGs7BS27GMgRJbUTLm9xw4q3Qig', 'name': '10a-刘备-时之恋人.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1vnv5mWGs7BS27GMgRJbUTLm9xw4q3Qig/view?usp=drivesdk', 'md5_checksum': '41b8693ff1c19c12517399d8a0467738', 'size': '848635'},
    {'id': '1miy7ORdKWIqtgvQW-l0nQV7aAu7hvoiR', 'name': '10b-孙尚香-时之恋人.jpg', 'parents': ['1tjMpZYfxu-IizZmeyVI1kkVZs4st5vr9'], 'web_view_link': 'https://drive.google.com/file/d/1miy7ORdKWIqtgvQW-l0nQV7aAu7hvoiR/view?usp=drivesdk', 'md5_checksum': 'a65159a96eadad0c68d6b704dd1cf56e', 'size': '1009929'},
    # 02-情侣合体手机壁纸-10张-688x1536 (12 files)
    {'id': '1TjLlWjHOXilz8xWP35qzlvdRFJ-NFe3H', 'name': '00-10张成品总预览.jpg', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/1TjLlWjHOXilz8xWP35qzlvdRFJ-NFe3H/view?usp=drivesdk', 'md5_checksum': '0a4e88d4b8edad4018f7d7ddf723109d', 'size': '826115'},
    {'id': '17qJCrRGF8Pm1jwnkVVbOHhMApKaBuq-C', 'name': '00-10张锁屏UI总预览.jpg', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/17qJCrRGF8Pm1jwnkVVbOHhMApKaBuq-C/view?usp=drivesdk', 'md5_checksum': 'bd2a00257814c1c054ee055c02686559', 'size': '868221'},
    {'id': '19-YnAmlWx1q958uKD7ysVyko5lYKa1aW', 'name': '01-少司缘×大司命·云梦结缘.png', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/19-YnAmlWx1q958uKD7ysVyko5lYKa1aW/view?usp=drivesdk', 'md5_checksum': 'a80e53ef3f0dbf54e04c614c40f443d0', 'size': '2547363'},
    {'id': '1cM4QIX8oJEdfhs2CEZxx-NrSGVaW14G2', 'name': '02-朵莉亚×海诺·星海命途.png', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/1cM4QIX8oJEdfhs2CEZxx-NrSGVaW14G2/view?usp=drivesdk', 'md5_checksum': '7a300f636108c96c0a04140b3388395b', 'size': '2380712'},
    {'id': '1bE-l0EBDiyg8hUe2uMH_9FcwondzehUA', 'name': '03-云缨×赵怀真·长安秋风.png', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/1bE-l0EBDiyg8hUe2uMH_9FcwondzehUA/view?usp=drivesdk', 'md5_checksum': '96511c5f67e04f7646dc9d9c7e3e0923', 'size': '2211253'},
    {'id': '1_LISQLg7Xd3Gx8CF5E__2cZRpOqyIv1C', 'name': '04-李白×王昭君·凤求凰鸣.png', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/1_LISQLg7Xd3Gx8CF5E__2cZRpOqyIv1C/view?usp=drivesdk', 'md5_checksum': '60076a1c20627427725fc260d0a245ce', 'size': '2411328'},
    {'id': '1IVpHjjTwr82au2FvUZ1WBWFVFkx86P-M', 'name': '05-孙悟空×露娜·月光紫霞.png', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/1IVpHjjTwr82au2FvUZ1WBWFVFkx86P-M/view?usp=drivesdk', 'md5_checksum': 'd4015e99ecd42c6b8370b24f0582d444', 'size': '2419724'},
    {'id': '1FYEgxO4hoW1sTIEAI4189viJ9JApLSfE', 'name': '06-周瑜×小乔·樱桥暖焰.png', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/1FYEgxO4hoW1sTIEAI4189viJ9JApLSfE/view?usp=drivesdk', 'md5_checksum': '071dc03adf8afd6408b9820e65e7addf', 'size': '2141739'},
    {'id': '1ub6SE7_sbzxgzJOvlY9BTwhc3TXnQwW0', 'name': '07-孙策×大乔·挚爱花嫁.png', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/1ub6SE7_sbzxgzJOvlY9BTwhc3TXnQwW0/view?usp=drivesdk', 'md5_checksum': '6ca1f9b7bafe59dd7c765d4ab759cd0a', 'size': '2433070'},
    {'id': '1fgdjaH3NrdXBsUEi8iZwWuYf1jTVBrpQ', 'name': '08-瑶×云中君·神鹿纤云.png', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/1fgdjaH3NrdXBsUEi8iZwWuYf1jTVBrpQ/view?usp=drivesdk', 'md5_checksum': 'd266826b66a25defce8ac637fb1622b2', 'size': '2540707'},
    {'id': '18uycHdqH9WSjnr1QsU3DH23u-Hc6rVuO', 'name': '09-后羿×嫦娥·日月同辉.png', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/18uycHdqH9WSjnr1QsU3DH23u-Hc6rVuO/view?usp=drivesdk', 'md5_checksum': '40f3bb574465fb5a2cdd6bea0ea0d27b', 'size': '2521583'},
    {'id': '1l7pNi2BujW4hJGHPZHoRIwDEGOEjwm0J', 'name': '10-刘备×孙尚香·时之重逢.png', 'parents': ['1askovkPtg8t8ShitJSkyxb8X0dVTbUrt'], 'web_view_link': 'https://drive.google.com/file/d/1l7pNi2BujW4hJGHPZHoRIwDEGOEjwm0J/view?usp=drivesdk', 'md5_checksum': 'c05b69731db7912e18421f0ef5f58121', 'size': '1406353'},
]

SOURCE_CLOUD_NAMES = [
    ('01a', '01a-少司缘-聆愿之祝.jpg'),
    ('01b', '01b-大司命-肃归之戈.jpg'),
    ('02a', '02a-朵莉亚-人鱼之歌.jpg'),
    ('02b', '02b-海诺-命运之引.jpg'),
    ('03a', '03a-云缨-燎原之心.jpg'),
    ('03b', '03b-赵怀真-自在之心.jpg'),
    ('04a', '04a-李白-凤求凰.jpg'),
    ('04b', '04b-王昭君-凤凰于飞.jpg'),
    ('05a', '05a-孙悟空-至尊宝.jpg'),
    ('05b', '05b-露娜-紫霞仙子.jpg'),
    ('06a', '06a-周瑜-铁血都督.jpg'),
    ('06b', '06b-小乔-恋之微风.jpg'),
    ('07a', '07a-孙策-挚爱之约.jpg'),
    ('07b', '07b-大乔-挚爱花嫁.jpg'),
    ('08a', '08a-瑶-遇见神鹿.jpg'),
    ('08b', '08b-云中君-纤云弄巧.jpg'),
    ('09a', '09a-后羿-半神之弓.jpg'),
    ('09b', '09b-嫦娥-寒月公主.jpg'),
    ('10a', '10a-刘备-时之恋人.jpg'),
    ('10b', '10b-孙尚香-时之恋人.jpg'),
]


def main() -> None:
    out_manifest = json.loads((ROOT / 'output-manifest.json').read_text(encoding='utf-8'))
    expected = [
        (ROOT_FOLDER['id'], '00-总预览.jpg', ROOT / '00-总预览.jpg'),
        (ROOT_FOLDER['id'], 'README.md', ROOT / 'README.md'),
        (ROOT_FOLDER['id'], 'source-manifest.json', ROOT / 'source-manifest.json'),
        (ROOT_FOLDER['id'], 'output-manifest.json', ROOT / 'output-manifest.json'),
        (SOURCE_FOLDER['id'], '00-原片总预览.jpg', ROOT / '00-原片总预览.jpg'),
    ]
    for code, cname in SOURCE_CLOUD_NAMES:
        expected.append((SOURCE_FOLDER['id'], cname, ROOT / f'source/{code}.jpg'))

    expected.append((RESULTS_FOLDER['id'], '00-10张成品总预览.jpg', ROOT / '00-10张成品总预览.jpg'))
    expected.append((RESULTS_FOLDER['id'], '00-10张锁屏UI总预览.jpg', ROOT / '00-10张锁屏UI总预览.jpg'))
    for rec in out_manifest['files']:
        expected.append((RESULTS_FOLDER['id'], rec['cloud_filename'], ROOT / rec['file']))

    by_key = {(item['parents'][0], item['name']): item for item in REMOTE_LISTED}
    verified = []
    for parent_id, cloud_name, local_path in expected:
        data = local_path.read_bytes()
        local_md5 = hashlib.md5(data).hexdigest()
        local_size = len(data)
        remote = by_key.get((parent_id, cloud_name))
        if remote is None:
            raise ValueError(f'Missing remote file: {cloud_name} in {parent_id}')
        if int(remote['size']) != local_size:
            raise ValueError(f'Size mismatch for {cloud_name}: {remote["size"]} != {local_size}')
        if remote['md5_checksum'] != local_md5:
            raise ValueError(f'MD5 mismatch for {cloud_name}: {remote["md5_checksum"]} != {local_md5}')
        verified.append({
            'parent_id': parent_id,
            'cloud_name': cloud_name,
            'file_id': remote['id'],
            'local_file': str(local_path.relative_to(ROOT)).replace('\\', '/'),
            'bytes': local_size,
            'md5': local_md5,
            'web_view_link': remote['web_view_link'],
            'verified_by': 'fresh_list_files_post_upload',
        })

    report = {
        'status': 'passed',
        'provider': 'google_drive',
        'root_folder': ROOT_FOLDER,
        'separated_subfolders': {
            'original_sources': SOURCE_FOLDER,
            'merged_couple_wallpapers': RESULTS_FOLDER,
        },
        'verified_file_count': len(verified),
        'pending_file_count': 0,
        'total_expected_file_count': len(expected),
        'files': verified,
    }
    (ROOT / 'cloud-verification.json').write_bytes(
        (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    )
    print(f'PASS: Google Drive verified {len(verified)}/{len(expected)} files byte-for-byte.')


if __name__ == '__main__':
    main()
