from pathlib import Path
import json,unittest,hashlib
from PIL import Image
ROOT=Path(__file__).resolve().parent
class DeliveryTest(unittest.TestCase):
 def setUp(self):self.m=json.loads((ROOT/'output-manifest.json').read_text())
 def test_counts(self):
  self.assertEqual(self.m['new_generation_calls'],10);self.assertEqual(self.m['successes'],10);self.assertEqual(len(self.m['files']),10)
 def test_unique(self):
  self.assertEqual(len({r['sha256'] for r in self.m['files']}),10);self.assertEqual(len({r['native']['sha256'] for r in self.m['files']}),10)
 def test_native_square_exact(self):
  for r in self.m['files'][:8]:
   self.assertEqual((ROOT/r['file']).read_bytes(),(ROOT/r['native']['file']).read_bytes())
   with Image.open(ROOT/r['file']) as im:self.assertEqual(im.size,(1024,1024))
 def test_background_crop(self):
  for r in self.m['files'][8:]:
   with Image.open(ROOT/r['file']) as im,Image.open(ROOT/r['native']['file']) as native:
    self.assertEqual(im.size,(688,1536));self.assertEqual(im.tobytes(),native.crop((0,8,688,1544)).tobytes())
 def test_source_and_hashes(self):
  source=json.loads((ROOT/'source-manifest.json').read_text());self.assertEqual(len(source['files']),3)
  for r in source['files']+self.m['files']:
   b=(ROOT/r['file']).read_bytes();self.assertEqual(len(b),r['bytes']);self.assertEqual(hashlib.sha256(b).hexdigest(),r['sha256'])
 def test_cloud(self):
  c=json.loads((ROOT/'cloud-verification.json').read_text());self.assertEqual(c['files'],19);self.assertTrue(c['all19_match']);self.assertIsNone(c['next_page_token'])
  for r in c['entries']:
   b=(ROOT/r['file']).read_bytes();self.assertEqual(len(b),r['bytes']);self.assertEqual(hashlib.md5(b).hexdigest(),r['md5'])
if __name__=='__main__':unittest.main()
