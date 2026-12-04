from pathlib import Path
from PIL import Image, ImageDraw, ImageFont,ImageOps
import hashlib,json
R=Path(__file__).resolve().parent
font=ImageFont.truetype(str(R.parents[1]/'assets/fonts/cjk/NotoSansCJKsc-Regular.otf'),22)
b=Image.new('RGB',(1500,760),'#f5e9df');d=ImageDraw.Draw(b);rows=[]
for i,p in enumerate(sorted((R/'masters').glob('*.png'))):
 im=Image.open(p).convert('RGB');native=im.size
 # Contain, never crop ears or hands; square native sources get matching peach margins.
 def fit(size):
  c=Image.new('RGB',size,im.getpixel((0,0)));t=ImageOps.contain(im,size,Image.Resampling.LANCZOS);c.paste(t,((size[0]-t.width)//2,(size[1]-t.height)//2));return c
 small=fit((533,442));big=fit((4096,3397));small.save(R/'images'/p.name,optimize=True);big.save(R/'4k'/p.name,optimize=True)
 x=(i//2)*300;y=45+(i%2)*350;t=small.resize((290,240));b.paste(t,(x,y));d.text((x+5,y+250),p.stem,font=font,fill='#49372f')
 issue='待修：额外皇冠，不符合原IP' if i==3 else '目视同IP可辨识；有轻微生成差异，非像素级相同'
 if i==3:d.text((x+5,y+280),'待修：多画皇冠',font=font,fill='#b33030')
 rows.append(dict(file=p.name,pair=i//2+1,character='小文' if i%2==0 else '小感',native_size=native,chat_size=[533,442],export_4k=[4096,3397],md5=hashlib.md5((R/'images'/p.name).read_bytes()).hexdigest(),md5_4k=hashlib.md5((R/'4k'/p.name).read_bytes()).hexdigest(),review=issue))
d.text((15,8),'静态初稿 · 5组男女对应｜04小感比心待修皇冠',font=font,fill='#49372f');b.save(R/'00-男女对应总览.jpg',quality=94)
(R/'manifest.json').write_text(json.dumps(dict(count=10,approved_without_material_accessory_issue=9,pending=[4],background='opaque peach, NOT transparent',process='10 new AI generations; contain with matching background; Lanczos exports not native4K',files=rows),ensure_ascii=False,indent=2))
for row in rows:
 for folder,size in [('images',(533,442)),('4k',(4096,3397))]:
  with Image.open(R/folder/row['file']) as t:t.load();assert t.size==size
print('PASS20 independent files decode,size; 5 pairs; visual QA9 accepted with minor drift/1 pending crown')
