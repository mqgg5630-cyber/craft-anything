# 王者荣耀官方 CP 与情侣皮肤 · 10 张 9:20 合体手机壁纸

从王者荣耀官网壁纸库（`pvp.qq.com/web201605/wallpaper.shtml`）选取 **10 组官方 CP / 情侣皮肤**，
将每组男女主角的**官方单人壁纸**融合成一张竖版双人合体插画，再统一规范化为手机壁纸
**9:20（宽高比 0.45）· 1080×2400**，并附带 09:41 锁屏 UI 预览与对照总预览板。

> 比例来源：与「猫和老鼠」系列交付一致的手机屏比例 **9:20**（`width / height = 0.45000`）。

## 10 组官方 CP

| # | 女主角 · 皮肤 | 男主角 · 皮肤 | 官方原片 | 合体成品（无 UI） | 锁屏预览 |
|---|---|---|---|---|---|
| 01 | 少司缘 · 聆愿之祝 | 大司命 · 肃归之戈 | `source/01-female-shaosiyuan.jpg`、`source/01-male-dasiming.jpg` | `images/01.jpg` | `lockscreen-previews/01.jpg` |
| 02 | 朵莉亚 · 人鱼之歌 | 海诺 · 命运之引 | `source/02-female-duoliya.jpg`、`source/02-male-hainuo.jpg` | `images/02.jpg` | `lockscreen-previews/02.jpg` |
| 03 | 露娜 · 紫霞仙子 | 孙悟空 · 至尊宝 | `source/03-female-luna.jpg`、`source/03-male-sunwukong.jpg` | `images/03.jpg` | `lockscreen-previews/03.jpg` |
| 04 | 王昭君 · 凤凰于飞 | 李白 · 凤求凰 | `source/04-female-wangzhaojun.jpg`、`source/04-male-libai.jpg` | `images/04.jpg` | `lockscreen-previews/04.jpg` |
| 05 | 孙尚香 · 时之恋人 | 刘备 · 时之恋人 | `source/05-female-sunshangxiang.jpg`、`source/05-male-liubei.jpg` | `images/05.jpg` | `lockscreen-previews/05.jpg` |
| 06 | 花木兰 · 水晶猎龙者 | 兰陵王 · 暗隐猎兽者 | `source/06-female-huamulan.jpg`、`source/06-male-lanlingwang.jpg` | `images/06.jpg` | `lockscreen-previews/06.jpg` |
| 07 | 安琪拉 · 心灵骇客 | 亚瑟 · 心灵战警 | `source/07-female-anqila.jpg`、`source/07-male-yase.jpg` | `images/07.jpg` | `lockscreen-previews/07.jpg` |
| 08 | 瑶 · 遇见神鹿 | 云中君 · 纤云弄巧 | `source/08-female-yao.jpg`、`source/08-male-yunzhongjun.jpg` | `images/08.jpg` | `lockscreen-previews/08.jpg` |
| 09 | 大乔 · 挚爱花嫁 | 孙策 · 挚爱之约 | `source/09-female-daqiao.jpg`、`source/09-male-sunce.jpg` | `images/09.jpg` | `lockscreen-previews/09.jpg` |
| 10 | 云缨 · 燎原之心 | 赵怀真 · 自在之心 | `source/10-female-yunying.jpg`、`source/10-male-zhaohuaizhen.jpg` | `images/10.jpg` | `lockscreen-previews/10.jpg` |

- 官方原片共 **20 张**（`source/`，逐张视觉核验，字节级哈希见 `source-manifest.json`）。
- 原生合体插画共 **10 张**（`artwork/01.png`–`10.png`，688×1536）。
- 规范化成品 **10 张**（`images/01.jpg`–`10.jpg`，1080×2400，无任何 UI / Logo / 水印）。
- 锁屏 UI 预览 **10 张**（`lockscreen-previews/01.jpg`–`10.jpg`，1080×2400，09:41 示意界面）。

## 预览板

| 文件 | 内容 |
|---|---|
| `00-10张成品总预览.jpg` | 10 张合体成品总览（1860×1802） |
| `00-20张官方原片与10张合体成品对照总预览.jpg` | 20 张官方原片 ↔ 10 张合体成品逐组对照（1952×3064） |
| `00-10张锁屏UI总预览.jpg` | 10 张锁屏 UI 预览总览（1860×1802） |

## 目录结构

```text
deliveries/hok-couples-mobile-10/
├── README.md                              本说明
├── 全流程与交付索引.md                     全流程记录与文件索引
├── couple-seed.json                       10 组 CP 种子配置（官方壁纸 URL / ishow ID）
├── source-manifest.json                   20 张官方原片来源与哈希（字节级核验）
├── download-status.json                   Actions 下载状态
├── source/                                20 张官方原片（未改动）
├── artwork/                               10 张原生竖版合体插画（688×1536）
├── images/                                10 张 1080×2400 合体成品（无 UI）
├── lockscreen-previews/                   10 张 09:41 锁屏 UI 预览
├── 00-*.jpg                               3 张总预览板
├── package_delivery.py                    规范化 / 预览板 / 清单 / 打包脚本
├── test_delivery.py                       自动化验证测试
├── output-manifest.json                   输出清单（尺寸 / 哈希 / 场景说明）
├── local-verification.json                本地验证结果
├── bundle-verification.json               本地 ZIP 包验证结果
└── cloud-verification.json                Google Drive 云端 MD5 / 大小核验结果
```

## 规格与处理

- **目标比例**：9:20（0.45），目标尺寸 **1080×2400**。
- **规范化方式**：原生插画（688×1536，比例 0.44792）等比放大 1.569767× 至 1080×2411，
  再居中裁去 11px 竖向边缘（上 5px / 下 6px），**零拉伸、零横向裁剪**。
- **画面要求**：上部约 28% 保留干净天空（锁屏时钟区），无「王者荣耀」Logo、无水印、无 UI 元素。
- **原片筛选**：部分官方情侣皮肤共用同一张双人立绘（如涂山红红/东方月初、如梦令等），
  本项目以视觉差异（MAD ≥ 8.0）过滤，只保留男女主角**各自独立单人壁纸**的组合。

## 验证

```bash
PYTHONPATH=tools/wallpaper-job .venv/bin/python -m unittest \
  test_hok_couples_0ca6 deliveries/hok-couples-mobile-10/test_delivery.py -v
```

- `test_delivery.py`：核验 20 张原片哈希与成品分离、9:20 尺寸、10 组唯一性、预览板与 ZIP 包一致性。
- `local-verification.json`：本地验证汇总（20 原片 / 10 CP / 10 成品 / 10 锁屏预览，全部通过）。
- `cloud-verification.json`：云端文件 MD5 与大小逐一比对结果。

## Google Drive 交付

- 根文件夹「王者荣耀情侣合体手机壁纸_10张_9比20」：
  https://drive.google.com/drive/folders/1U6WgVSCnPxuHX1m2OoRmBdn9zfdOFIPU
  - `01-官方原片单独壁纸_20张`（20 张原片）
  - `02-合体手机壁纸无UI_10张_1080x2400`（10 张成品 + 成品总预览板）
  - `03-合体手机壁纸锁屏UI预览_10张`（10 张锁屏预览 + 锁屏总预览板）
  - 根目录：3 张总预览板、`source-manifest.json`、`output-manifest.json`、`README.md`、`全流程与交付索引.md`

## 复现

可复用的端到端流程已沉淀为技能：`skills/hok-couple-mobile-wallpaper-10/SKILL.md`
（官网壁纸检索 → 共享立绘过滤 → 双人融合 → 9:20 规范化 → 锁屏预览 → 打包与云端核验）。
