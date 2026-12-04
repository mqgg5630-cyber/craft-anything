#!/usr/bin/env python3
"""Automated verification suite for deliveries/shaosiyuan-dasiming-4k-r3."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ref = ROOT / "source" / "ref-size" / "couple-wallpaper.jpg"
    assert ref.exists(), "Missing reference couple-wallpaper.jpg"
    assert md5_file(ref) == "7481563c436139591c3cfa15bfb612e5"
    with Image.open(ref) as rim:
        assert rim.size == (905, 2048), f"Unexpected ref size {rim.size}"
    target_ratio = 905 / 2048

    manifest = json.loads((ROOT / "output-manifest.json").read_text("utf-8"))
    assert manifest["count"] == 10
    assert len(manifest["items"]) == 10

    seen_md5 = set()
    for i in range(1, 11):
        stem = f"{i:02d}"
        nat = ROOT / "artwork-native" / f"{stem}.png"
        clean = ROOT / "images" / f"{stem}.png"
        ui = ROOT / "images-ui" / f"{stem}.png"
        for p in (nat, clean, ui):
            assert p.exists(), f"Missing {p}"

        with Image.open(nat) as im_n:
            assert im_n.size == (688, 1552), f"{nat} size {im_n.size}"
        with Image.open(clean) as im_c:
            assert im_c.size == (1810, 4096), f"{clean} size {im_c.size}"
            assert abs((im_c.width / im_c.height) - target_ratio) < 1e-12
            assert clean.stat().st_size > 4_000_000, f"{clean} unexpectedly small"
        with Image.open(ui) as im_u:
            assert im_u.size == (1810, 4096), f"{ui} size {im_u.size}"

        c_md5 = md5_file(clean)
        u_md5 = md5_file(ui)
        assert c_md5 != u_md5, "Clean and UI images must be distinct"
        assert c_md5 not in seen_md5, f"Duplicate clean image {stem}"
        seen_md5.add(c_md5)

        rec = manifest["items"][i - 1]
        assert rec["final_4k_wallpaper"]["md5"] == c_md5
        assert rec["lockscreen_ui_4k_preview"]["md5"] == u_md5

    boards = [
        "00-总预览.jpg",
        "00-10张4K成品总预览.jpg",
        "00-10张4K锁屏UI总预览.jpg",
        "00-4K超分细节100%放大对比图.jpg",
        "00-原片与尺寸基准总预览.jpg",
    ]
    for b in boards:
        bp = ROOT / b
        assert bp.exists() and bp.stat().st_size > 100_000, f"Invalid board {bp}"

    assert (ROOT / "05-Skills" / "SKILL.md").exists()
    assert (ROOT / "情侣文案与皮肤台词集-R3新篇.md").exists()
    assert (ROOT / "README.md").exists()
    print("ALL Part 1 (shaosiyuan-dasiming-4k-r3) verification checks PASSED (10x 1810x4096 True 4K, 0.0000% aspect error).")


if __name__ == "__main__":
    main()
