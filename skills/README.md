# 仓库可复用图片与多模态 Skills 索引

| 用户意图 | Skill | 前置条件 | 默认输出规格 |
|---|---|---|---|
| 给小红书链接，复刻10张 | [xhs-link-recreate-10](xhs-link-recreate-10/SKILL.md) | 解析笔记 → 下载原片 → 解码看图 | 10张同系列独立壁纸（原片与结果严格分目录） |
| 给一张图，扩展多终端完整套装 | [one-reference-suite](one-reference-suite/SKILL.md) | 定位原图 → 核对身份画风 | 10用途全套无UI原画及UI导出（09可可晚安灯串为聊天默认） |
| 指定王者荣耀CP，生成10张真4K超清浪漫壁纸及文案 | [hok-couple-wallpapers-10](hok-couple-wallpapers-10/SKILL.md) | 考据背景与全皮肤 → 核验尺寸基准图 → 视觉质检防雷同 | 指定CP的10张 **`1810×4096` 真4K超清壁纸**（对齐 `couple-wallpaper.jpg` `905:2048` 比例 + `RealESR-AnimeVideo-v3` 二次元神经超分）+ 4K锁屏预览 + 文案集 |
| 基于固定角色IP（如 `小文×小感`）制作真4K无字透明底多场景表情包与微信动态GIF | [fixed-ip-4k-sticker-pack](fixed-ip-4k-sticker-pack/SKILL.md) | 锁定角色定稿图（`xiaowen.jpg` + `xiaogan.jpg`）→ 逐张单图精绘（禁九宫格低清切图）→ 4K超分透明抠图 | **`2048×2048` 4K级RGBA白边透明贴纸PNG** + 微信 `240×240` 动态GIF + `3840×3840` 4K贴纸图鉴 |
| 基于固定角色IP（如 `小文×小感`）生成角色一致视频与微动漫短片 | [fixed-ip-4k-anime-video](fixed-ip-4k-anime-video/SKILL.md) | 锁定角色资产与画风 → 路由开源SOTA视频模型或本机零API 4K微动漫合成器 | 开源 `Wan2.2`/`ToonCrafter`/`LivePortrait`/`AniSora` 工作流 + 本机零403限制 **4K竖屏多幕动态漫短片（MP4）** |
| 小文×小感专属IP同款生成与1600×1600统一情侣对应表情包（v2.0） | [xiaowen-xiaogan-tongkuan](xiaowen-xiaogan-tongkuan/SKILL.md) | 锁定 `assets/{xiaowen,xiaogan,couple-wallpaper}.jpg` → 零文字单张精绘 → 男女头成对呼应新动作 | **`1600×1600`（1:1）统一比例无字Q版情侣对应静态表情包**（单文件夹整洁归档）+ 同款周边与视频 |

所有 Skill 均严格遵循：**输入原片与生成成品物理分目录存放、禁止非等比拉伸、诚实披露模型原生分辨率与二次元神经超分分辨率、每轮交付使用全新本地与云盘目录**。
