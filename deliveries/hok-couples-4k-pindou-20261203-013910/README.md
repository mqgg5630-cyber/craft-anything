# 王者荣耀情侣合体壁纸 · 图片转拼豆 + 图片转 4K（修订版）

**交付日期**：2026-12-03（修订：修复 4K 通道偏色；拼豆图纸改为清晰大格编号版）
**素材来源**：用户 Google Drive 文件夹「02-合体手机壁纸无UI_10张_1080x2400」（位于「王者荣耀情侣合体手机壁纸_10张_9比20」下），10 张 1080×2400（9:20）情侣合体壁纸
**任务**：① 图片转拼豆图纸；② 图片转 4K
**工具**：全部来自 GitHub 开源仓库，本地运行

## 使用的 GitHub 仓库

| 任务 | 仓库 | 说明 |
|---|---|---|
| 图片转拼豆 | [`xiangmenglin/perler-pattern`](https://github.com/xiangmenglin/perler-pattern) | 纯 Python + Pillow 的 CLI 拼豆图纸生成器，内置 Artkal S / Perler / Hama / MARD 221 等真实品牌色卡，输出网格颜色数据（JSON） |
| 图片转 4K | [`xinntao/Real-ESRGAN`](https://github.com/xinntao/Real-ESRGAN) | 官方 Real-ESRGAN 超分仓库；使用模型 `RealESRGAN_x4plus_anime_6B`（RRDBNet 6 块，x4 模型 + outscale=2），CPU 分块（tile=256）推理，适配本机无 GPU 环境 |

模型权重 `RealESRGAN_x4plus_anime_6B.pth`（17,938,799 字节，与官方发布版一致）取自 GitHub 仓库镜像。

## 文件清单

| 目录/文件 | 内容 |
|---|---|
| `source/` | 10 张原始壁纸（1080×2400，从 Google Drive 下载，MD5 与云端一致） |
| `4k/` | 10 张 4K 超分成品（**2160×4800**，JPEG 质量 95，**保持原图色彩与内容，仅放大增强细节**） |
| `pindou/` | 每张图 5 个拼豆产物：`*_pattern.png`（**彩色编号图纸**：大格填色 + 格内色号，黑线分隔，清晰可打印）、`*_pattern_code.png`（**黑白编号图纸**：白格黑线 + 色号，经典打印版）、`*_preview.png`（**豆子立体成品效果**：圆豆+高光模拟）、`*_legend.png`（色号图例：色块+RGB+用量）、`*.json`（网格与颜色数据，可导入拼豆工具） |
| `00-总预览.jpg` | 原图 / 4K / 拼豆豆子效果 三列对照总预览 |

## 规格与参数

- **4K 超分**：1080×2400 → 2160×4800（4K 级），Real-ESRGAN x4 模型内部 4× 重建后 LANCZOS 缩放至 2×，tile=256 分块避免内存溢出，CPU 推理。输出严格保持原图 RGB 通道与色彩（修复了初版保存时 R/B 通道互换的 bug）。
- **拼豆图纸**：网格 50×111（保持原图 9:20 宽高比，约 5550 颗豆），MARD 221 色卡就近取色，限色 40 色以内（`--max-colors 40`，避免颜色碎片化、买豆更省事）。图纸按小红书案例风格重绘：每格 44px、黑色粗网格线、格内居中色号，打印/手机上都能看清每个豆子的颜色与编号。

## 生成与校验

- 拼豆转换：10/10 成功，逐张输出图纸/编号图/豆子预览/图例/JSON。
- 4K 超分：10/10 成功，逐张输出 2160×4800，并与原图做色彩一致性校验（均值通道差 < 3，确认无偏色）。
- 文件级 MD5/大小见 `output-manifest.json`。

## 附：skills 已推送 Google Drive

本仓库 `skills/` 目录（hok-couple-mobile-wallpaper-10、xhs-link-recreate-10、one-reference-suite 三个技能包）已打包上传至 Google Drive 文件夹「skills技能库」。
