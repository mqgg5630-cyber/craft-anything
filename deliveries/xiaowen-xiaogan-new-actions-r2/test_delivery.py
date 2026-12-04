from pathlib import Path
import json,hashlib,unittest
from PIL import Image
R=Path(__file__).resolve().parent
class DeliveryTest(unittest.TestCase):
 def test_ten_uniform_outputs(self):
  m=json.loads((R/'manifest.json').read_text());self.assertEqual(m['count'],10)
  self.assertEqual(len(list((R/'images').glob('*.png'))),10)
  for row in m['files']:
   with Image.open(R/'images'/row['file']) as im:im.load();self.assertEqual(im.size,(1136,944))
   self.assertEqual(row['native_size'],[1136,944]);self.assertEqual(hashlib.md5((R/'images'/row['file']).read_bytes()).hexdigest(),row['md5'])
   self.assertEqual(row['target_head_anchor'],[568,90,680])
   self.assertLessEqual(row['uniform_scale'],1.04)
  self.assertEqual(len(set(row['md5'] for row in m['files'])),10)
 def test_five_complementary_pairs(self):
  m=json.loads((R/'manifest.json').read_text())
  for p in range(1,6):self.assertEqual([row['character'] for row in m['files'] if row['pair']==p],['小文','小感'])
  for row in m['files']:
   self.assertFalse(any(a in row['file'] for a in ['飞吻','比心','挥手','大笑','点头']))
if __name__=='__main__':unittest.main()
