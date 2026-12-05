"""Build a 5x4 overview GIF from the wechat 240px GIFs (all 12 frames x 160 ms)."""
import glob, subprocess, tempfile, os, sys
from PIL import Image, ImageSequence
import imageio_ffmpeg
src = sorted(glob.glob(sys.argv[1] + "/wechat/*.gif")); out = sys.argv[2]
assert len(src) == 20
cols, cell = 5, 200
seqs = [[f.convert("RGBA").resize((cell, cell), Image.LANCZOS) for f in ImageSequence.Iterator(Image.open(p))] for p in src]
n = max(len(s) for s in seqs)
tmp = tempfile.mkdtemp()
for i in range(n):
    canvas = Image.new("RGB", (cols * cell, 4 * cell), (251, 238, 225))
    for k, s in enumerate(seqs):
        fr = s[i % len(s)]
        canvas.paste(fr, ((k % cols) * cell, (k // cols) * cell), fr)
    canvas.save(f"{tmp}/{i:03d}.png")
ff = imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "6.25", "-i", f"{tmp}/%03d.png", "-vf",
                "split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
                "-loop", "0", out], check=True)
print(out, os.path.getsize(out) // 1024, "KB")
