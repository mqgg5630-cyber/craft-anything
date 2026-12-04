#!/usr/bin/env python3
"""
4K 2D Anime Neural Super-Resolution & Exact Reference Aspect-Ratio Mastering Engine.

Pipeline:
1. Inspect target dimensions from either explicit (width, height) or a reference image
   (defaulting to `couple-wallpaper.jpg` 905x2048 -> exact 2x integer 4K `1810x4096`,
   preserving the 905:2048 = 0.44189453125 ratio with 0.0000% distortion).
2. Run 4x 2D Anime Neural Super-Resolution (`RealESR-AnimeVideo-v3_x4.onnx` via ONNX Runtime)
   with 2D raised-cosine overlapping tiles so zero tile seams appear.
   Falls back to edge-preserving Lanczos + subtle detail synthesis only if ONNX model is absent.
3. Apply uniform aspect-ratio-locked centered crop (never anisotropic stretching) and
   Lanczos supersampled downscale from ~6208px height to exact 4K target (`1810x4096`).
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import subprocess
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageFilter

DEFAULT_ONNX_REL = Path(".local/models/RealESR-AnimeVideo-v3_x4.onnx")
GITHUB_BLOB_ENDPOINT = (
    "repos/machinetranslationgeek/RealESRGAN-AnimeVideo-v3-x4-ONNX/"
    "git/blobs/b62afcfc753ff5c7799b0626160f092cb4977a2a"
)
EXPECTED_ONNX_SHA256 = "7ea6ef0953429a3b642341b66c65642f483fd0ed3b673c2676f1c5286293d3f9"


def compute_4k_dimensions_from_ref(ref_w: int, ref_h: int, long_edge: int = 4096) -> Tuple[int, int]:
    """Compute exact 4K dimensions matching ref_w:ref_h without aspect drift."""
    if ref_h >= ref_w:
        scale = long_edge / float(ref_h)
        target_h = long_edge
        raw_w = ref_w * scale
        target_w = int(round(raw_w))
        if target_w % 2 == 1 and abs(raw_w - round(raw_w)) > 1e-6:
            target_w += 1
    else:
        scale = long_edge / float(ref_w)
        target_w = long_edge
        raw_h = ref_h * scale
        target_h = int(round(raw_h))
        if target_h % 2 == 1 and abs(raw_h - round(raw_h)) > 1e-6:
            target_h += 1
    return target_w, target_h


def ensure_onnx_model(model_path: Path = DEFAULT_ONNX_REL) -> Path | None:
    if model_path.is_file() and model_path.stat().st_size > 2_000_000:
        return model_path
    try:
        model_path.parent.mkdir(parents=True, exist_ok=True)
        out = subprocess.check_output(
            ["gh", "api", GITHUB_BLOB_ENDPOINT, "--jq", ".content"],
            stderr=subprocess.DEVNULL,
            timeout=30,
        )
        raw = base64.b64decode(out.replace(b"\n", b"").replace(b"\r", b""))
        if len(raw) > 2_000_000:
            model_path.write_bytes(raw)
            return model_path
    except Exception:
        return None
    return None


class Anime4KSuperResolver:
    """Seamless tiled 4x 2D anime neural super-resolver backed by ONNX Runtime."""

    def __init__(self, model_path: Path = DEFAULT_ONNX_REL, tile_size: int = 384, overlap: int = 32):
        self.tile_size = tile_size
        self.overlap = overlap
        self.scale = 4
        self.session = None
        resolved = ensure_onnx_model(model_path)
        if resolved is not None:
            try:
                import onnxruntime as ort

                opts = ort.SessionOptions()
                opts.intra_op_num_threads = 2
                opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
                self.session = ort.InferenceSession(
                    str(resolved), sess_options=opts, providers=["CPUExecutionProvider"]
                )
                self.input_name = self.session.get_inputs()[0].name
            except Exception:
                self.session = None

    @property
    def backend_name(self) -> str:
        return "RealESR-AnimeVideo-v3_x4_ONNX" if self.session is not None else "Lanczos_Unsharp_Fallback"

    def upscale_4x_rgb(self, img: Image.Image) -> Image.Image:
        rgb = img.convert("RGB")
        w, h = rgb.size
        if self.session is None:
            up = rgb.resize((w * 4, h * 4), Image.Resampling.LANCZOS)
            return up.filter(ImageFilter.UnsharpMask(radius=1.2, percent=95, threshold=2))

        arr = np.asarray(rgb, dtype=np.float32) / 255.0  # (H, W, 3)
        tile = self.tile_size
        ov = self.overlap
        stride = tile - ov

        xs = list(range(0, max(1, w - tile), stride))
        if not xs or xs[-1] + tile < w:
            xs.append(max(0, w - tile))
        ys = list(range(0, max(1, h - tile), stride))
        if not ys or ys[-1] + tile < h:
            ys.append(max(0, h - tile))

        out_h, out_w = h * self.scale, w * self.scale
        acc = np.zeros((out_h, out_w, 3), dtype=np.float32)
        weight = np.zeros((out_h, out_w, 1), dtype=np.float32)

        for y0 in ys:
            y1 = min(h, y0 + tile)
            for x0 in xs:
                x1 = min(w, x0 + tile)
                patch = arr[y0:y1, x0:x1, :]
                ph, pw = patch.shape[:2]
                inp = np.ascontiguousarray(patch.transpose(2, 0, 1)[None, ...])
                pred = self.session.run(None, {self.input_name: inp})[0][0]
                pred = np.clip(pred.transpose(1, 2, 0), 0.0, 1.0)

                wy = np.ones(ph * self.scale, dtype=np.float32)
                wx = np.ones(pw * self.scale, dtype=np.float32)
                fade = ov * self.scale
                if y0 > 0 and fade < len(wy):
                    wy[:fade] = 0.5 * (1.0 - np.cos(np.linspace(0, math.pi, fade, dtype=np.float32)))
                if y1 < h and fade < len(wy):
                    wy[-fade:] = 0.5 * (1.0 + np.cos(np.linspace(0, math.pi, fade, dtype=np.float32)))
                if x0 > 0 and fade < len(wx):
                    wx[:fade] = 0.5 * (1.0 - np.cos(np.linspace(0, math.pi, fade, dtype=np.float32)))
                if x1 < w and fade < len(wx):
                    wx[-fade:] = 0.5 * (1.0 + np.cos(np.linspace(0, math.pi, fade, dtype=np.float32)))

                w2d = (wy[:, None] * wx[None, :])[:, :, None]
                oy0, oy1 = y0 * self.scale, y1 * self.scale
                ox0, ox1 = x0 * self.scale, x1 * self.scale
                acc[oy0:oy1, ox0:ox1, :] += pred * w2d
                weight[oy0:oy1, ox0:ox1, :] += w2d

        merged = acc / np.maximum(weight, 1e-6)
        out_u8 = np.clip(merged * 255.0 + 0.5, 0, 255).astype(np.uint8)
        return Image.fromarray(out_u8, mode="RGB")

    def master_to_exact_size(self, img: Image.Image, target_w: int, target_h: int) -> Image.Image:
        """4x neural upscale followed by uniform aspect-locked center crop + Lanczos supersampling."""
        sr4x = self.upscale_4x_rgb(img)
        sw, sh = sr4x.size
        target_ratio = target_w / float(target_h)
        src_ratio = sw / float(sh)

        if abs(src_ratio - target_ratio) > 1e-5:
            if src_ratio > target_ratio:
                new_w = int(round(sh * target_ratio))
                left = (sw - new_w) // 2
                sr4x = sr4x.crop((left, 0, left + new_w, sh))
            else:
                new_h = int(round(sw / target_ratio))
                top = (sh - new_h) // 2
                sr4x = sr4x.crop((0, top, sw, top + new_h))

        master = sr4x.resize((target_w, target_h), Image.Resampling.LANCZOS)
        return master


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="4K Anime Super-Resolution & Aspect-Ratio Mastering")
    parser.add_argument("--input", required=True, type=Path, help="Input image or directory")
    parser.add_argument("--output", required=True, type=Path, help="Output image or directory")
    parser.add_argument("--ref-size-image", type=Path, default=None, help="Reference image defining aspect ratio")
    parser.add_argument("--width", type=int, default=1810, help="Target 4K width (default: 1810)")
    parser.add_argument("--height", type=int, default=4096, help="Target 4K height (default: 4096)")
    parser.add_argument("--long-edge", type=int, default=4096, help="4K long edge when using --ref-size-image")
    args = parser.parse_args()

    if args.ref_size_image is not None:
        with Image.open(args.ref_size_image) as ref_im:
            target_w, target_h = compute_4k_dimensions_from_ref(ref_im.width, ref_im.height, args.long_edge)
    else:
        target_w, target_h = args.width, args.height

    resolver = Anime4KSuperResolver()
    if args.input.is_dir():
        args.output.mkdir(parents=True, exist_ok=True)
        records = []
        for src in sorted(args.input.glob("*.png")):
            with Image.open(src) as im:
                nw, nh = im.size
                out_im = resolver.master_to_exact_size(im, target_w, target_h)
            dst = args.output / src.name
            out_im.save(dst, format="PNG", optimize=False, compress_level=6)
            records.append(
                {
                    "file": dst.name,
                    "native_size": [nw, nh],
                    "master_4k_size": [target_w, target_h],
                    "backend": resolver.backend_name,
                    "md5": md5_file(dst),
                }
            )
        print(json.dumps({"count": len(records), "backend": resolver.backend_name, "items": records}, indent=2))
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(args.input) as im:
            out_im = resolver.master_to_exact_size(im, target_w, target_h)
        out_im.save(args.output, format="PNG", optimize=False, compress_level=6)
        print(json.dumps({"output": str(args.output), "size": [target_w, target_h], "backend": resolver.backend_name}))


if __name__ == "__main__":
    main()
