# 小文 × 小感 · 10 张双人合体情侣表情包（静态 + 动态 GIF）

> 本轮（Round 6）：两人**合在一起同框**的双人互动贴纸 —— 亲亲、抱抱、贴贴、击掌等 10 个全新动作，
> 全部 `1600×1600`（1:1）统一规格、图内零文字；并附 **10 张可直接使用的动态 GIF**（微信 240 版 + 高清 480 版）。

## 一、成品清单

### 1) 静态贴纸（10 张 · 1600×1600 PNG）

文件夹：`小文小感-10张双人合体表情包/`

| 序号 | 文件名 | 动作说明 |
|---|---|---|
| 01 | 01-亲亲贴贴冒爱心.png | 脸贴脸闭眼微笑，中间飘粉色小爱心 |
| 02 | 02-紧紧抱抱.png | 双臂环抱紧紧相拥，闭眼满足微笑 |
| 03 | 03-脸颊贴贴蹭.png | 脸颊贴脸蹭蹭，狐耳相触眯眼欢笑 |
| 04 | 04-击掌欢呼.png | 双手击掌碰中间，星星迸溅张嘴欢呼 |
| 05 | 05-十指相扣牵手.png | 十指相扣牵手并肩，温柔对视微笑 |
| 06 | 06-合体比心.png | 各出一只手在中间合成一颗大爱心 |
| 07 | 07-摸头杀.png | 男生轻摸女生头顶，女生闭眼脸红享受 |
| 08 | 08-背背抱抱.png | 女生从背后抱住男生，回头对视微笑 |
| 09 | 09-耳贴耳悄悄话.png | 女生凑耳边说悄悄话，男生惊喜微笑 |
| 10 | 10-一起跳跃.png | 双人腾空跳跃欢呼，星星与动态线环绕 |

另含总览图：`00-10张双人合体表情包总览.jpg`（2×5 排版，带文件名标注）。

### 2) 动态 GIF（21 个）

文件夹：`小文小感-10张双人合体动态GIF/`

- `01-…gif` … `10-…gif`：**480×480 高清版**（20 帧循环，约 2–2.7MB）—— 适合预览、Telegram、LINE。
- `01-…-240.gif` … `10-…-240.gif`：**240×240 微信版**（约 300–780KB，符合微信动态表情 `<1MB` 规范）—— 直接导入微信表情。
- `00-10张双人合体动态总览.gif`：10 张同屏跳动的动态总览（1000×400）。

每张 GIF 的动作与静态图一一对应（亲亲冒爱心、抱抱呼吸、贴贴蹭脸、击掌弹跳、牵手摇摆、比心脉动、摸头点头、背抱摇摆、悄悄话抖耳、一起跳跃）。

## 二、动态 GIF 是怎么做出来的（本轮实际用的方法）

本轮 **没有再消耗生图额度**，而是用程序化 2D 骨骼/网格动画把 10 张静态图变成动态 GIF
（`make_gifs.py`，PIL + numpy 实现），流程：

1. **主体抠图**：从画布边缘做洪泛填充，分离奶油底色与白色模切描边，得到带羽化透明通道的主体（RGBA）。
2. **动作绑骨**：给每个动作设计一个运动函数 —— 缩放脉动、左右摇摆、上下弹跳、点头、蹭脸平移，
   亲亲/击掌/跳跃额外叠加程序绘制的飘浮爱心与闪烁星星。
3. **逐帧渲染**：每张 20 帧（90ms/帧，约 1.8 秒循环），仿射变换（缩放/旋转/平移）逐帧合成。
4. **GIF 编码**：自适应 256 色调色板量化 + 循环播放，输出 480 与 240 两个尺寸。

> 优点：零额度、10 张全覆盖、动作可控、文件小、微信可直接用。
> 缺点：是“整图变形”而非逐帧重绘，手指/头发细节不会像手绘逐帧那样细腻 —— 这是 2D 网格动画的固有上限。

## 三、GitHub 上做动态表情包 / 动态 GIF 的开源项目（已核实）

### A. 一张图 → 一整套会动的表情包（最对口）

| 项目 | 星数 | 说明 |
|---|---|---|
| [fantuan-lab/animated-sticker-studio](https://github.com/fantuan-lab/animated-sticker-studio) | 78★ | Claude Code / Codex Skill：给一张角色图，自动生成微信/Telegram/LINE/Discord 动态表情包。含 `SKILL.md`、`scripts/{gen_atlas,cut_atlas,build_pack,sticker_core}.py`、`references/{manifest,phrases,platforms}.md`，用精灵图集（sprite atlas）+ 切片组装成包。 |
| [facebookresearch/AnimatedDrawings](https://github.com/facebookresearch/AnimatedDrawings) | 12.8k★ | Meta 官方：把 2D 角色绘画自动绑骨（rigging）成骨骼动画 —— 本轮“整图变形”方法的学术源头。 |

### B. AI 关键帧 + 光流插帧（更细腻，需要生图额度做关键帧）

| 项目 | 星数 | 说明 |
|---|---|---|
| [hzwer/ECCV2022-RIFE](https://github.com/hzwer/ECCV2022-RIFE) | 5.8k★ | 实时光流插帧：两张关键帧之间补中间帧，得到顺滑动画。 |
| [AaronFeng753/Waifu2x-Extension-GUI](https://github.com/AaronFeng753/Waifu2x-Extension-GUI) | 17.3k★ | 动漫图/GIF 超分（Real-ESRGAN / Real-CUGAN）+ RIFE 插帧一体工具。 |
| LivePortrait / ToonCrafter（社区） | — | 角色驱动动画 / 卡通视频生成，适合“会眨眼、会说话”的真人感动态。 |

> AI 关键帧玩法：先生成 A 帧（现有静态图），再用 `images=[A帧+参考图]` 生成 B 帧（动作变化版），
> 两帧之间用 RIFE 插帧补齐 —— 每张动态图约需 1 次生图额度。本轮已把 10 次额度全部用于静态图，
> 下一轮如需 AI 逐帧版，可按此流程逐张做。

### C. 逐帧手绘 / 精灵图制作

| 项目 | 星数 | 说明 |
|---|---|---|
| [aseprite/aseprite](https://github.com/aseprite/aseprite) | 41.3k★ | 经典像素/精灵动画编辑器，逐帧手绘表情包的行业标准。 |
| [NickeManarin/ScreenToGif](https://github.com/NickeManarin/ScreenToGif) | 28k★ | 录屏转 GIF、逐帧编辑、压缩一体。 |

### D. GIF 编码与平台转换

| 项目 | 星数 | 说明 |
|---|---|---|
| [ImageOptim/gifski](https://github.com/ImageOptim/gifski) | 5.7k★ | 高质量 GIF 编码器（libimagequant 调色板），2D 贴纸色彩不糊边。 |
| [SilverFeit/StikSound](https://github.com/SilverFeit/StikSound) | 321★ | 聊天贴纸工作室。 |
| [bodqhrohro/giftolottie](https://github.com/bodqhrohro/giftolottie) | 242★ | GIF → Telegram `.tgs`（Lottie）转换。 |

## 四、平台规格速查

| 平台 | 推荐尺寸 | 格式 | 体积 |
|---|---|---|---|
| 微信动态表情 | 240×240 | GIF | <1MB（本轮 240 版 300–780KB ✅） |
| Telegram 贴纸 | 512×512 | WebM / TGS | <512KB（WebM） |
| LINE 动态贴纸 | 240×240 | APNG/GIF | <1MB |
| 高清预览/存档 | 480×480 | GIF | 本轮约 2–2.7MB |

## 五、规格铁律（本轮遵守）

- 全部静态图 `1600×1600`（严格 1:1），主体占比与底色（`#FBEEE1` 暖奶白）统一，无一张大一张小。
- 图内零文字：动作词只出现在文件名中。
- 10 个动作全部全新：避开原 13 动作（开心大笑/挥手打招呼/比心/点头赞同/飞吻/眨眼/脸红/害羞捂脸/撒娇/困困揉眼/双人一起探头/双人碰头/双人贴贴微笑）与上一轮 10 个单人对应动作。
- 角色 IP 严格锚定 `skills/xiaowen-xiaogan-tongkuan/assets/{xiaowen,xiaogan,couple-wallpaper}.jpg`。

## 六、复现命令

```bash
.venv/bin/python deliveries/xiaowen-xiaogan-10-duo-stickers/package_duo.py  # 静态归一化 + 总览
.venv/bin/python deliveries/xiaowen-xiaogan-10-duo-stickers/make_gifs.py     # 动态 GIF
.venv/bin/python deliveries/xiaowen-xiaogan-10-duo-stickers/test_delivery.py # 规格自检
```
