---
name: fixed-ip-black-braid-girl
description: 以《需要复刻.jpg》锁定黑发星星耳饰女孩的IP结构，参考《复刻成这种风格.jpg》的水彩笔触、布局与丰富背景，制作独立表情图。适用于用户要求固定原IP、换表情或动作，不适用于情侣IP。
---

# 黑发星星女孩：固定IP与丰富表情

> **用户最新纠正：以下双图风格迁移流程已停用。两张原图是两个独立复刻对象，不是身份图与风格图。以后黑发女孩只参考《需要复刻.jpg》本身；棕发蓝衣女孩只参考《复刻成这种风格.jpg》本身，不能串IP。下面内容仅保留作历史记录，不应继续执行其混合双参考要求。**

## 目标与边界
- 身份唯一基准是《需要复刻.jpg》。用户要求原IP一模一样，不能把“同类可爱女孩”视为达标。
- 《复刻成这种风格.jpg》只提供画材、布局和背景，绝不提供人物五官、发型、衣服或身材。
- 每次生成必须实际传入两张参考图，身份图在前；不得仅靠文字描述或上一轮生成图递归作参考，避免累计漂移。
- 这是可复用的生成/质检操作指南，不是训练权重、LoRA或像素锁定器，不能保证模型严格复制。未通过同一性复核须说明，不能声称“完全一致”。

## 参考文件
相对本 Skill 目录：
- `references/identity.jpg`：原始身份图，1279×1280；MD5 `65b94611360c480802c6740861493407`。
- `references/style-layout.jpg`：原始风格布局图，1280×1300；MD5 `64c0de2a580aea084db643e329834d04`。
项目原路径分别是 `google_drive/需要复刻.jpg` 和 `google_drive/复刻成这种风格.jpg`。打包/云盘交付应带上两张参考文件，不能只交一个失效路径的文档。

## 不可漂移的身份锚点
1. **眼睛**：竖长灰黑色圆角长条/胶囊轮廓，内部近乎平涂颗粒灰，顶部很小的三角白高光；倾斜上眼线和少量外眼睫。不是圆瞳、不是棕色虹膜、不是多层高光大圆眼。保持原图眼距、眼位和倾斜关系。
2. **刘海和头发**：黑色厚重整体发帽，前额是少量宽而完整的不对称刘海束，不是细碎齐刘海；画面右侧有三角露额缝。低位双发束/扭辫，末端卷曲。禁止换棕色披发、蓬松长卷发、双丸子头或细碎新发型。
3. **脸与比例**：保留原图略歪头的大头轮廓、宽面颊与柔和收尖的小下巴、较大的耳朵和小嘴。不可套风格图圆脸，也不可随意缩短下颌或改变眼距。
4. **配饰方向**：细长白色发夹位于画面左侧；两耳白底黑线四角星耳饰，不是五角实心星。不要水平翻转导致方位错误。
5. **身材服装**：纤细颈部、窄肩、小而修长的半身；灰白宽横条纹露肩上衣，画面左侧露黑肩带。不是胖圆团子身材，不换蓝外套或新衣服。
6. 原图卷发棒是动作道具，不是永久身份部件，可按动作移除。不要把卷发棒当发饰保留。

## 可变：表情而非换人
- 使用相同眼眶位置、眼距、脸型、发型，只调上/下眼睑、眉毛角度、嘴形、腮红、泪滴/汗滴和手势。
- 困倦、嫌弃可让眼睑遮住竖长灰眼；眨眼可闭一只眼，但另一只必须保持原眼型。
- 惊讶可抬眼睑，不能变成圆眼。开心可张嘴、提下眼睑，不能自动套用通用圆瞳萌脸。
- 一批10张必须有可见的面部情绪差别，不允许只换10个道具却保留同一张无表情脸。
- 示例矩阵：开心笑/委屈哭/生气嘟嘴/惊讶O嘴/害羞偷笑/困倦哈欠/嫌弃半眯眼/坚定加油/紧张冒汗/俏皮眨眼。
- 表情强度不得以改变脸宽、眼睛基本形状、头身比为代价。

## 风格、布局、背景
- 参考干刷水彩/水粉、纸纹、疏松铅笔轮廓与有颗粒的色块；不要只叠噪点假装手绘。
- 大头半身近景，头顶接近上缘，人物是主体，各图主体占比尽量一致，不能缩成大面积空白中的小人。
- 左上鼠尾草绿叶枝，右上珊瑚色爱心，右侧边缘小熊猫，边缘少量低饱和色点，底部淡绿横向水彩笔触。
- 背景应丰富但不遮脸、不喧宾夺主；不要额外加厚相框或改变整个构图。
- 风格参考的棕色披发、圆眼和蓝衣均不属于本IP。
- 默认无文字、不透明纸底；透明表情需另行去底并检查发丝与耳饰，不能把纸底PNG称为透明贴纸。

## 操作流程
1. 读取两张参考，核对身份锚点。用户新指定参考时重新读取，不能静默换基准。
2. 先列10种不同面部情绪及匹配手势，避开上一批仅道具变化的策略。
3. 每张独立生成，均传原身份图和风格图。优先“编辑原IP、保持结构，只改变表情与手势”的指令。
4. 指令冲突时优先级：身份结构 > 表情差异 > 参考画材风格 > 背景装饰。不能为了更水彩而改变刘海与眼型。
5. 保存生成原件，检查真实尺寸/可解码性/重复哈希；不把1024插值放大宣传为原生4K。
6. 制作总览，逐图对照原图；对眼型、刘海、脸型、身材、配饰、表情、背景逐项标记。文件校验通过不等于IP验收通过。
7. 漂移明显时优先定点编辑该图；不要把漂移结果加入身份参考集。若工具次数有限，保留并标为待修，不谎称已通过。
8. 新建交付目录、不覆盖旧作；上传10张独立PNG，总览仅补充；同时上传本 Skill 和两张参考。
9. 云盘上传后重新列出，检查分页、文件数及MD5。受限时报告确切成功数量和待传项。

## 英文提示骨架
Edit FIRST reference preserving exact IP geometry: original huge tilted head and jaw, original eye spacing, TALL vertical flat grain charcoal-grey rounded-rectangle capsule eyes with tiny triangular top highlights, thick asymmetric BLACK chunky bangs with viewer-right forehead wedge, slim viewer-left white barrette, large ears, outlined fourpoint star earrings, low black twisted pigtails curled ends, thin neck narrow shoulders tiny slim torso, greywhite striped offshoulder sweater black strap. Change ONLY expression: {eyelids + brows + mouth + blush/tears}, and gesture: {hands}. Never substitute round irises or redesign face/bangs/body. SECOND reference is ONLY drybrush watercolor gouache pencil paper medium and rich layout: sage leaves upperleft, salmon hearts upperright, panda right edge, muted dots, sage ground strokes. Single girl large closeup square no text.

## 交付状态措辞
- 可说“身份锚点已写入Skill，作为后续固定规范”。
- 未训练模型不得说“已经训练/永久锁模”。
- 未通过严格同一性复核不得说“IP已经完全一样”。
- 开闭眼是表情变量；眼距/脸型/刘海重设计不是表情变量。
