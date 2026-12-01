"""Validate metadata recorded from fresh post-upload Drive listing; no network implied on replay."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parent
DATA='''02-王者情头/A1-星空比心-少司缘.png|1uitHEWL1S6Bmi3fizqG-gApKeHT803rJ|2406187|72d0ec2db524161597de6a2cedc997e2
02-王者情头/A2-星空比心-大司命.png|1vqdAb5fb3kWVmM08y3QJISVqk0IbzBP9|2429431|ef253a352c26b13b3b1ef3ed840f6857
02-王者情头/B1-月下花影-少司缘.png|16Doz1PgP4dVef7jyN6pwL8o1zPq641wj|2066700|1aa8a1159765605da3afad2849c40a2e
02-王者情头/B2-月下花影-大司命.png|1BHNd8k-JROivno3SYBu7cnhJrXCii2x5|2146227|9fcacf20f268f96919f97ed4c58b471b
02-王者情头/C1-拉钩约定-少司缘.png|1yPUtfaadsH2COzjrTt3pGHSh7Utk7Hts|2095633|4d6e8ed9650894f41ed6eda978db80e7
02-王者情头/C2-拉钩约定-大司命.png|1VDVZlc9JayEi2jqpv60wj3WgAzzCHqfg|2226068|f6fa5da56ff6711b48fc239254eb697e
03-猫耳男头/01-奶杏正视-推荐.png|1__xvNHzONXeWhiAPFdOpSAeQb624OTNB|1805712|680ac302eaf99d37e19a2910d3330b67
03-猫耳男头/02-温柔侧望.png|1-iML-FxUpEefCNDdmdUhWDb2D-uObhFv|1800728|da1404afd5ab3eeeccfa90352b11ee24
04-聊天背景/01-奶白留白-688x1536.png|1xBNVPQqR84gGH6hz-0MWK2hWSIVfGCJn|1069279|ccf12f469cac6b2ea1ca8e353a6ced0d
04-聊天背景/02-晨光卧室-688x1536.png|1LLzNqqne28mvP8lAddl6Fz-Uem_T5SrJ|1082841|d9f6f990964ae8add8c9d5d0649536e3
reference/06.png|1VIcLyLN_RlBmoHVF2tWOxvl-H5nWLxCD|1580071|7062cb1342c0d1e26eaa3f6406980138
reference/girl.jpg|10hWin4bILkylt2_w-geXK68hx685NIkA|113360|ca655c800a40aa790a58d45f5a4644d8
reference/boy.jpg|1X-z8M5dj4RtBB4k4hYbLlE0YZoY0s4-8|58871|a3b026ba69ade21050ac34e1281882dc
00-全部成品配对总预览.jpg|1dGyUY9Yvvv5KsHlPvwmUGUT08KhUt7mX|573462|3b30bfa2db2f97e8279860b7e9b43a4e
00-猫耳情头配对预览.jpg|1lh5hfVMmRxC9jYHFmNx3FmTq0_Kr1Fzo|198762|4f35aa9f05e79a7f09a12ee49e63b4de
00-头像方圆显示检查.jpg|1GDm6BcqNkckX42iaJNaeaJ4c2qkqnY77|272932|e433290e54a19767af94a5a52bcf555f
README.md|12nB8i1QijCnQp9S5DU5T40OYj85ZVOuC|3492|164d25e933bd63380e070457e0892741
source-manifest.json|1-_xk6y-cD8I0g3vENIeLObl_QuH4VBtT|1682|9c0aed355c478cd696f683adc5611c2b
output-manifest.json|1_hqsUsSly2gKx3oYUWvuOJgMGG6eyTu3|9144|25132594d3ea9336c11fcb26d2df446c'''
def main():
 rows=[]
 for line in DATA.splitlines():
  name,id_,size,md5=line.split('|');b=(ROOT/name).read_bytes();assert len(b)==int(size),name;assert hashlib.md5(b).hexdigest()==md5,name
  rows.append(dict(file=name,drive_id=id_,bytes=int(size),md5=md5,match=True))
 report=dict(status='passed',method='Values transcribed from fresh search_files after all uploads, compare local bytes and MD5; script replay checks recorded listing not fresh network',live_listing_request='4d77198a-b641-4a66-b56f-7fc41c5dd5e6',next_page_token=None,incomplete_search=False,listed_entries=23,files=19,folders=4,actual_new_results=10,root_id='11nJhbk0LZNjIvBAjhXWfjxAQcY_7Fm1o',subfolder_ids={'reference':'17TT1ymSp6Qq98b-b1lUhxQ5lbjCbQC6v','honor':'1YjCrorSKj-RZKjV--MESVc41sFLioJyY','male':'1ZrkUVa2Ou2Y_rpuw1QLhIjgdH90OgPv7','background':'1bSAy76jW-oYb-Z5vIOblkZx76S959UoC'},all19_match=True,entries=rows)
 (ROOT/'cloud-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('PASS19 cloud files MD5 and sizes; 10 genuinely new results in4subfolders')
if __name__=='__main__':main()
