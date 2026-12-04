"""New R7 paintings -> exact-ratio long-edge 4096 exports, honest Lanczos upscale."""
from pathlib import Path
import json, hashlib
from PIL import Image, ImageOps, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent
FONT=ROOT.parents[1]/'assets/fonts/cjk/NotoSansCJKsc-Regular.otf'
quotes=['星光是你','月下有你','与你同游','梦里相拥','偏爱予你','暮色共你','一眼心动','晨光与你','相拥岁月','一路有你']
out=ROOT/'images';out.mkdir(exist_ok=True)
board=Image.new('RGB',(1500,1500),'#16242b');d=ImageDraw.Draw(board)
d.text((25,14),'小王子 · 新作十张｜1810×4096 放大导出版',font=ImageFont.truetype(str(FONT),26),fill='#ffe3ab')
records=[]
for i,q in enumerate(quotes,1):
 p=ROOT/'masters'/f'{i:02}.png'
 if not p.exists(): p=ROOT/'native-archive'/f'{i:02}.webp'
 im=Image.open(p).convert('RGB');size=im.size
 # Exact aspect via minimal symmetric crop; never anisotropic stretch.
 im=ImageOps.fit(im,(1810,4096),Image.Resampling.LANCZOS,centering=(.5,.5))
 dr=ImageDraw.Draw(im);f=ImageFont.truetype(str(FONT),66)
 dr.text((905,1450),q,font=f,anchor='mt',fill='#ffe4ad',stroke_width=2,stroke_fill='#5e534c')
 dest=out/f'{i:02}-{q}.png';im.save(dest,optimize=True)
 records.append(dict(file=str(dest.relative_to(ROOT)),quote=q,native_size=list(size),export_size=list(im.size),method='center aspect fit + Pillow Lanczos resampling; not native 4K; Chinese text rendered at export size',md5=hashlib.md5(dest.read_bytes()).hexdigest()))
 thumb=im.copy();thumb.thumbnail((275,625));x=18+(i-1)%5*298;y=65+(i-1)//5*710
 board.paste(thumb,(x,y));d.text((x,y+635),f'{i:02} {q}',font=ImageFont.truetype(str(FONT),23),fill='#ffe3ab')
board.save(ROOT/'00-十张总览.jpg',quality=94)
(ROOT/'manifest.json').write_text(json.dumps(dict(new_paintings=10,native_4k=False,reference_ratio=[905,2048],output_size=[1810,4096],files=records),ensure_ascii=False,indent=2))
assert len(set(r['md5'] for r in records))==10
for r in records:
 with Image.open(ROOT/r['file']) as im: im.load();assert im.size==(1810,4096);assert im.width*2048==im.height*905
print('PASS: 10 distinct decodable exact-ratio exports. Native paintings 688×1552; Lanczos export 1810×4096.')
