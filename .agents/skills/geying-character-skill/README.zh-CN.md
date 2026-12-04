# Geying Character

**让同一个角色，穿过每一个镜头。**

Geying Character 是 Geying Studio 开源的 AI 角色一致性 Agent Skill，面向 AI 漫剧、动画、短剧和视频生产。

官网：**https://character.geying.net**

## 它解决什么

连续生成角色时，经常出现：

- 脸型变化
- 五官比例变化
- 发型漂移
- 年龄漂移
- 换装后像另一个人
- 到视频关键帧时身份继续漂移

Geying Character 将角色拆成两层：

1. **Locked identity anchors**：决定“这个人是谁”的身份锚点
2. **Narrative variables**：表情、服装、场景、动作、镜头、光线等剧情变量

## 安装

```bash
npx skills@latest add baicuya/geying-character-skill
```

## 能力

- 从剧本 / 人物小传提取 Character DNA
- 角色标准参考与三视图
- 表情、动作、服装变化
- 分镜与关键帧一致性 Prompt
- 角色漂移检查
- 图生视频连续性约束
- 浏览器本地 Prompt Composer

## 网站部署

网站是纯静态页面，不需要服务器。

GitHub Pages 设置：

- Branch: `main`
- Folder: `/ (root)`
- Custom domain: `character.geying.net`

仓库已经包含 `CNAME`。

## License

MIT.
