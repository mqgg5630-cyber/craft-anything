---
name: fixed-ip-4k-anime-video
description: 基于固定角色IP设定照（如 `xiaowen.jpg` 小文与 `xiaogan.jpg` 小感）制作角色长相100%一致的动态视频、微动漫与漫剧短片时使用；同时提供开源GPU模型（Wan2.2/ToonCrafter/LivePortrait/AniSora/FramePack）路由方案与零API限制本机4K微动漫合成器。
---

# 固定角色 IP 生成角色一致视频与 4K 微动漫短片（`fixed-ip-4k-anime-video`）

## 核心目标

解决「用两张固定角色照片（`xiaowen.jpg` + `xiaogan.jpg`）生成长相、发型、狐耳与柔和水彩日漫风 **100% 不崩坏** 的动态视频与多幕漫剧」难题，兼顾 **本地/云端 GPU 开源大模型管线** 与 **无视频 API 权限（如 `403` 地区限制）下的本机高质量 2D 动态漫合成管线**。

---

## 三级技术路由架构（按硬件与环境自动匹配）

### 路线 A：双关键帧二次元手绘补间动画（角色一致性最高 · 首推漫剧方案）
- **核心开源仓库**：
  - `Doubiiu/ToonCrafter`（`6,078★`，SIGGRAPH Asia）：专为 **2D 卡通/日漫** 设计的生成式首尾帧插帧模型。输入两张同角色不同动作图（例如 `双人一起探头` → `双人碰头` → `双人贴贴微笑`，或下一轮生成的两张 4K 漫剧分镜），自动生成丝滑手绘中间帧（耳朵抖动、眨眼、靠近贴脸），**因为首尾帧均已锁定原角色，彻底杜绝中途换脸**。
  - `Wan-Video/Wan2.2`（`19,170★`）与 `Wan-Video/Wan2.1`（`17,560★`）的 **`FLF2V-14B`（First-Last-Frame-to-Video）** 与 **`I2V`（Image-to-Video）** 模块：支持 720p/1080p 高动态二次元图生视频，配合 `RealESR-AnimeVideo-v3` 超分直达 4K。
  - `bilibili/Index-anisora`（`2,555★`）：哔哩哔哩开源的**二次元动漫专用视频生成大模型**，针对日系/国创清透动漫笔触深度调优，不会把水彩日漫渲染成真人 3D 质感。

### 路线 B：单张固定立绘实时表情/眨眼/口型驱动（Live2D 级零崩坏方案）
- **核心开源仓库**：
  - `pkhungurn/talking-head-anime-3-demo`（`1,050★`，THA3）：专为**单张二次元半身透明 PNG（如 `小感比心-body.png`）**设计的神经网络骨骼表情驱动器，可直接控制眨眼、瞳孔转动、脸红微笑、歪头呼吸与上身微动。
  - `KlingAIResearch/LivePortrait`（`19,674★`）与 `Zejun-Yang/AniPortrait`（`5,010★`）：支持用一段真人微表情或语音驱动单张角色肖像（`xiaowen.jpg` / `xiaogan.jpg`），实现说话、挑眉、眨眼与点头互动。
  - `lllyasviel/FramePack`（`17,419★`）：仅需 **6GB 显存** 即可从单张固定角色原图生成 30～60 秒长镜头视频，具备强抗漂移上下文压缩机制。

### 路线 C：零外部 API、无惧 `403` 地区限制的本机 2D 多幕动态漫引擎（开箱即跑）
- 当运行环境无独立 GPU 或云端 `generate_video` 受地区限制时，不再局限于单调的静态图 `zoompan` 慢推镜，而是调用本 Skill 自带的 `scripts/synthesize_4k_ip_anime.py`：
  1. 先用 `RealESR-AnimeVideo-v3` 将 `couple-wallpaper.jpg`、`xiaowen.jpg`、`xiaogan.jpg` 与多张无字贴纸超分并提取 `RGBA` 透明角色偶（Puppet Sprites）；
  2. 为左右角色图层独立施加 **2D 弹性呼吸缩放（Squash & Stretch）、微幅歪头互动靠近、手绘水彩爱心粒子、柔焦樱瓣/星尘光斑与多幕剧场转场**；
  3. 严格对齐 `couple-wallpaper.jpg` 的 `905 : 2048` 竖屏比例（输出 `1080 × 2444` 30fps 高码率流畅成片 + `1810 × 4096` 4K 封面海报），并无损混流原视频立体声暖心 BGM（含淡入淡出包络）。

---

## 全流程 AI 漫剧编排 `SKILL.md` 协同建议

若要将「小文 ♥ 小感」做成连续多集恋爱日常漫剧，可组合 GitHub 高星漫剧工作流：
1. **剧本与分镜拆解层**：采用 `zenstory-ai/drama-skills`（`5,379★`）或 `lixiaoxiao9888-create/manju-laoli-skill`（`3,622★`）的「资产五道锁 + 画风锁」规范，将日常小故事拆为每集 6～10 个固定景别镜头；
2. **无限画布与资产管理层**：本地桌面端可部署 `HBAI-Ltd/Toonflow-app`（`23,651★`）或 `xuanyustudio/LocalMiniDrama`（`2,605★`），将 `xiaowen.jpg` 与 `xiaogan.jpg` 注册为全局锁定角色卡；
3. **4K 关键帧生成与超分层**：使用本仓库 `fixed-ip-4k-sticker-pack` + `hok-couple-wallpapers-10/scripts/upscale_4k_anime.py` 先生成每幕真 4K 首尾关键帧，再交由 `ToonCrafter` / `Wan2.2-FLF2V` 或本机 `synthesize_4k_ip_anime.py` 成片。
