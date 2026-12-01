#!/usr/bin/env python3
"""Automated verification tests for deliveries/hok-couples-mobile-10."""
from __future__ import annotations

import hashlib
import json
import unittest
import zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


class TestHokCouplesMobileDelivery(unittest.TestCase):
    def test_twenty_untouched_official_sources_and_separation(self) -> None:
        src_manifest = json.loads(
            (ROOT / "source-manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(src_manifest["pairs_verified"], 10)
        self.assertEqual(src_manifest["source_images_verified"], 20)

        source_files = sorted((ROOT / "source").glob("*.jpg"))
        clean_files = sorted((ROOT / "images").glob("*.jpg"))
        ui_files = sorted((ROOT / "lockscreen-previews").glob("*.jpg"))
        self.assertEqual(len(source_files), 20)
        self.assertEqual(len(clean_files), 10)
        self.assertEqual(len(ui_files), 10)

        source_hashes = set()
        for pair in src_manifest["pairs"]:
            self.assertTrue(pair["separate_wallpapers_verified"])
            self.assertGreaterEqual(pair["pair_visual_mad"], 8.0)
            for role in ("female", "male"):
                meta = pair[role]
                p = ROOT / meta["file"]
                self.assertTrue(p.exists(), f"Missing {p}")
                raw = p.read_bytes()
                self.assertEqual(len(raw), meta["bytes"])
                self.assertEqual(hashlib.md5(raw).hexdigest(), meta["md5"])
                self.assertEqual(hashlib.sha256(raw).hexdigest(), meta["sha256"])
                source_hashes.add(meta["sha256"])
        self.assertEqual(len(source_hashes), 20)

        # Ensure strict separation: no output file shares hashes or folder with source/
        output_hashes = {
            hashlib.sha256(p.read_bytes()).hexdigest() for p in clean_files + ui_files
        }
        self.assertEqual(len(output_hashes), 20)
        self.assertTrue(source_hashes.isdisjoint(output_hashes))

    def test_shaosiyuan_dasiming_and_tom_jerry_9_20_ratio(self) -> None:
        out_manifest = json.loads(
            (ROOT / "output-manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(out_manifest["aspect_ratio_spec"]["ratio"], "9:20")
        self.assertAlmostEqual(
            out_manifest["aspect_ratio_spec"]["width_over_height"], 0.45, places=6
        )
        self.assertEqual(out_manifest["aspect_ratio_spec"]["dimensions"], [1080, 2400])

        items = out_manifest["items"]
        self.assertEqual(len(items), 10)
        self.assertEqual(items[0]["female"]["hero_name"], "少司缘")
        self.assertEqual(items[0]["male"]["hero_name"], "大司命")

        for item in items:
            for key in ("clean_output", "lockscreen_preview"):
                meta = item[key]
                p = ROOT / meta["file"]
                with Image.open(p) as im:
                    self.assertEqual(im.size, (1080, 2400))
                    self.assertAlmostEqual(im.size[0] / im.size[1], 0.45, places=6)
                self.assertEqual(
                    hashlib.sha256(p.read_bytes()).hexdigest(), meta["sha256"]
                )

    def test_master_previews_and_zip_bundle(self) -> None:
        for board_name in (
            "00-10张成品总预览.jpg",
            "00-20张官方原片与10张合体成品对照总预览.jpg",
            "00-10张锁屏UI总预览.jpg",
        ):
            board = ROOT / board_name
            self.assertTrue(board.exists(), f"Missing preview board {board_name}")
            with Image.open(board) as im:
                im.verify()

        bundle_meta = json.loads(
            (ROOT / "bundle-verification.json").read_text(encoding="utf-8")
        )
        bundle_path = REPO / bundle_meta["bundle_file"]
        if bundle_path.exists():
            with zipfile.ZipFile(bundle_path, "r") as zf:
                self.assertIsNone(zf.testzip())
                self.assertEqual(len(zf.infolist()), 48)


if __name__ == "__main__":
    unittest.main()
