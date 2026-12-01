import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

import download_xhs_r2_0695


class TestXhsR2Downloader(unittest.TestCase):
    def test_refuses_outside_github_actions(self) -> None:
        with patch.dict(os.environ, {"GITHUB_ACTIONS": "false"}, clear=False):
            with self.assertRaises(RuntimeError):
                download_xhs_r2_0695.main()

    def test_seed_and_manifest_verified(self) -> None:
        repo = Path(__file__).resolve().parents[2]
        r2 = repo / "deliveries" / "shaosiyuan-dasiming-mobile-10-r2"
        seed = json.loads((r2 / "xhs-r2-seed.json").read_text(encoding="utf-8"))
        manifest = json.loads((r2 / "xhs-r2-manifest.json").read_text(encoding="utf-8"))

        self.assertEqual(len(seed["xhs_reference_notes_r2"]), 6)
        self.assertEqual(manifest["note_count"], 6)
        self.assertEqual(manifest["total_file_count"], 41)
        for note in manifest["notes"]:
            self.assertGreater(note["downloaded_count"], 0)
            for item in note["files"]:
                fp = r2 / item["file"]
                self.assertTrue(fp.is_file(), f"Missing {fp}")
                self.assertEqual(fp.stat().st_size, item["bytes"])


if __name__ == "__main__":
    unittest.main()
