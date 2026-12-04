#!/usr/bin/env python3
"""Automated verification suite for deliveries/xiaowen-xiaogan-10-couple-stickers."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent

FORBIDDEN_OLD_ACTIONS = [
    "开心大笑", "挥手打招呼", "比心", "点头赞同", "飞吻",
    "害羞捂脸", "撒娇", "眨眼", "脸红", "困困揉眼",
    "一起探头", "碰头", "贴贴微笑",
]


def md5_file(p: Path) -> str:
    h = hashlib.md5()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    # 1. Verify skills installed
    assert (REPO / "skills" / "xiaowen-xiaogan-tongkuan" / "SKILL.md").exists()
    assert (REPO / "skills" / "fixed-ip-4k-sticker-pack" / "SKILL.md").exists()

    # 2. Verify single organized folder with 10 uniform 1600x1600 PNGs
    pack_dir = ROOT / "小文小感-10张新动作情侣对应表情包"
    assert pack_dir.is_dir(), "Missing unified sticker folder"
    pngs = sorted(pack_dir.glob("*.png"))
    assert len(pngs) == 10, f"Expected 10 PNGs in unified folder, got {len(pngs)}"

    manifest = json.loads((ROOT / "output-manifest.json").read_text("utf-8"))
    assert manifest["count"] == 10
    assert manifest["uniform_resolution_px"] == [1600, 1600]

    seen_md5 = set()
    boys, girls = 0, 0
    for idx, p in enumerate(pngs):
        for old_kw in FORBIDDEN_OLD_ACTIONS:
            assert old_kw not in p.stem, f"Filename {p.name} overlaps forbidden old action {old_kw}"
        if "小文" in p.stem:
            boys += 1
            assert idx % 2 == 0, f"Expected odd-numbered slot for Xiao Wen: {p.name}"
        if "小感" in p.stem:
            girls += 1
            assert idx % 2 == 1, f"Expected even-numbered slot for Xiao Gan: {p.name}"

        with Image.open(p) as im:
            assert im.size == (1600, 1600), f"{p.name} size {im.size} != (1600, 1600)"
            assert im.mode == "RGB"
            arr = np.asarray(im)
            corner = np.median(arr[:24, :24], axis=(0, 1))
            assert np.linalg.norm(corner - np.array([251, 238, 225])) < 4.0, f"{p.name} corner tint drift {corner}"

        m = md5_file(p)
        assert m not in seen_md5, f"Duplicate image {p.name}"
        seen_md5.add(m)
        assert manifest["items"][idx]["md5"] == m

    assert boys == 5 and girls == 5, f"Expected 5 Xiao Wen + 5 Xiao Gan, got {boys}/{girls}"
    assert (pack_dir / "00-10张情侣对应表情包总览.jpg").stat().st_size > 200_000
    print("ALL 10 paired couple stickers verified: 1600x1600 uniform 1:1, 5 boy-girl pairs, 10 new actions, single clean folder.")


if __name__ == "__main__":
    main()
