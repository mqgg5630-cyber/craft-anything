# 小王子浪漫短句 · 第七轮
10张新AI画作（不是第六轮旧图换字），三张原始笔记图片作为参考。
原生母图全部688×1552；交付1810×4096，精确沿用云盘couple-wallpaper.jpg的905:2048比例。
处理为微量中心裁切适配+Pillow Lanczos放大，中文最终尺寸排版；非原生4K，放大不增加真实绘画细节。
images/有10张独立PNG；masters/保留原生图；总览只用于挑选。
技能已写入4K要求并保持两份旧Skill用途独立，新增固定IP Skill。

云端目录：https://drive.google.com/drive/folders/1_288YuczSp7PQJhgF8mwdg8UubEb4icw
为控制本轮Git补丁体积，原生母图另存为无损WebP归档到 native-archive/（像素不变）；工作区masters/原始PNG保留但不重复提交。

---

# 小文/小感固定IP：GitHub方案核查

## 结论
首选「角色DNA与多参考约束 → 10张独立4K母版 → 小尺寸贴纸兼容导出」；视频另走「批准关键帧 → 图生视频 → 多帧身份验收」，不把Skill当视频模型。
本轮没有生成小文小感新图或新视频，未安装/运行第三方仓库，以下仅核查公开README、SKILL及目录树（快照保存在同目录）。原作者示例成功不等于我们已跑通。许可证与模型权重许可、API费用须在安装前再逐项审计。

## 候选对比（GitHub原文来源）
|仓库|实际类型与核查内容|适用性/限制|
|---|---|---|
|[baicuya/geying-character-skill](https://github.com/baicuya/geying-character-skill)|根目录确有SKILL.md；Character DNA、锁定身份与叙事变项、三视图、表情、分镜与视频关键帧连续性|最适合统筹小文小感固定IP。但这是提示与验收工作流，不是模型，不保证绝对一致，也不能单独渲染视频。|
|[aimanplay/manman-ai-sticker](https://github.com/aimanplay/manman-ai-sticker)|根目录确有SKILL.md；角色设定→精灵帧→透明GIF/APNG；README标注Python/Pillow/numpy，导出480/240|适合后续动态表情流水线。默认非4K，需改为4K独立母版+聊天兼容版。它的品牌卡、ZIP、多格精灵图、去水印环节不能直接照搬：用户要独立图，不主动加品牌；不得去第三方版权标记；当前图片工具一图一作，不生成拼图。|
|[Hejunlong27/gif-sticker-skill](https://github.com/Hejunlong27/gif-sticker-skill)|根目录确有SKILL.md；透明循环GIF，512默认；另有关键帧工作流，明确整图形变不算关节动作|适合借鉴循环/对齐/关键帧验收。不能把512导出叫4K；其默认ZIP与网格流程不替代用户所需独立PNG。|
|[HVision-NKU/StoryDiffusion](https://github.com/HVision-NKU/StoryDiffusion)|模型研究实现，不是Skill；README描述consistent self-attention、SD1.5/SDXL、连贯图片与图到视频两阶段|适合研究同一角色跨场景/漫画叙事；目前未验证其双人动漫参考保真效果，不能保证照片一键锁脸。|
|[Wan-Video/Wan2.1](https://github.com/Wan-Video/Wan2.1)|视频基础模型仓库，不是Skill；包含图生视频路线|用于已批准的小文小感关键帧后续短视频。需模型权重/GPU资源；本轮没有下载权重或推理。不能声称原生4K或双人零漂移。|
|[PKU-YuanGroup/ConsisID](https://github.com/PKU-YuanGroup/ConsisID)|身份保持视频模型，不是Skill；README明确human identity|主要人类身份方向；不能据此保证兽耳动漫双人保真，作为备选研究，不是本项目首选。|

## 已查看用户参考
- couple-wallpaper.jpg：905×2048；小文左、小感右，被子探头，奶白细腻动漫风，非Q版贴纸。
- xiaowen.jpg：1386×1279；灰棕发、灰蓝眼、三角兽耳，连帽衣。
- xiaogan.jpg：1080×1080；浅金发齐刘海、灰绿眼、三角兽耳。
- 双人贴贴微笑.png、 小文飞吻.png、 小感飞吻-body.png：已下载查看，奶油Q版、白描边；body版实际为1600方图半身构图，不能因文件名就称全身参考。
- xiaowen-xiaogan-dongtai-01.mp4：已下载，1080×1920，约16.4秒。抽看第0、2、8、15秒：可见双人探头后切换单人特写、上下模糊填充；这些样本不足以证明肢体动画或逐帧身份稳定，不把剪辑特写当完整角色动画。未完成逐帧分析。
- 用户列举28项在前序云盘查询中全部找到，本轮只下载以上7项，不声称全部已看。

## 下一轮10张建议
1小文挥手，2小文比心，3小文困困揉眼，4小感飞吻，5小感害羞，6小感开心，7双人贴贴，8雨中共伞，9厨房合作，10星空并肩。
表情图优先Q版奶油白描边；场景图沿用原壁纸细腻动漫风，不随机变媒介。每张传对应原始参考与同类别表情参考，双人必须两份参考同时提供。文字后期排版，透明背景要检查实际alpha，不能把白底当透明。
方形母版4096×4096、指定手机比例1810×4096；工具不支持原生4K则提前明确限制并标注实际原生尺寸/放大方法。视频/GIF另做兼容规格，不强行4K GIF造成文件过大。固定IP Skill已新建，且与XHS复刻和多设备全套Skill保持独立。

## 元数据许可标记
GitHub元数据当前标注：三个Skill均MIT；StoryDiffusion、ConsisID、Wan2.1均Apache-2.0。此为仓库标记，未完成依赖/训练素材/模型权重/示例肖像许可审计，不能等同所有资产可无条件商用。
