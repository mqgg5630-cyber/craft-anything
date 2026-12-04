from pathlib import Path
import unittest,json,hashlib
from PIL import Image
R=Path(__file__).resolve().parent
class DeliveryTest(unittest.TestCase):
 def test_ten_native_square_images(self):
  m=json.loads((R/'manifest.json').read_text());self.assertEqual(m['count'],10);self.assertFalse(m['couple'])
  self.assertEqual(len(list((R/'images').glob('*.png'))),10)
  self.assertEqual(len(set(x['md5'] for x in m['files'])),10)
  for row in m['files']:
   p=R/'images'/row['file']
   with Image.open(p) as im:im.load();self.assertEqual(im.size,(1024,1024))
   self.assertEqual(hashlib.md5(p.read_bytes()).hexdigest(),row['md5'])
 def test_original_references(self):
  m=json.loads((R/'manifest.json').read_text())
  for row in m['source_files']:
   self.assertEqual(hashlib.md5((R/'source'/row['name']).read_bytes()).hexdigest(),row['md5'])
if __name__=='__main__':unittest.main()
