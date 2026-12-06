#!/usr/bin/env python3
"""Copy gif-src/out (snapshot-excluded dir name) into the delivery folder + build an overview GIF."""
from __future__ import annotations

import glob
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageSequence

HERE = Path(__file__).resolve().parent
OUT = HERE / "gif-src/out"
DST = HERE / "小文小感-哥哥篇带字动态GIF"


def overview(src_dir: Path, out: Path, cols: int = 3, cell: int = 240) -> None:
    src = sorted(glob.glob(str(src_dir / "*.gif")))
    seqs = [[f.convert("RGBA").resize((cell, cell), Image.LANCZOS) for f in ImageSequence.Iterator(Image.open(p))] for p in src]
    rows = (len(seqs) + cols - 1) // cols
    n = max(len(s) for s in seqs)
    tmp = tempfile.mkdtemp()
    for i in range(n):
        canvas = Image.new("RGB", (cols * cell, rows * cell), (251, 238, 225))
        for k, s in enumerate(seqs):
            fr = s[i % len(s)]
            canvas.paste(fr, ((k % cols) * cell, (k // cols) * cell), fr)
        canvas.save(f"{tmp}/{i:03d}.png")
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", "6.25", "-i", f"{tmp}/%03d.png",
                    "-vf", "split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
                    "-loop", "0", str(out)], check=True)
    shutil.rmtree(tmp)
    print(out.name, os.path.getsize(out) // 1024, "KB")


def main() -> None:
    if DST.exists():
        shutil.rmtree(DST)
    DST.mkdir()
    for sub in ("generic", "wechat"):
        shutil.copytree(OUT / sub, DST / sub)
    for f in ("预览.html", "report.json"):
        shutil.copy2(OUT / f, DST / f)
    (DST / "review").mkdir()
    for p in (OUT / "review").glob("*.png"):
        shutil.copy2(p, DST / "review" / p.name)
    overview(DST / "wechat", DST / "总览-哥哥篇带字动态.gif", cols=5)


if __name__ == "__main__":
    main()
