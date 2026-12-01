---
name: hok-couple-mobile-wallpaper-10
description: Download individual Honor of Kings (王者荣耀) partner wallpapers from pvp.qq.com/web201605/wallpaper.shtml by official hero couple & couple-skin relationships, verify distinct solo splash artwork, and fuse each pair into a clean 9:20 (1080x2400, Tom & Jerry mobile screen ratio) unified vertical couple wallpaper with separated source/output folders, 09:41 lockscreen previews, comparison boards, and MD5-verified Drive delivery.
---

# 王者荣耀情侣合体手机壁纸 10 张全流程 Skill (`hok-couple-mobile-wallpaper-10`)

## 适用场景
当用户要求从王者荣耀官网壁纸站 `https://pvp.qq.com/web201605/wallpaper.shtml` 按**英雄情侣关系（官配 CP）**与**情侣皮肤关系**分别下载男女双方各自单独的官方壁纸（如 `少司缘` 与 `大司命`），并将每一对的两张横版单人原片融合重绘为一张竖版手机情侣合体壁纸（适配 `9:20 = 0.4500` 猫和老鼠手机屏比例，即 `1080×2400`）时使用本流程。

## 关键踩坑与技术要点
1. **官网壁纸接口与高清直链还原**：
   - 壁纸页 `wallpaper.shtml` 后端分页接口为 `https://apps.game.qq.com/cgi-bin/ams/module/ishow/V1.0/query/workList_inc.cgi`（`activityId=2735`, `iAMSActivityId=51991`, `iListNum=20`, 共约 50 页）。
   - 对 `sProdName` 与 `sProdImgNo_{2..8}` 执行 URL 解码，并将末尾缩略图后缀 `/200` 替换为 `/0`（同时将 `http://` 升级为 `https://`），优先选取 `sProdImgNo_6`（`1920×1080`）。
   - 注意 `sProdName` 同时存在 `英雄-皮肤`（如 `少司缘-聆愿之祝`）与反向 `皮肤-英雄`（如 `人鱼之歌-朵莉亚`）及早期纯皮肤名（如 `紫霞仙子`、`至尊宝`），匹配器需同时支持正反向与精确单名兜底；若个别新英雄默认原画未入 `ishow` 列表（如 `海诺-命运之引`），回退至官网英雄详情高清原画 `https://game.gtimg.cn/images/yxzj/img201606/skin/hero-info/{ename}/{ename}-bigskin-{idx}.jpg`。
2. **双人共用同一张原画的自动去重校验 (`MAD >= 8.0`)**：
   - 官网近年部分情侣皮肤（如 `涂山红红/东方月初`、`心动手记`、`如梦令`、`默契交锋`、`时之祈愿`、`音你心动`、`鹤归松栖`）男女条目挂载的是**完全同一张双人横版原画**（`MAD = 0.0`）。
   - 下载器必须计算配对原片的缩略图像素均值绝对差 `MAD`，仅保留 `MAD >= 8.0` 的**真正独立双单人原片**组合（例如 `少司缘·聆愿之祝 + 大司命·肃归之戈`、`露娜·紫霞仙子 + 孙悟空·至尊宝`、`王昭君·凤凰于飞 + 李白·凤求凰`、`大乔·挚爱花嫁 + 孙策·挚爱之约` 等）。
3. **去除官网角标与单场景自然融合**：
   - `ishow` 横版壁纸左上角带有金色 `王者荣耀` 标志。重绘竖版合体手机壁纸时须传入该对情侣的 `[女方原片, 男方原片]` 作为参考图，严格保留官方五官、发型、服饰、武器与灵宠细节，在**同一完整浪漫竖版场景**中自然互动（严禁上下拼接分屏），顶部预留约 `28%` 干净天空给锁屏时钟，且**严禁出现任何游戏 Logo、文字或水印**。
4. **严格适配猫和老鼠 `9:20` 手机屏幕比例且原片与成品严格分离**：
   - 成品统一使用等比 `Lanczos` 缩放 + 极窄居中裁切输出为 `1080×2400`（`width/height = 0.4500`，严禁非等比拉伸）。
   - 官方原片固定保存在 `source/`（20 张，MD5/SHA256 全程零修改），无 UI 成品保存在 `images/`（10 张），`09:41` 展示性锁屏预览保存在 `lockscreen-previews/`（10 张），并生成 3 张总预览与原片对照大图。

## 标准执行步骤
1. 配置 `couple-seed.json`（至少准备 18–20 组候选情侣以自动跳过共用同图皮肤），在受限网络环境下通过锁分支 GitHub Actions 运行 `tools/wallpaper-job/download_hok_couples_0ca6.py` 下载 20 张独立原片并生成 `source-manifest.json`。
2. 逐张目视检查 20 张官方原片，确认角色与皮肤准确无误。
3. 逐对调用图像生成工具（传入对应男女 2 张原片参考图），生成 10 张竖版合体原画 `artwork/01.png`–`10.png` 并逐张目视质检五官、手部结构与无水印状态。
4. 运行 `package_delivery.py` 生成 `images/01.jpg`–`10.jpg`（`1080×2400`）、`lockscreen-previews/01.jpg`–`10.jpg`、`00-10张成品总预览.jpg`、`00-20张官方原片与10张合体成品对照总预览.jpg`、`00-10张锁屏UI总预览.jpg`、`output-manifest.json` 与 `.local/delivery-bundles/hok-couples-mobile-10.zip`。
5. 运行单元测试与交付校验脚本（`test_hok_couples_0ca6.py` + `test_delivery.py`），并将原片与成品分目录上传至 Google Drive，逐文件核验云端 `md5Checksum` 与字节数。
