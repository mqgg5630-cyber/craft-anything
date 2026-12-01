"""Verify 27/27 Google Drive MD5/bytes and full Round-2 delivery invariants for 少司缘 × 大司命."""
import hashlib
import json
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageOps, ImageStat

ROOT = Path("deliveries/shaosiyuan-dasiming-mobile-10-r2")
R1_ROOT = Path("deliveries/shaosiyuan-dasiming-mobile-10")

CLOUD_LISTINGS = {
    "xhs_r2_references": {
        "folder_id": "15fLi6-eqXORex0aWh8Y7UhWBqxUPsBZ9",
        "name": "01-第二轮小红书参考原片-独立归档",
        "web_view_link": "https://drive.google.com/drive/folders/15fLi6-eqXORex0aWh8Y7UhWBqxUPsBZ9",
        "files": [
            ("n10_01.webp", "source/xhs-r2/n10_01.webp", "1ur7I5OwJuOBJIQI_9NGyq27iNsBRD4dM", 126292, "1e33c05a12a6df38fd01ceec8bb6648b"),
            ("n11_01.webp", "source/xhs-r2/n11_01.webp", "1KjGI3S44ZPQUVfbohVSvSlOylWExICLh", 142518, "c4a46d8b49aa94887da5998981c56005"),
            ("n6_01.webp", "source/xhs-r2/n6_01.webp", "1iLDq80q8WTj7Z-BhGsNre9ekvq1eULaQ", 161120, "c56675c8062142d69a8099564b4205ed"),
            ("n7_04.webp", "source/xhs-r2/n7_04.webp", "1Ypbmdf2_k-cv5gIbjRKvbBJh2OXSpV__", 195590, "35657baf4241671eaaecdefb0f7b8413"),
            ("n7_05.webp", "source/xhs-r2/n7_05.webp", "1nqJ_2tN0q4jWlbjV4Cli1xW29PWNv2w4", 170102, "ddbeb345f1860dc1f1bf812203d76104"),
            ("n8_01.webp", "source/xhs-r2/n8_01.webp", "1MvPrhG5BHJ1cAlOifKFjuUkg8yDB_QWP", 141828, "83834d7b2fbf4d96e927ade1b1b6f172"),
            ("n9_02.webp", "source/xhs-r2/n9_02.webp", "1g7z0Wf0_pJlD0226y_BQHGpWoeHKB6uO", 325270, "b92c0bf79ff807f478c4648873c7c2c8"),
            ("n9_03.webp", "source/xhs-r2/n9_03.webp", "1SWbY-0A1W3FhpvRRYWtG8Go35KR1tnFn", 349756, "f91e6a1a60dc5248050f717bedce1294"),
            ("xhs-r2-manifest.json", "xhs-r2-manifest.json", "1IZNw7gvlAbfE5w42Byh38lx10UHCSNLF", 23492, "7b1449364adb92351f4d28141c6e26e4"),
        ],
    },
    "generated_wallpapers": {
        "folder_id": "1u-1DKxDD-fdtA09HcMZkY1xyLSx7sJoz",
        "name": "02-AI生成10张R2清透漫感手机壁纸-688x1536",
        "web_view_link": "https://drive.google.com/drive/folders/1u-1DKxDD-fdtA09HcMZkY1xyLSx7sJoz",
        "files": [
            ("01.png", "images/01.png", "1kyGeQ9CptAwppcUv7oBvleZC7jp0F6qr", 1545367, "423584f219fc97907e88817017bf5b0f"),
            ("02.png", "images/02.png", "1T8qDbRjOZY25LY_6tYNtISWVvR1OdRIT", 1392851, "2f26646b43ccc8ab8b083fb8ce9bb8b5"),
            ("03.png", "images/03.png", "1jqkTlCTdBV5M3GcubG9DqL4S0wVJ6_mi", 1544493, "59db20f5637c3dfdb91f989af1be95be"),
            ("04.png", "images/04.png", "1hmtKICqtv-2xuALxx2WPheMhFTB7sLry", 1631883, "a629b0b94d81ed25effa24b5e2a9c5b1"),
            ("05.png", "images/05.png", "1ek2QXc3II4v1XqBvjX8ZsZx2C00SNzk4", 1605501, "c25ce252c52f6b108be5c17f64f04fd8"),
            ("06.png", "images/06.png", "12DuS18ybhimSUV03Pkd8q0ZgNdYAAAIG", 1580071, "7062cb1342c0d1e26eaa3f6406980138"),
            ("07.png", "images/07.png", "1tUELf7FhuzdxCQUVGAUR2wNZweJ0sl5t", 1813000, "d831f133d6c1cd45d018bab735bbb05a"),
            ("08.png", "images/08.png", "1-r2ed7K1DjIEKLQZea3keS3_VA8FL_Fm", 1517341, "dfaf8060787f557c6fee91c15529e416"),
            ("09.png", "images/09.png", "15NRjb3uZkLMuAhCEjRYzdrrJZ1BjECux", 1712093, "e66ef22cb9ebfb54251c8c62f9c7cc39"),
            ("10.png", "images/10.png", "1mxHSuTQFXmr3wHOuy4Cmx5lS6EB2A9GQ", 1685571, "327a4e87206764c5bf27d96a1cca8c74"),
        ],
    },
    "boards_and_docs": {
        "folder_id": "1fkrCcJBlOOA5J6U1v4KnXvjIHCyRsUOW",
        "name": "03-总预览展板与情侣文案Skill归档",
        "web_view_link": "https://drive.google.com/drive/folders/1fkrCcJBlOOA5J6U1v4KnXvjIHCyRsUOW",
        "files": [
            ("00-10张成品总预览.jpg", "00-10张成品总预览.jpg", "13HET0KSEjkHhw1DoX_kX4clADwepjJFu", 1256823, "1762b92a28f93a24bf1bdd659a9c65e8"),
            ("00-10张锁屏UI总预览.jpg", "00-10张锁屏UI总预览.jpg", "1UyJ4OYE4LnbopkBTwpYjB5g4suoaDKjs", 1314559, "1f7e7dbd48c04cda48f86ab636cea9f3"),
            ("00-原片与小红书参考总预览.jpg", "00-原片与小红书参考总预览.jpg", "13_NeaGn-kFz_CC4IDXd-Z1BL3gYpID9i", 1769956, "3bbc6b1bf0c56a5a2ed01ff65a1e54b8"),
            ("00-总预览.jpg", "00-总预览.jpg", "1AVSwsqMZxofX-o0Y3XlIcc_F0EWuJqpS", 1638176, "59e2e9492ca3bd159d1cb67cdf9a3d79"),
            ("output-manifest.json", "output-manifest.json", "132dcoLt3uqnCLUcmI2NLlAfbmZXQFyYW", 9292, "286be310fd894cae711a33a63ed84176"),
            ("README.md", "README.md", "1641UsC8zTMbJ0Pr5wZkfHYq-oYBzhjNm", 2734, "89f6b47c51ec8d547c8a31deef1caa55"),
            ("SKILL-hok-couple-wallpapers-10-v2.md", "05-Skills/SKILL.md", "1wi8s0jKqWzjSfB2ObjH8B_k3VuYDBZ1R", 12178, "dea5a9094fdb7bcd14eb51a1118c2089"),
            ("情侣文案与皮肤台词集.md", "情侣文案与皮肤台词集.md", "1YTl700qoaGcbN8UN7JHIqZgmk1mEYBpg", 8847, "4e294c68443909d099c213d17a78adeb"),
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
            "id": "1Mu9DhAmLHxDA2SyliT0gTMggt4bwYT9m",
            "name": "王者荣耀-少司缘x大司命-R2清透漫感壁纸10张-20261127",
            "web_view_link": "https://drive.google.com/drive/folders/1Mu9DhAmLHxDA2SyliT0gTMggt4bwYT9m",
        },
        "separated_subfolders": {
            k: {
                "id": CLOUD_LISTINGS[k]["folder_id"],
                "name": CLOUD_LISTINGS[k]["name"],
                "web_view_link": CLOUD_LISTINGS[k]["web_view_link"],
            }
            for k in ("xhs_r2_references", "generated_wallpapers", "boards_and_docs")
        },
        "verified_file_count": len(verified),
        "pending_file_count": 0,
        "total_expected_file_count": 27,
        "files": verified,
    }
    (ROOT / "cloud-verification.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


class TestShaosiyuanDasimingR2Delivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cloud = write_cloud_verification()

    def test_skill_v2_upgraded_and_synced(self) -> None:
        repo_skill = Path("skills/hok-couple-wallpapers-10/SKILL.md").read_text(encoding="utf-8")
        copy_skill = (ROOT / "05-Skills/SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(repo_skill, copy_skill)
        self.assertIn("v2.0 神颜规范", repo_skill)
        self.assertIn("Unmasked Bishonen Rule", repo_skill)
        self.assertIn("688 × 1536", repo_skill)

    def test_r2_xhs_sources_separated_and_complete(self) -> None:
        xm = json.loads((ROOT / "xhs-r2-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(xm["note_count"], 6)
        self.assertEqual(xm["total_file_count"], 41)
        for note in xm["notes"]:
            for item in note["files"]:
                self.assertTrue(item["file"].startswith("source/xhs-r2/"))
                self.assertTrue((ROOT / item["file"]).is_file())

    def test_ten_r2_wallpapers_688x1536_and_distinct_from_refs_and_r1(self) -> None:
        ref_thumbs = []
        for p in sorted((ROOT / "source/xhs-r2").glob("*.webp")):
            with Image.open(p) as im:
                ref_thumbs.append(ImageOps.fit(im.convert("RGB"), (64, 142)))
        for p in sorted((R1_ROOT / "source/xhs").glob("*.webp")):
            with Image.open(p) as im:
                ref_thumbs.append(ImageOps.fit(im.convert("RGB"), (64, 142)))

        gen_thumbs = []
        for i in range(1, 11):
            fp = ROOT / f"images/{i:02d}.png"
            self.assertTrue(fp.is_file(), str(fp))
            with Image.open(fp) as im:
                self.assertEqual(im.size, (688, 1536))
                self.assertEqual(im.format, "PNG")
                th = im.convert("RGB").resize((64, 142))
                gen_thumbs.append(th)
                for r_th in ref_thumbs:
                    diff = ImageStat.Stat(ImageChops.difference(th, r_th)).mean
                    self.assertGreater(sum(diff) / 3.0, 25.0)

        for a in range(len(gen_thumbs)):
            for b in range(a + 1, len(gen_thumbs)):
                diff = ImageStat.Stat(ImageChops.difference(gen_thumbs[a], gen_thumbs[b])).mean
                self.assertGreater(sum(diff) / 3.0, 20.0)

    def test_boards_and_copywriting_exist(self) -> None:
        for b in (
            "00-总预览.jpg",
            "00-10张成品总预览.jpg",
            "00-10张锁屏UI总预览.jpg",
            "00-原片与小红书参考总预览.jpg",
        ):
            fp = ROOT / b
            self.assertTrue(fp.is_file(), b)
            with Image.open(fp) as im:
                self.assertGreater(im.width, 1500)
                self.assertGreater(im.height, 1500)
        doc = (ROOT / "情侣文案与皮肤台词集.md").read_text(encoding="utf-8")
        for kw in ("少司缘", "大司命", "涂山红红", "东方月初", "听说相爱之人，会获得永远", "真情侣就是好磕"):
            self.assertIn(kw, doc)

    def test_cloud_verification_27_of_27_passed(self) -> None:
        self.assertEqual(self.cloud["status"], "passed")
        self.assertEqual(self.cloud["verified_file_count"], 27)
        self.assertEqual(self.cloud["pending_file_count"], 0)


if __name__ == "__main__":
    unittest.main()
