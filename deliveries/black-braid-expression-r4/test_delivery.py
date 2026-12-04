"""File integrity checks; these do not certify visual identity fidelity."""
import hashlib
import json
from pathlib import Path
import unittest
import zipfile
from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


class DeliveryTests(unittest.TestCase):
    def test_images(self):
        rows = json.loads((ROOT / 'manifest.json').read_text())
        self.assertEqual(len(rows), 10)
        self.assertEqual(len({r['md5'] for r in rows}), 10)
        for row in rows:
            path = ROOT / 'images' / row['name']
            with Image.open(path) as image:
                image.load()
                self.assertEqual(image.size, (1024, 1024))
            self.assertEqual(hashlib.md5(path.read_bytes()).hexdigest(), row['md5'])

    def test_skill_sync_and_references(self):
        for rel in ['SKILL.md', 'references/identity.jpg', 'references/style-layout.jpg']:
            expected = (ROOT / 'skill' / rel).read_bytes()
            self.assertEqual(expected, (REPO / 'skills/fixed-ip-black-braid-girl' / rel).read_bytes())
            self.assertEqual(expected, (REPO / '.agents/skills/fixed-ip-black-braid-girl' / rel).read_bytes())
        with zipfile.ZipFile(ROOT / 'fixed-ip-black-braid-girl-skill.zip') as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(len(archive.namelist()), 3)

    def test_cloud_integrity(self):
        report = json.loads((ROOT / 'cloud-verification.json').read_text())
        self.assertEqual(report['fresh_listing_count'], 16)
        self.assertIsNone(report['next_page_token'])
        self.assertFalse(report['incomplete_search'])
        for row in report['files']:
            self.assertEqual(hashlib.md5((ROOT / row['local_path']).read_bytes()).hexdigest(), row['cloud_md5'])


if __name__ == '__main__':
    unittest.main()
