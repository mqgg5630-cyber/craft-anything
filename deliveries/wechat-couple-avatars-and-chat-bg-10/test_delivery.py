"""Verify 22/22 Google Drive MD5/bytes and full WeChat couple-avatar + chat-background delivery."""
import hashlib
import json
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path("deliveries/wechat-couple-avatars-and-chat-bg-10")

CLOUD_LISTINGS = {
    "root": {
        "folder_id": "1GM4ttehF74QHlVwURvSG_IAHjunflSu6",
        "name": "微信情头与聊天背景套装-祈缘06与奶杏被窝款-20261127",
        "web_view_link": "https://drive.google.com/drive/folders/1GM4ttehF74QHlVwURvSG_IAHjunflSu6",
        "files": [
            ("00-微信情头配对效果总预览.jpg", "00-微信情头配对效果总预览.jpg", "1xOsKzeKheaWhWXvrgW6p0_XdwFXS-HC7", 619336, "78c600b0ff73f9e69969e6d13c4ba733"),
            ("00-微信聊天背景实机UI效果总预览.jpg", "00-微信聊天背景实机UI效果总预览.jpg", "1u-tCroVwHui385p870YFzSrTHSqtYcaz", 555196, "a6c03d930649153a32204c6c7b21cc3b"),
            ("00-总预览.jpg", "00-总预览.jpg", "1vPH5rFEintHxWP3uZaYIkkehjrLmYjDF", 846117, "5bf989e6f3378d2f5b5b589970e183ce"),
            ("output-manifest.json", "output-manifest.json", "1PyILmTk0PwMbjWYQ_ac0idqrFaK-Z-xW", 6636, "9caa0d1d1215d77dbded5a17e3d56c87"),
            ("README.md", "README.md", "1A6Xd-0TXzL3cZ-NcsqTF2Cd1ssGzFcLZ", 3105, "232f0ddd538348d8c666323330cce78a"),
        ],
    },
    "sources": {
        "folder_id": "1BU-nGM60INNHjYqZ7gAIZnPGkI7e-8FP",
        "name": "00-输入参考原片归档",
        "web_view_link": "https://drive.google.com/drive/folders/1BU-nGM60INNHjYqZ7gAIZnPGkI7e-8FP",
        "files": [
            ("r2_06.png", "source/r2_06.png", "1-8B5dMmk8jNlPQCcdMboqsOEVT8mrp1q", 1580071, "7062cb1342c0d1e26eaa3f6406980138"),
            ("女生.jpg", "source/女生.jpg", "1ETcRmvqorNw2rGXTlYdfmwH0Lbne6Jn0", 113360, "ca655c800a40aa790a58d45f5a4644d8"),
            ("男生.jpg", "source/男生.jpg", "13M9apX3B2PVPRnE5H0pQYy0wasEwHA2U", 58871, "a3b026ba69ade21050ac34e1281882dc"),
        ],
    },
    "qiyuan_avatars": {
        "folder_id": "15BDQW3oSeOeSLCrRcN5kPfKegZDxhFwl",
        "name": "01-祈缘06微信情头-1024x1024",
        "web_view_link": "https://drive.google.com/drive/folders/15BDQW3oSeOeSLCrRcN5kPfKegZDxhFwl",
        "files": [
            ("A1_双人比心款_女头_少司缘_1024x1024.png", "images/01-祈缘06微信情头/A1_双人比心款_女头_少司缘_1024x1024.png", "1D2t7em8H9tIRZwHugtZZhV1-arAXdNqe", 1562213, "0be3e89f1352850bb35309688bf154c8"),
            ("A2_双人比心款_男头_大司命_1024x1024.png", "images/01-祈缘06微信情头/A2_双人比心款_男头_大司命_1024x1024.png", "1N5jUrFuH_Y4Ahc-zpNXWTgeJo0gq44iP", 1561365, "74621c6c7c0707417b0a28e9375997db"),
            ("B1_星云趴云大头款_女头_少司缘_1024x1024.png", "images/01-祈缘06微信情头/B1_星云趴云大头款_女头_少司缘_1024x1024.png", "1eKMXfEZ2nofcwlOv_J54CVCb5WpTyNA8", 1513860, "8ff49c6a04d44215959d1659eafa9704"),
            ("B2_星云趴云大头款_男头_大司命_1024x1024.png", "images/01-祈缘06微信情头/B2_星云趴云大头款_男头_大司命_1024x1024.png", "1qgRstJvGlXvOyAw5qPkJ4sQrykgDoiR1", 1505386, "b37f50e7e8253eda40d9aa7eb17464f1"),
            ("C0_单手半心备选_男头_大司命_1024x1024.png", "images/01-祈缘06微信情头/C0_单手半心备选_男头_大司命_1024x1024.png", "1c9nmRGaAi1pkBAQ5EjiOdfuhTsFhBFKq", 1518252, "e837dbca0d9bc937089b931449f3a49e"),
            ("D1_06原图直裁款_女头_少司缘_1024x1024.png", "images/01-祈缘06微信情头/D1_06原图直裁款_女头_少司缘_1024x1024.png", "1kJiwndN_dgviJfNFmOCjGQ2tcpnijOpR", 1335493, "3cb22f92e19fb2c7bed9ad7f769cd4c4"),
            ("D2_06原图直裁款_男头_大司命_1024x1024.png", "images/01-祈缘06微信情头/D2_06原图直裁款_男头_大司命_1024x1024.png", "1QI1QPmKGUUgoWOezjh_0PxbBh985X0Nb", 1266328, "38047e74619cf1ab67862a7043d35194"),
        ],
    },
    "duvet_avatars": {
        "folder_id": "1mRnU7IFtTsSOl6dbmQqgOHaGaXQsguM5",
        "name": "02-奶杏被窝配对情头-1024x1024",
        "web_view_link": "https://drive.google.com/drive/folders/1mRnU7IFtTsSOl6dbmQqgOHaGaXQsguM5",
        "files": [
            ("00_女生原图_1比1无裁切方图_1024x1024.png", "images/02-奶杏被窝配对情头/00_女生原图_1比1无裁切方图_1024x1024.png", "1-zk7ugxsGx7vugCnfmX9Turg37-V91hG", 562259, "0c2e7a5563fb94ce9ec8095f5ad09cd0"),
            ("01_配对男头A_灰棕狼犬耳侧眸对称款_1024x1024.png", "images/02-奶杏被窝配对情头/01_配对男头A_灰棕狼犬耳侧眸对称款_1024x1024.png", "1fK-nblM1baRvQIiqiBjD1nltpT3VAKiD", 1183453, "6de9dccca7619ae4163b368fca8babfc"),
            ("02_配对男头B_暖杏狐犬耳正脸温柔款_1024x1024.png", "images/02-奶杏被窝配对情头/02_配对男头B_暖杏狐犬耳正脸温柔款_1024x1024.png", "1vVty62baLrisIXr9bk-LOFVIDysuDxLm", 1256442, "9bb78d6fdfe00e24a05831e4226a7776"),
        ],
    },
    "chat_backgrounds": {
        "folder_id": "1Lh6xma_TvTHNReBRgffAXerkgKt9F2Yv",
        "name": "03-微信聊天背景图-688x1536",
        "web_view_link": "https://drive.google.com/drive/folders/1Lh6xma_TvTHNReBRgffAXerkgKt9F2Yv",
        "files": [
            ("01_聊天背景_奶杏被窝双人探头贴贴_688x1536.png", "images/03-微信聊天背景-688x1536/01_聊天背景_奶杏被窝双人探头贴贴_688x1536.png", "1MXf-10EpIKpgc6EBpE9zGKV4bcguEU6S", 970490, "82630594749c8ce597209eaf7ad0ffd2"),
            ("02_聊天背景_晨光白纱窗裹被摸头杀_688x1536.png", "images/03-微信聊天背景-688x1536/02_聊天背景_晨光白纱窗裹被摸头杀_688x1536.png", "1Ev_gT7jtF4GsRDML6YgkayXjxO4EmgUt", 1236726, "f46fc22341bf950682c8cb46a6b0c0d9"),
            ("03_聊天背景_祈缘06星云红线双心款_688x1536.png", "images/03-微信聊天背景-688x1536/03_聊天背景_祈缘06星云红线双心款_688x1536.png", "16K7v0gT0OnKP1A-m_Co7FA_NHrMpShPJ", 1619424, "a1da4892319641d46f5d5a955654b899"),
            ("04_聊天背景_祈缘06柔雾浅底护眼版_688x1536.png", "images/03-微信聊天背景-688x1536/04_聊天背景_祈缘06柔雾浅底护眼版_688x1536.png", "1fL4L4oTC5pc2id0-EiRkcEFjjaZZaXcM", 1415940, "746ca44c9696065c10eb2904660a6de0"),
        ],
    },
}


def write_cloud_verification() -> dict:
    verified = []
    for section_key, sec in CLOUD_LISTINGS.items():
        for cloud_name, local_rel, fid, c_bytes, c_md5 in sec["files"]:
            local_path = ROOT / local_rel
            data = local_path.read_bytes()
            l_bytes = len(data)
            l_md5 = hashlib.md5(data).hexdigest()
            if l_bytes != c_bytes or l_md5 != c_md5:
                raise AssertionError(
                    f"Mismatch for {local_rel}: local=({l_bytes},{l_md5}) cloud=({c_bytes},{c_md5})"
                )
            verified.append(
                {
                    "section": section_key,
                    "parent_id": sec["folder_id"],
                    "cloud_name": cloud_name,
                    "local_file": local_rel,
                    "file_id": fid,
                    "bytes": c_bytes,
                    "md5": c_md5,
                    "web_view_link": f"https://drive.google.com/file/d/{fid}/view?usp=drivesdk",
                    "verified_by": "fresh_list_files_post_upload",
                }
            )

    report = {
        "status": "passed",
        "provider": "google_drive",
        "root_folder": {
            "id": CLOUD_LISTINGS["root"]["folder_id"],
            "name": CLOUD_LISTINGS["root"]["name"],
            "web_view_link": CLOUD_LISTINGS["root"]["web_view_link"],
        },
        "separated_subfolders": {
            k: {
                "id": CLOUD_LISTINGS[k]["folder_id"],
                "name": CLOUD_LISTINGS[k]["name"],
                "web_view_link": CLOUD_LISTINGS[k]["web_view_link"],
            }
            for k in ("sources", "qiyuan_avatars", "duvet_avatars", "chat_backgrounds")
        },
        "verified_file_count": len(verified),
        "pending_file_count": 0,
        "total_expected_file_count": 22,
        "files": verified,
    }
    (ROOT / "cloud-verification.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


class TestWechatCoupleAvatarsAndChatBg(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cloud = write_cloud_verification()

    def test_sources_separated(self) -> None:
        for name in ("r2_06.png", "女生.jpg", "男生.jpg"):
            self.assertTrue((ROOT / "source" / name).is_file(), name)

    def test_wechat_avatars_are_exact_1024x1024_png(self) -> None:
        qiyuan_pngs = sorted((ROOT / "images/01-祈缘06微信情头").glob("*.png"))
        duvet_pngs = sorted((ROOT / "images/02-奶杏被窝配对情头").glob("*.png"))
        self.assertEqual(len(qiyuan_pngs), 7)
        self.assertEqual(len(duvet_pngs), 3)
        for p in qiyuan_pngs + duvet_pngs:
            with Image.open(p) as im:
                self.assertEqual(im.size, (1024, 1024), str(p))
                self.assertEqual(im.format, "PNG", str(p))

    def test_chat_backgrounds_are_exact_688x1536_png(self) -> None:
        chat_pngs = sorted((ROOT / "images/03-微信聊天背景-688x1536").glob("*.png"))
        self.assertEqual(len(chat_pngs), 4)
        for p in chat_pngs:
            with Image.open(p) as im:
                self.assertEqual(im.size, (688, 1536), str(p))
                self.assertEqual(im.format, "PNG", str(p))

    def test_preview_boards_and_cloud_22_of_22(self) -> None:
        for b in (
            "00-总预览.jpg",
            "00-微信情头配对效果总预览.jpg",
            "00-微信聊天背景实机UI效果总预览.jpg",
        ):
            self.assertTrue((ROOT / b).is_file(), b)
        self.assertEqual(self.cloud["status"], "passed")
        self.assertEqual(self.cloud["verified_file_count"], 22)
        self.assertEqual(self.cloud["pending_file_count"], 0)


if __name__ == "__main__":
    unittest.main()
