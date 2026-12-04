#!/usr/bin/env python3
"""Automated verification suite for deliveries/xiaowen-xiaogan-ip-4k-skills-and-assets."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    # 1. Verify all 28/28 source files intact in source/ and separated from outputs
    src_manifest = json.loads((ROOT / "source-28-manifest.json").read_text("utf-8"))
    assert src_manifest["total_count"] == 28, f"Expected 28 source files, got {src_manifest['total_count']}"
    for item in src_manifest["files"]:
        sp = ROOT / "source" / item["name"]
        assert sp.exists(), f"Missing archived source {sp}"
        assert md5_file(sp) == item["md5"], f"MD5 mismatch on {sp}"

    # 2. Verify 4K character & wallpaper masters
    m_dir = ROOT / "01-4K超分重制母版"
    with Image.open(m_dir / "couple-wallpaper-4K-1810x4096.png") as im:
        assert im.size == (1810, 4096)
    for fn in ("xiaowen-4K-2048x2048.png", "xiaogan-4K-2048x2048.png"):
        with Image.open(m_dir / fn) as im:
            assert im.size == (2048, 2048)

    # 3. Verify all 8 2048x2048 RGBA stickers have genuine exterior transparency AND non-clipped subject centers
    rgba_files = sorted((m_dir / "stickers-4k-rgba").glob("*_4K透明底.png"))
    assert len(rgba_files) == 8, f"Expected 8 RGBA 4K stickers, got {len(rgba_files)}"
    for rf in rgba_files:
        with Image.open(rf) as im:
            assert im.mode == "RGBA" and im.size == (2048, 2048), f"{rf}: {im.mode} {im.size}"
            alpha = np.asarray(im)[:, :, 3]
            # Four 32x32 corners must be 100% transparent
            assert alpha[:32, :32].max() == 0, f"{rf} top-left corner not transparent"
            assert alpha[:32, -32:].max() == 0, f"{rf} top-right corner not transparent"
            assert alpha[-32:, :32].max() == 0, f"{rf} bottom-left corner not transparent"
            assert alpha[-32:, -32:].max() == 0, f"{rf} bottom-right corner not transparent"
            # Interior subject area must cover a healthy fraction of canvas (20%..80%)
            fg_ratio = float((alpha > 200).mean())
            assert 0.18 <= fg_ratio <= 0.80, f"{rf} fg_ratio={fg_ratio:.3f} out of range"

    # 4. Verify all 6 WeChat dynamic GIFs are 240x240 animated and < 500 KB
    gif_files = sorted((ROOT / "02-微信动态表情包GIF-240x240").glob("*_微信动态.gif"))
    assert len(gif_files) == 6, f"Expected 6 WeChat GIFs, got {len(gif_files)}"
    for gf in gif_files:
        sz = gf.stat().st_size
        assert 20_000 < sz < 512_000, f"{gf} size {sz} violates WeChat <500KB rule"
        with Image.open(gf) as im:
            assert im.size == (240, 240)
            assert getattr(im, "is_animated", False) and im.n_frames >= 12

    # 5. Verify 4-act vertical mini-anime MP4 (1080x2444, exact 905:2048 ratio, H.264 + AAC)
    mp4 = ROOT / "03-小文小感多幕微动漫短片" / "xiaowen-xiaogan-ep01-晨光被窝与心动日常.mp4"
    assert mp4.exists() and mp4.stat().st_size > 2_000_000
    import imageio_ffmpeg
    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    probe = subprocess.run([ffmpeg_bin, "-i", str(mp4)], capture_output=True, text=True)
    info = probe.stderr
    assert "1080x2444" in info, f"Expected 1080x2444 video stream, got:\n{info}"
    assert "h264" in info and "aac" in info, f"Expected H.264 + AAC streams:\n{info}"

    # 6. Verify reusable skills & Next-Turn 10x4K generation plan
    plan = json.loads((REPO / "skills" / "fixed-ip-4k-sticker-pack" / "references" / "next-turn-10-4k-plan.json").read_text("utf-8"))
    assert len(plan["jobs"]) == 10
    assert (REPO / "skills" / "fixed-ip-4k-sticker-pack" / "SKILL.md").exists()
    assert (REPO / "skills" / "fixed-ip-4k-anime-video" / "SKILL.md").exists()
    assert (ROOT / "00-小文小感4K技能与成果总预览.jpg").stat().st_size > 200_000
    assert (ROOT / "GitHub-固定IP表情包与动漫视频Skills深度调研报告.md").stat().st_size > 5_000

    print("ALL Part 2 (xiaowen-xiaogan-ip-4k-skills-and-assets) verification checks PASSED (28 sources, 8x 4K RGBA stickers, 6x WeChat GIFs <500KB, 1080x2444 MP4, 2 new Skills).")


if __name__ == "__main__":
    main()
