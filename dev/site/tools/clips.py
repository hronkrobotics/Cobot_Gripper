"""The clips in the row on top of the front page: 600 x 400, a few seconds each, without sound, with a first picture for slow lines.

    python dev/site/tools/clips.py                  all of them. Needs Pillow and ffmpeg (or the Python package imageio-ffmpeg)
    python dev/site/tools/clips.py tubes iris       only these
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

SITE = Path(__file__).resolve().parent.parent
FFMPEG = shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()
PICKING, TUBES, RAIL = SITE / "video/picking.mp4", SITE / "video/tubes.mp4", SITE.parent / "simulation/mujoco/results/rail/media/picking.mp4"
SMALL = "scale=600:400"
WIDER = "scale=-2:400,pad=600:400:78:0,fillborders=left=80:right=80:mode=smear"      # the drive films are square
# name: film, first second, length, what is cut out of the picture
CLIPS = {
    "table": (PICKING, 0, 4.4, "crop=1620:1080:150:0," + SMALL),
    "link": (SITE / "video/mechanism_link.mp4", 0, 60, WIDER),
    "grip": (PICKING, 5.0, 4.6, "crop=1440:960:260:60," + SMALL),
    "rail": (SITE / "video/mechanism_rail.mp4", 0, 60, WIDER),
    "bin": (RAIL, 14.2, 4.4, "crop=1290:860:330:20," + SMALL),
    "tubes": (TUBES, 1.9, 4.6, "crop=960:640:120:60," + SMALL),
    "iris": (SITE / "video/mechanism_iris.mp4", 0, 60, WIDER),
}


def run(*words):
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *map(str, words)], check=True)


with tempfile.TemporaryDirectory() as folder:
    for name in sys.argv[1:] or CLIPS:
        film, start, length, cut = CLIPS[name]
        out, first = SITE / f"video/clip_{name}.mp4", Path(folder) / "first.png"
        run("-ss", start, "-t", length, "-i", film, "-vf", cut + ",fps=30", "-an", "-c:v", "libx264", "-preset", "veryslow", "-crf", 25, "-pix_fmt", "yuv420p", "-movflags", "+faststart", out)
        run("-i", out, "-frames:v", 1, first)
        Image.open(first).convert("RGB").save(SITE / f"img/clip_{name}.webp", quality=82, method=6)
        print(f"{name}: {out.stat().st_size // 1000} kB")
