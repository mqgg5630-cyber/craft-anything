# 小文小感 · 20 张双人合体动态表情（v3，基于 animated-sticker-studio 重做）

上一版（`xiaowen-xiaogan-20-duo-gif-natural`）用的是局部变形，只有 2–3° 的小幅摆头，动作不对，已经删除。
这一版完全照着 GitHub 开源项目 **[fantuan-lab/animated-sticker-studio](https://github.com/fantuan-lab/animated-sticker-studio)**（MIT）的做法重做。
项目副本在 `skills/animated-sticker-studio/`，具体来源和本地补丁见 `UPSTREAM.txt`。

## 为什么更生动

| 手段 | 说明 |
|---|---|
| **真关键帧** | 9 张表情额外用 AI 画了第二个姿势（B 帧），在 A 帧和 B 帧之间切换，比如亲脸颊、手举起放下、摸头时脸红。这对应项目里的 `keys` 和 `key_poses` 机制。 |
| **整体程序化动作** | 用项目里的 `jump`、`hop2`、`dance`、`sway`、`pop`、`heartbeat`、`wiggle`、`nod` 等动作，自带挤压回弹（squash & stretch），跳起时离地明显。 |
| **矢量小图标** | 爱心、星星闪光由项目的 icon 系统逐帧生成，会跳动、闪烁。 |

## 每张的动作

| # | 表情 | 动作 | 关键帧 |
|---|---|---|---|
| 01 | 亲亲贴贴冒爱心 | pop 弹一下 + 爱心 | A/B 亲吻切换 |
| 02 | 紧紧抱抱 | wiggle 抱着扭扭 | — |
| 03 | 脸颊贴贴蹭 | shake_head 左右蹭 | — |
| 04 | 击掌欢呼 | hop2 双跳 + 闪光 | A/B 举手 |
| 05 | 十指相扣牵手 | hop2 轻跳 | — |
| 06 | 合体比心 | heartbeat 心跳 | A/B 表情 |
| 07 | 摸头杀 | breathe + 爱心 | A/B 摸头、脸红 |
| 08 | 背背抱抱 | sway 摇晃 | — |
| 09 | 耳贴耳悄悄话 | lean 凑近 + 闪光 | — |
| 10 | 一起跳跃 | jump 大跳 + 落地挤压 | — |
| 11 | 公主抱 | sway 摇晃 | — |
| 12 | 依偎睡觉 | breathe 呼吸起伏 | — |
| 13 | 共撑一把伞 | sway 轻摇 | — |
| 14 | 比耶自拍 | hop2 + 闪光 | A/B 换表情 |
| 15 | 捏脸揉脸 | wiggle | A/B 捏脸 |
| 16 | 共围一条围巾 | wiggle | — |
| 17 | 靠肩看星星 | float 漂浮 + 闪光 | — |
| 18 | 拉钩约定 | nod 点头 | A/B 拉钩 |
| 19 | 生气哄哄 | breathe | A/B 生气→被哄好 |
| 20 | 牵手转圈跳舞 | dance + 闪光 | A/镜像 转圈 |

10 号的 B 帧生成失败了，所以只用程序化的 jump 大跳。

## 交付内容 `小文小感-20张双人合体动态GIF-v3/`

- `generic/`：通用版，320×320，24 帧 × 80 ms，单张小于 1 MB。
- `wechat/`：微信版，240×240，12 帧 × 160 ms，单张 ≤ 500 KB，符合微信开放平台的上限。`_extras/` 里有封面 240、缩略图 120 和聊天页图标 50。
- `预览.html`：用浏览器打开就能一次看全部 20 张。
- `总览-20张动态.gif`：20 张拼在一张图里的动态总览。
- `report.json`：项目自带的平台检查报告，`failing` 为空，`pack_issues` 为空。
- `review/`：逐帧检查图。

## 重新生成

```bash
python prepare.py            # 抠图得到 sprites/，并写出 manifest.json
python ../../skills/animated-sticker-studio/scripts/build_pack.py manifest.json out \
       --font ../../assets/fonts/cjk/NotoSansCJKsc-Regular.otf --jobs 4
python overview.py 小文小感-20张双人合体动态GIF-v3 小文小感-20张双人合体动态GIF-v3/总览-20张动态.gif
python test_delivery.py
```
