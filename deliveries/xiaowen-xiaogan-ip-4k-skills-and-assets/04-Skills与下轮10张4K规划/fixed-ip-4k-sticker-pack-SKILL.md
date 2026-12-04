---
name: fixed-ip-4k-sticker-pack
description: 基于固定角色IP参考照（如 `xiaowen.jpg` 小文与 `xiaogan.jpg` 小感）制作多场景真4K无字白边透明底表情包（2048×2048 RGBA PNG）、3840×3840 4K贴纸图鉴及微信 240×240 / 512×512 动态表情GIF时使用。
---

# 固定角色 IP 多场景真 4K 表情包与动态贴纸生成（`fixed-ip-4k-sticker-pack`）

## 适用场景与痛点解决

针对已有固定角色设定图（如灰棕发橘白狐耳男生 **小文** `xiaowen.jpg`、金发空气刘海白橘狐耳女生 **小感** `xiaogan.jpg`、双人被窝定稿图 `couple-wallpaper.jpg`），需要持续扩展多场景单人/双人表情包（日常打工、干饭奶茶、贴贴抱抱、晚安被窝、节日庆祝、委屈哄人等）并保证**不换脸、不换发型狐耳、不改柔和水彩日漫风、且达到真 4K 级印刷/高清屏清晰度**。

### 对旧版九宫格切图流程的三大核心升级

1. **废除「单张九宫格切出 `533×442` 小图」的低清做法，升级为「逐张独立单图精绘 + 4K 神经超分」**：
   - 旧流程在一张图里挤入 3×3 九格并裁去底部 17% 标签带，导致单张贴纸仅剩 `436×315`～`533×442` 像素且下巴/衣领易被截断。
   - **v1.0 4K 新规**：每次调用 `generate_image` **只生成 1 张完整半身/全身 Q 版贴纸原画**（遵循每轮最多 10 张的生图预算，一轮即可产出 10 张高精度多场景贴纸），再经 `RealESR-AnimeVideo-v3` 4× 二次元神经网络超分输出 **`2048 × 2048` 4K 级单张母版**与 **`3840 × 3840` 4K 总图鉴**。
2. **真 `RGBA` 透明通道模切白边（告别实心米色/白色方框背景）**：
   - 旧贴纸为 `RGB` 模式，四角带 `(253, 240, 226)` 暖米色或纯白实心矩形底，发到深色聊天背景会出现突兀方框。
   - 调用 `scripts/remaster_4k_stickers.py` 自动从四角执行颜色距离泛洪连通域分割 + 边缘抗锯齿羽化，**完整保留角色外圈可爱模切白边（Die-Cut White Border），同时将外部背景彻底转为 `Alpha = 0` 全透明通道**。
3. **恪守无字贴纸铁律 + 一键合成微信官方规格动态表情 GIF**：
   - 画面内部**严禁绘制任何中英文字母或气泡字**；情绪语义仅体现在文件名与标题（如 `双人被窝抢奶茶.png`）。
   - 脚本自动基于 4K 透明贴纸合成 Q 弹呼吸缩放、歪头晃耳、手绘水彩爱心飘浮等微动效，导出符合微信表情开放平台与聊天直发标准的 **`240 × 240`（`< 500 KB`）与 `512 × 512` 透明/浅底动态 GIF**。

---

## GitHub 开源生态最佳实践吸收（详见调研报告）

本 Skill 融合以下 GitHub 开源项目与 Agent `SKILL.md` 的工程范式：
- **Agent 贴纸技能结构**：参考 `iamvista/line-sticker-maker-skill`（贴纸情绪矩阵规划与平台规格校验）、`nexu-io/openmotion`（`gif-sticker-maker/SKILL.md` 弹性关键帧曲线）与 `WoYun520/gif-factory`（循环帧率与调色板防抖动优化）。
- **多主体固定 IP 一致性锚定**：单双人参考条件遵循 `bytedance/UNO`（ICCV 2025 多主体一致性条件注入）、`VectorSpaceLab/OmniGen` 与 `cubiq/ComfyUI_IPAdapter_plus` 原则——每次生图固定直传原始定稿图 `[xiaowen.jpg, xiaogan.jpg]`，**严禁把上一张生成的 Q 版衍生图递归当下一张参考图（防止五官逐代漂移）**。
- **高精度抠图与超分**：结合漫水连通域模切算法（或本地安装 `danielgatis/rembg` `isnet-anime` 动漫分割权重）与 `xinntao/Real-ESRGAN`（`RealESR-AnimeVideo-v3` ONNX）二次元超分。

---

## 标准执行步骤

### 1. 锁定角色 IP 锚点（严禁漂移）
读取 `assets/IP-xiaowen-xiaogan.md` 与 `source/` 中的原始定稿图：
- **小文（男）**：灰棕色蓬松凌乱短发 + 橘白狐狸耳朵（耳尖暖橘、耳内白绒）+ 温柔微困灰蓝眼眸；
- **小感（女）**：暖金色柔顺长发 + 空气刘海 + 白橘狐狸耳朵 + 浅琥珀灰绿大眼与淡粉腮红；
- **锁死画风**：柔和水彩感日系治愈动漫 Q 版（2～2.5 头身半身/全身模切贴纸，外带干净纯白贴纸描边，纯色高对比干净浅背景以便零残边透明抠图，**图内零文字**）。

### 2. 多场景 10 张 4K 贴纸矩阵生成（每轮 10 张额度）
读取 `references/next-turn-10-4k-plan.json`，逐张调用 `generate_image`（单人传对应定稿图，双人同框同时传 `[xiaowen.jpg, xiaogan.jpg, couple-wallpaper.jpg]`），生成 10 张原生高精度贴纸原画至 `artwork-native/`，逐张用 `read_file` 人工核验狐耳颜色、发色、手部五指与无文字状态。

### 3. 运行 4K 神经超分透明模切与微信动态 GIF 管线
```bash
.venv/bin/python skills/fixed-ip-4k-sticker-pack/scripts/remaster_4k_stickers.py \
  --input deliveries/<slug>/artwork-native \
  --output-4k-png deliveries/<slug>/stickers-4k-rgba \
  --output-wechat-gif deliveries/<slug>/stickers-wechat-gif \
  --size 2048
```
产出：
- `stickers-4k-rgba/*.png`：`2048 × 2048` 真 4K 级 `RGBA` 透明底白边贴纸；
- `stickers-wechat-gif/*.gif`：`240 × 240` 微信即发动态表情包；
- `00-4K贴纸图鉴-3840x3840.png`：超清 4K 收藏级贴纸大图鉴。
