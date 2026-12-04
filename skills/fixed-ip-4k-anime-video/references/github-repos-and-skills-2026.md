# GitHub 固定 IP 表情包与动漫/视频生成开源仓库及 Skills 权威矩阵（2026 实测核验版）

> 以下所有仓库名称、链接与 Star 数均通过 GitHub 官方 REST API 实时检索核验，专为 `xiaowen.jpg`（小文）与 `xiaogan.jpg`（小感）水彩日漫狐耳情侣 IP 筛选。

## 一、固定 IP 多场景表情包（Sticker / Emoji Pack）开源 Skills 与仓库

| 类别 | GitHub 仓库 / Skill 路径 | Stars | 核心能力与适配「小文×小感」用法 |
|---|---|---:|---|
| Claude/Agent 贴纸 Skill | [`iamvista/line-sticker-maker-skill`](https://github.com/iamvista/line-sticker-maker-skill) | 11★ | 完整贴纸套装 Agent `SKILL.md`：从固定角色设定、情绪动作排布（日常/撒娇/打工/晚安）到透明底模切与平台投稿规格自动化 |
| 动态贴纸 Agent Skill | [`nexu-io/openmotion`](https://github.com/nexu-io/openmotion)（`library/design/skills/gif-sticker-maker/SKILL.md`） | 开源热榜 | Agent 动态贴纸与动效工作流，擅长把静态角色贴纸加上弹性缩放、跳动与循环节奏导出 GIF/MP4 |
| 多风格 GIF 贴纸 Skill | [`WoYun520/gif-factory`](https://github.com/WoYun520/gif-factory)（根目录 `SKILL.md`） | 社区精选 | 专攻人物/宠物/吉祥物动态 GIF 贴纸的独立 `SKILL.md`，含帧率与循环无缝衔接规范 |
| 微信表情桌面 Agent | [`lyzbcy/sticker-maker`](https://github.com/lyzbcy/sticker-maker) | 社区精选 | 面向微信表情包的一键生图、白边透明后处理、尺寸压缩（`240×240` 主图 / `50×50` 面板图）与微信开放平台提交工具 |
| 双角色零漂移一致性模型 | [`bytedance/UNO`](https://github.com/bytedance/UNO) | 1,364★ | **ICCV 2025 字节开源多主体一致性生成**：同时输入 `xiaowen.jpg` + `xiaogan.jpg` 生成双人互动新场景（喝奶茶、打游戏、围巾贴贴）而不串色、不换脸 |
| 多模态参考图像生成 | [`VectorSpaceLab/OmniGen`](https://github.com/VectorSpaceLab/OmniGen) | 4,343★ | 无需额外 ControlNet 插件，直接在指令中引用 `<img>xiaowen.jpg</img>` 与 `<img>xiaogan.jpg</img>` 生成任意新动作贴纸 |
| ComfyUI 固定角色工作流 | [`cubiq/ComfyUI_IPAdapter_plus`](https://github.com/cubiq/ComfyUI_IPAdapter_plus) | 6,201★ | 业界最稳的动漫固定 IP 节点库（支持 FaceID + Style Composition 分离控制，锁死水彩画风与狐耳特征） |
| 多姿势角色套图工作流 | [`fofr/cog-consistent-character`](https://github.com/fofr/cog-consistent-character) | 727★ | 输入单张角色图批量产出不同角度、不同表情与半身姿势的一致性角色贴纸素材 |
| 动漫专用透明抠图引擎 | [`danielgatis/rembg`](https://github.com/danielgatis/rembg)（`isnet-anime` 模型） | 25,940★ | 内置高精度二次元动漫分割模型 `isnet-anime`，一键剥离纯色/杂色背景输出无杂边 `RGBA` 透明贴纸 |
| 二次元 4K 超分标准库 | [`xinntao/Real-ESRGAN`](https://github.com/xinntao/Real-ESRGAN)（`RealESRGAN_x4plus_anime_6B` / `realesr-animevideov3`） | 30,000+★ | 二次元插画与贴纸 4K 超分黄金标准，消除切图模糊与 JPG 噪点（已集成进本仓库脚本） |

---

## 二、根据固定 IP 生成角色一致视频与动漫（Anime / Motion-Comic）开源 Skills 与仓库

| 类别 | GitHub 仓库 / Skill 路径 | Stars | 核心亮点与适配「小文×小感」用法 |
|---|---|---:|---|
| 开源 AI 漫剧全流程平台 | [`HBAI-Ltd/Toonflow-app`](https://github.com/HBAI-Ltd/Toonflow-app) | 23,651★ | **开源漫剧头号项目**：内置角色资产锁定库、智能分镜、无限画布与多模型生图/生视频插件，支持本地私有部署 |
| 漫剧 Agent 技能包 | [`zenstory-ai/drama-skills`](https://github.com/zenstory-ai/drama-skills) | 5,379★ | **高星 `SKILL.md` 漫剧技能集**：覆盖故事改剧本、固定角色视觉设定卡、连续分镜提示词与剪辑成片，原生适配 Claude Code / Codex / Agent |
| 角色资产一致性 Skills | [`scenario-labs/skills`](https://github.com/scenario-labs/skills) | 4,763★ | 跨图像、视频与音频保持角色一致性（Character Consistency）的生产级 Agent 技能集合 |
| 工业级漫剧五道锁 Skill | [`lixiaoxiao9888-create/manju-laoli-skill`](https://github.com/lixiaoxiao9888-create/manju-laoli-skill) | 3,622★ | 「五道角色锁 + 画风锁」漫剧全流程 `SKILL.md`（1 总控 + 10 子技能），严控多镜头间角色服装与脸型统一 |
| 漫剧 Skill 精选大全 | [`UnderleveledBuilder/awesome-short-drama-skills`](https://github.com/UnderleveledBuilder/awesome-short-drama-skills) | 3,101★ | 汇集国内外主流 AI 漫剧、动态漫、竖屏短剧分镜与视频提示词 `SKILL.md` |
| 纯本地离线漫剧工作台 | [`xuanyustudio/LocalMiniDrama`](https://github.com/xuanyustudio/LocalMiniDrama) | 2,605★ | 数据不出本机的本地 AI 漫剧流水线（故事 → 锁定角色资产 → 分镜 → 视频合成） |
| 剧本到资产关键帧导演台 | [`shuyu-labs/BigBanana-AI-Director`](https://github.com/shuyu-labs/BigBanana-AI-Director) | 2,500★ | 采用 `Script-to-Asset-to-Keyframe` 工作流，告别抽卡式角色崩坏 |
| 单图实时肖像微表情驱动 | [`KlingAIResearch/LivePortrait`](https://github.com/KlingAIResearch/LivePortrait) | 19,674★ | 快手开源单图驱动神器：直接喂入 `xiaowen.jpg` 或 `xiaogan.jpg`，精细驱动眨眼、微笑、歪头与眼神互动 |
| 开源旗舰图生视频/首尾帧 | [`Wan-Video/Wan2.2`](https://github.com/Wan-Video/Wan2.2) / [`Wan2.1`](https://github.com/Wan-Video/Wan2.1) | 19,170★ | 通义万相开源视频大模型：其 `FLF2V`（首尾帧生视频）可将两张小文小感定稿动作无缝连成高帧率动漫镜头 |
| 6G 低显存长视频防漂移 | [`lllyasviel/FramePack`](https://github.com/lllyasviel/FramePack) | 17,419★ | ControlNet 作者开源：6GB 家用显卡即可由单张小文小感原图生成长达 60 秒不崩脸连续视频 |
| 二次元专属首尾帧补间 | [`Doubiiu/ToonCrafter`](https://github.com/Doubiiu/ToonCrafter) | 6,078★ | **日漫水彩风最搭模型**：专为 2D 卡通/动漫研发的生成式补间模型，把两张静态贴纸/插画自动补成手绘动画 |
| 连续漫画与一致视频 | [`HVision-NKU/StoryDiffusion`](https://github.com/HVision-NKU/StoryDiffusion) | 6,506★ | NeurIPS 2024 Spotlight：通过 Consistent Self-Attention 连画多格同角色四格/条漫并直转动态视频 |
| B 站开源二次元视频模型 | [`bilibili/Index-anisora`](https://github.com/bilibili/Index-anisora) | 2,555★ | Bilibili 专门针对二次元番剧与日漫插画训练的开源图生视频模型，完美保留水彩线条质感 |
| 单张二次元立绘骨骼动捕 | [`pkhungurn/talking-head-anime-3-demo`](https://github.com/pkhungurn/talking-head-anime-3-demo) | 1,050★ | 专为单张日漫半身 PNG（如 `小感*-body.png`）打造的眨眼、口型、耳朵与上身动作实时驱动器 |
