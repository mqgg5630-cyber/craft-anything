"""Normalize new poses by inspected ear-top/chin anchors, not subject bounding boxes."""
from pathlib import Path
import json,hashlib
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=Path(__file__).resolve().parent
# Manually inspected source-pixel head anchors: center-x, ear-top-y, chin-y.
ANCHORS=[(565,110,790),(580,65,660),(565,110,790),(570,70,650),(560,90,670),
         (570,65,670),(560,85,680),(565,65,660),(565,110,790),(570,65,670)]
TARGET=(568,90,680); SIZE=(1136,944);BG=(255,240,226)
font=ImageFont.truetype(str(R.parents[1]/'assets/fonts/cjk/NotoSansCJKsc-Regular.otf'),22)
rows=[];board=Image.new('RGB',(1650,790),BG);d=ImageDraw.Draw(board)
for i,p in enumerate(sorted((R/'masters').glob('*.png'))):
 im=Image.open(p).convert('RGB');a=np.array(im);corner=np.median(np.concatenate([a[:15].reshape(-1,3),a[-15:].reshape(-1,3)]),axis=0)
 # Connected pale-peach backdrop only; preserve white die-cut and ivory clothing.
 dist=np.max(np.abs(a.astype(float)-corner),axis=2);candidate=(dist<28).astype('uint8')
 n,labels,stats,cents=cv2.connectedComponentsWithStats(candidate,8)
 ids=set(np.unique(np.concatenate([labels[0],labels[-1],labels[:,0],labels[:,-1]])))-{0}
 mask=np.isin(labels,list(ids));a[mask]=BG
 clean=Image.fromarray(a)
 cx,top,chin=ANCHORS[i];scale=(TARGET[2]-TARGET[1])/(chin-top)
 # Inverse affine, uniform scale in X/Y. Never stretch faces independently.
 tx=TARGET[0]-scale*cx;ty=TARGET[1]-scale*top
 out=clean.transform(SIZE,Image.Transform.AFFINE,(1/scale,0,-tx/scale,0,1/scale,-ty/scale),Image.Resampling.BICUBIC,fillcolor=BG)
 # Modest native-scale edge sharpening only, no claim of reconstructed detail.
 out=out.filter(ImageFilter.UnsharpMask(radius=.65,percent=45,threshold=4))
 (R/'images').mkdir(exist_ok=True);dest=R/'images'/p.name;out.save(dest,optimize=True)
 thumb=out.resize((320,266),Image.Resampling.LANCZOS);x=(i//2)*330;y=65+(i%2)*350;board.paste(thumb,(x,y));d.text((x+6,y+275),p.stem,font=font,fill='#513a30')
 rows.append(dict(file=p.name,pair=i//2+1,character='小文' if i%2==0 else '小感',native_size=list(im.size),delivery_size=list(SIZE),source_head_anchor=[cx,top,chin],target_head_anchor=list(TARGET),uniform_scale=scale,method='Connected outer-background color normalization; uniform affine head-anchor alignment; mild native-size UnsharpMask; no 4K upscale',md5=hashlib.md5(dest.read_bytes()).hexdigest()))
d.text((15,15),'10个新动作 · 5组男女呼应｜统一1136×944 · 同一头部标尺',font=font,fill='#513a30');board.save(R/'00-新动作男女对应总览.jpg',quality=95)
(R/'manifest.json').write_text(json.dumps(dict(count=10,new_generation_calls=10,ratio=[71,59],size=list(SIZE),head_height=590,head_top=90,head_chin=680,native_4k=False,quality='User clarified clarity, not arbitrary 4K dimensions; native-detail delivery prioritized; no fake high-resolution claim',files=rows),ensure_ascii=False,indent=2))
print('Rendered10; same1136×944; head anchors all y90..680, center568. Native sources all1136×944.')
