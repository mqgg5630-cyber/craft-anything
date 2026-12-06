# 小文小感 · 双人合体表情包 第三套（21–30）：静态 + 4K + 动态 GIF

本轮新动作：小文吃饼饼、小感吃玉米、小感打小文、小感嘟嘴，再加 6 个同样调皮的互动。
**本轮交付 21–29 共 9 张**。30 号「一起吃面条」被生图内容过滤拦下，本轮的生图额度用完了，下轮补上。

| # | 动作 | 画面 | 动态 |
|---|---|---|---|
| 21 | 小文吃饼饼 | 小文双手捧大饼干，啃成仓鼠脸；小感在旁边馋 | nod 点头嚼嚼 |
| 22 | 小感吃玉米 | 小感横抱玉米，打字机式地啃；小文帮她擦掉脸上的玉米粒 | shake_head 左右啃 |
| 23 | 小感打小文 | 小感鼓着脸用小拳拳连捶；小文抱头求饶，哭笑不得 | stomp 跺脚连捶 |
| 24 | 小感嘟嘴 | 小感嘟嘴要亲亲；小文脸红冒烟 | lean 凑过去 |
| 25 | 弹脑门 | 小文坏笑着弹小感脑门；小感捂着额头泪汪汪 | startle 吓一跳 |
| 26 | 揪狐狸耳朵 | 小感揪小文的狐狸耳朵还吐舌头；小文哎哟 | wiggle 扭扭 |
| 27 | 吹泡泡糖 | 小文吹出大泡泡；小感伸手指要去戳破 | breathe 泡泡鼓起 |
| 28 | 挠痒痒 | 小文挠小感痒痒；小感笑出眼泪 | tremble 笑到发抖 |
| 29 | 背对背哼 | 背对背抱臂扭头哼一声，又偷偷瞄对方 | sway 哼哼摇摆 |
| 30 | 一起吃面条 | 待下轮生成 | — |

## 文件夹

| 文件夹 | 规格 |
|---|---|
| `小文小感-双人合体表情包-第三套/` | 1600×1600 标准版 PNG（由 4K 母版缩小，比直接放大原图更清晰） |
| `小文小感-双人合体表情包-第三套-铺满版/` | 1600×1600，人物铺满画面 |
| `小文小感-双人合体表情包-第三套-4K/` | **4096×4096 4K 铺满版**，JPG 质量 95 |
| `小文小感-双人合体动态GIF-第三套/` | `generic/` 320×320（每张小于 1 MB）；`wechat/` 240×240（每张 ≤ 500 KB，另有封面、缩略图、图标）；`预览.html`；`总览-第三套动态.gif` |

## 4K 是怎么做的

- 生图模型原生输出 1024×1024。4K 版先用 **RealESR-AnimeVideo-v3**（[xinntao/Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) 的二次元模型，ONNX 版本）做 4× 神经超分，分块无缝拼接，再统一底色并裁成铺满构图。
- 超分器代码在仓库的 `skills/hok-couple-wallpapers-10/scripts/upscale_4k_anime.py`。
- 神经超分能把线条变锐利，但**不会凭空画出原图里没有的笔触细节**。

## 动态 GIF 是怎么做的

继续用上一轮的 [fantuan-lab/animated-sticker-studio](https://github.com/fantuan-lab/animated-sticker-studio)（MIT），副本在 `skills/animated-sticker-studio/`：抠出透明精灵，配上程序化整体动作（带挤压回弹），再按平台规格检查。`report.json` 里 `failing` 和 `pack_issues` 都是空的。
本套只有一张关键帧（本轮额度都用来画静态图了），所以是整张图在动，没有换姿势。

## 重新生成

```bash
python package_duo3.py      # 超分出 4K，生成三个静态版本和 output-manifest.json
python gif_prepare.py       # 抠图得到 gif-src/sprites/，并写出 gif-src/manifest.json
(cd gif-src && python ../../../skills/animated-sticker-studio/scripts/build_pack.py manifest.json out \
    --font ../../../assets/fonts/cjk/NotoSansCJKsc-Regular.otf --jobs 2)
python gif_finalize.py      # 复制成品，生成总览 GIF
python test_delivery.py
```
