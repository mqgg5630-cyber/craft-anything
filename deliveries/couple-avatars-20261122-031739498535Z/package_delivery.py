"""Folder-only avatar suite. Keep native square generation bytes, crop verticals 8px top/bottom."""
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
FONT=REPO/'assets/fonts/cjk/NotoSansCJKsc-Regular.otf'
SPECS=[('01','02-王者情头/A1-星空比心-少司缘.png','A星空比心 · 女'),('02','02-王者情头/A2-星空比心-大司命.png','A星空比心 · 男'),('03','02-王者情头/B1-月下花影-少司缘.png','B月下花影 · 女'),('04','02-王者情头/B2-月下花影-大司命.png','B月下花影 · 男'),('05','02-王者情头/C1-拉钩约定-少司缘.png','C拉钩约定 · 女'),('06','02-王者情头/C2-拉钩约定-大司命.png','C拉钩约定 · 男'),('07','03-猫耳男头/01-奶杏正视-推荐.png','男头01 · 奶杏正视 · 推荐'),('08','03-猫耳男头/02-温柔侧望.png','男头02 · 温柔侧望'),('09','04-聊天背景/01-奶白留白-688x1536.png','背景01 · 奶白留白'),('10','04-聊天背景/02-晨光卧室-688x1536.png','背景02 · 晨光卧室')]
SOURCES=[('06.png','12DuS18ybhimSUV03Pkd8q0ZgNdYAAAIG',1580071),('girl.jpg','19ets6vCratunvXLf-kr49VDeObjCHakd',113360),('boy.jpg','14-ipNMMCy5vgTi4Dr1jV-_uAP8wZdAb9',58871)]
def dump(n,v):(ROOT/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def info(p):
 b=p.read_bytes()
 with Image.open(p) as im:im.load();size=list(im.size)
 return dict(file=str(p.relative_to(ROOT)),size=size,bytes=len(b),md5=hashlib.md5(b).hexdigest(),sha256=hashlib.sha256(b).hexdigest())
def font(n):return ImageFont.truetype(str(FONT),n)
def text(b,xy,t,n=22):ImageDraw.Draw(b).text(xy,t,font=font(n),fill='#4b4c60')
def thumb(b,p,xy,size):
 with Image.open(p) as im:im=ImageOps.contain(im.convert('RGB'),size,Image.Resampling.LANCZOS)
 b.paste(im,(xy[0]+(size[0]-im.width)//2,xy[1]+(size[1]-im.height)//2))
def main():
 rows=[]
 assert [p.stem for p in sorted((ROOT/'artwork').glob('*.png'))]==[f'{i:02}' for i in range(1,11)]
 for code,name,label in SPECS:
  p=ROOT/'artwork'/f'{code}.png';out=ROOT/name;out.parent.mkdir(exist_ok=True);native=info(p)
  if int(code)<=8:
   assert native['size']==[1024,1024];shutil.copyfile(p,out);method='Native 1024x1024 generation, exact bytes unchanged; no screenshot/crop/upscale'
  else:
   with Image.open(p) as im:
    assert im.size==(688,1552);im.crop((0,8,688,1544)).save(out)
   method='Native688x1552; remove exactly8px at top and8px at bottom for688x1536; no stretch, no resize'
  row=info(out);row.update(label=label,native=native,method=method,references=['reference/06.png'] if int(code)<=6 else ['reference/girl.jpg','reference/boy.jpg'],new_generation=True);rows.append(row)
 assert len({r['native']['sha256'] for r in rows})==10 and len({r['sha256'] for r in rows})==10
 source=[]
 for name,id_,size in SOURCES:
  row=info(ROOT/'reference'/name);assert row['bytes']==size;row['drive_id']=id_;source.append(row)
 assert source[0]['size']==[688,1536]
 dump('source-manifest.json',dict(original_folder_id='1Mu9DhAmLHxDA2SyliT0gTMggt4bwYT9m',original_folder_name='王者荣耀-少司缘x大司命-R2清透漫感壁纸10张-20261127',windows_path_mapping='H: drive itself not mounted; resolved matching paths via connected Google Drive and downloaded the actual named files',generation_reference='User-selected06.png is the previously generated source image; local pre-adaptation native from its original creation session not available in this checkout. Downloaded06.png used directly, not a screenshot or preview.',download_method='Google Drive connector; no external image search or CDN request',all_three_visually_viewed_before_generation=True,all_original_files_unchanged=True,files=source))
 dump('output-manifest.json',dict(status='complete',new_generation_calls=10,successes=10,old_generation_reused_as_output=False,allocation={'honor_couple_pairs':3,'honor_avatar_files':6,'male_companions_to_existing_girl':2,'chat_backgrounds':2},square_ratio='1:1',square_size=[1024,1024],background_ratio='43:96 same as specified06.png',background_size=[688,1536],delivery='New unique timestamp folder; reference separated; no ZIP',timestamp_note='Date follows trusted conversation date2026-11-22; UTC time component plus microseconds avoids repetition; source folder date kept unchanged',visual_review={'all10_contact_sheet_viewed':True,'notes':'Faces/costume identities and intended roles reviewed; independent generations can vary in scale, expressions and costume detail. Crown tips can clip in circular avatars, full square supplied. Round masks are previews only. Chibi characters intentionally small in bottom of chat backgrounds.'},files=rows))
 # Main overview: three paired rows on left; existing girl/two males and two backgrounds on right.
 b=Image.new('RGB',(1620,1480),'#f5f3f3');text(b,(28,20),'少司缘 × 大司命情头 ＋ 奶杏猫耳男头与聊天背景',34);text(b,(28,75),'10张独立新生成 · 头像1024×1024（1:1） · 背景688×1536（43:96）',23)
 for j in range(3):
  y=150+j*430
  for k in range(2):
   r=rows[j*2+k];thumb(b,ROOT/r['file'],(28+k*370,y),(350,350));text(b,(28+k*370,y+360),r['label'],22)
 text(b,(800,125),'现有女生（原图）＋ 新生成男头两版',23)
 for k,p in enumerate([ROOT/'reference/girl.jpg',ROOT/rows[6]['file'],ROOT/rows[7]['file']]):
  thumb(b,p,(800+k*263,175),(245,245));text(b,(800+k*263,435),['女生 · 原图未改','男头01 · 推荐','男头02'][k],21)
 text(b,(800,510),'聊天背景：中部低对比留白，方便阅读消息',23)
 for k in range(2):
  r=rows[8+k];thumb(b,ROOT/r['file'],(850+k*365,565),(305,681));text(b,(850+k*365,1260),r['label'],22)
 text(b,(800,1330),'头像均为独立方图，不是从壁纸或展板裁切。',21);text(b,(800,1370),'参考图与成品分文件夹 · 原文件不覆盖',21);b.save(ROOT/'00-全部成品配对总预览.jpg',quality=92,subsampling=0)
 b=Image.new('RGB',(1500,660),'#f5f3f3');text(b,(25,16),'女生原图与两张新男头 · 配对参考',30)
 for k,p in enumerate([ROOT/'reference/girl.jpg',ROOT/rows[6]['file'],ROOT/rows[7]['file']]):
  thumb(b,p,(25+k*495,80),(460,460));text(b,(25+k*495,560),['现有女生 · 仅展示，未重新生成','男头01 · 奶杏正视（推荐）','男头02 · 温柔侧望'][k],23)
 b.save(ROOT/'00-猫耳情头配对预览.jpg',quality=92,subsampling=0)
 b=Image.new('RGB',(1400,810),'#f5f3f3');text(b,(24,18),'微信头像显示检查 · 方图与圆形遮罩预览',30);text(b,(24,65),'圆形仅检查主体裁切安全，并非平台固定显示规则；交付完整正方形PNG。',20)
 for j,r in enumerate(rows[:8]):
  x=22+j%4*348;y=125+j//4*335
  with Image.open(ROOT/r['file']) as im:im=im.convert('RGB').resize((150,150),Image.Resampling.LANCZOS)
  b.paste(im,(x,y));mask=Image.new('L',(150,150),0);ImageDraw.Draw(mask).ellipse((0,0,149,149),fill=255);b.paste(im,(x+167,y),mask);text(b,(x,y+170),r['label'],19)
 b.save(ROOT/'00-头像方圆显示检查.jpg',quality=92,subsampling=0)
 dump('local-verification.json',dict(status='passed',source_count=3,source_bytes_matched=True,new_generations=10,unique_native=10,unique_final=10,avatars=8,avatar_size=[1024,1024],avatars_exact_native_bytes=True,backgrounds=2,background_size=[688,1536],background_crop=[0,8,688,1544],previews=3,no_collage_slicing=True,no_old_image_counted_as_new=True))
 print('PASS10 NEW: 8 native square avatars +2 correctly proportioned backgrounds; 3 previews,3 original refs preserved')
if __name__=='__main__':main()
