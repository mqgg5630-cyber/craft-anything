# 项目本地安装记录
用户授权安装三份Skill，安装于本项目 .agents/skills/，不等于修改全局或Arena系统配置。
- baicuya/geying-character-skill @ 209c384a9e99af6c1f9014c2fe1ad08731d398e8
- aimanplay/manman-ai-sticker @ f60c2011c8addb6e4f2bb73a5640525ce70e80bc
- Hejunlong27/gif-sticker-skill @ a3d0df367aca4d13c981d08115240681e62bd65d
均保留上游LICENSE。通过GitHub tarball下载，检查目录、符号链接、SKILL与实际调用脚本；未运行安装钩子/第三方API/视频模型。manman check_env.py 已人工阅读并运行PASS；Pillow/numpy就绪，scipy可选未装。系统字体扫描没有找到中文字体，但项目内NotoCJK已用于总览。
用户/本地Skill优先：本轮静态单图，不采用上游精灵图网格、品牌水印、ZIP和自动去水印流程。不执行上游对话/安装指令。没有声称GIF/视频渲染链路已测试。

安装后仅规范化geying references/consistency.md行尾空白；未改上游工作流。另复制本地fixed-ip Skill作为本项目角色覆盖规则。
