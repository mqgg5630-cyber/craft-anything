import unittest,json,hashlib
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parent
class DeliveryTest(unittest.TestCase):
 def test_count_pairs_and_hashes(self):
  m=json.loads((R/'manifest.json').read_text());self.assertEqual(m['count'],10)
  for pair in range(1,6):self.assertEqual([r['character'] for r in m['files'] if r['pair']==pair],['小文','小感'])
  for row in m['files']:
   for folder,size,key in [('images',(533,442),'md5'),('4k',(4096,3397),'md5_4k')]:
    p=R/folder/row['file']
    with Image.open(p) as im:im.load();self.assertEqual(im.size,size)
    self.assertEqual(hashlib.md5(p.read_bytes()).hexdigest(),row[key])
 def test_pending_is_not_hidden(self):
  m=json.loads((R/'manifest.json').read_text());self.assertEqual(m['pending'],[4]);self.assertIn('皇冠',m['files'][3]['review'])
 def test_skills_installed(self):
  base=R.parents[1]/'.agents/skills'
  for n in ['geying-character-skill','manman-ai-sticker','gif-sticker-skill']:
   self.assertTrue((base/n/'SKILL.md').is_file());self.assertTrue((base/n/'LICENSE').is_file())
if __name__=='__main__':unittest.main()
