# 王者荣耀情侣合体壁纸 · 图片转拼豆 + 图片转 4K

**交付日期**：2026-12-03
**素材来源**：用户 Google Drive 文件夹「02-合体手机壁纸无UI_10张_1080x2400」（位于「王者荣耀情侣合体手机壁纸_10张_9比20」下），10 张 1080×2400（9:20）情侣合体壁纸
**任务**：① 图片转拼豆图纸；② 图片转 4K
**工具**：全部来自 GitHub 开源仓库，本地运行，无官方素材直出

## 使用的 GitHub 仓库

| 任务 | 仓库 | 说明 |
|---|---|---|
| 图片转拼豆 | [`xiangmenglin/perler-pattern`](https://github.com/xiangmenglin/perler-pattern) | 纯 Python + Pillow 的 CLI 拼豆图纸生成器，内置 Artkal S / Perler / Hama / MARD 221 等真实品牌色卡，输出彩色预览、编号图纸、色号图例与 JSON 数据 |
| 图片转 4K | [`xinntao/Real-ESRGAN`](https://github.com/xinntao/Real-ESRGAN) | 官方 Real-ESRGAN 超分仓库；使用动漫优化模型 `RealESRGAN_x4plus_anime_6B`（RRDBNet 6 块，x4 模型 + outscale=2），CPU 分块（tile=256）推理，适配本机无 GPU 环境 |

模型权重 `RealESRGAN_x4plus_anime_6B.pth`（17,938,799 字节，与官方发布版一致）取自 GitHub 仓库镜像。

## 文件清单

| 目录/文件 | 内容 |
|---|---|
| `source/` | 10 张原始壁纸（1080×2400，从 Google Drive 下载，MD5 与云端一致） |
| `4k/` | 10 张 4K 超分成品（**2160×4800**，Real-ESRGAN 动漫模型 2× 放大，JPEG 质量 95） |
| `pindou/` | 每张图的 4 个拼豆产物：`*_preview.png`（彩色豆面预览）、`*_pattern.png`（带色号编号图纸，可打印）、`*_legend.png`（色号图例+用量统计）、`*.json`（网格与颜色数据） |
| `00-总预览.jpg` | 原图 / 4K / 拼豆图纸 三列对照总预览 |

## 规格与参数

- **4K 超分**：1080×2400 → 2160×4800（宽 2160 为 4K 级），Real-ESRGAN x4 动漫模型内部 4× 重建后 LANCZOS 缩放至 2×，tile=256 分块避免内存溢出，CPU 推理。
- **拼豆图纸**：网格 50×111（保持原图 9:20 宽高比，约 5550 颗豆），MARD 221 色卡就近取色，限色 40 色以内（`--max-colors 40`，避免颜色碎片化、买豆更省事）。图纸四周带行列计数标尺，可按色号直接买豆拼装。

## 生成与校验

- 拼豆转换：10/10 成功，逐张输出预览/图纸/图例/JSON。
- 4K 超分：10/10 成功，逐张输出 2160×4800。
- 文件级 MD5/大小见 `output-manifest.json`。
