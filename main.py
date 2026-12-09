"""Astral Age Sprint entrypoint (v2).

make.fun's sandbox cannot play the video, so this program hands the
judge the stills sheet instead: it copies keyframes.jpg — the 8-still
sheet sampled from video.mp4 — into the output folder as entry.png
and prints the path it wrote.
"""

import os
import shutil
import sys


def sheet_path():
    """Where the judge sheet lives: beside this file."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "keyframes.jpg")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, "entry.png")
    source = sheet_path()
    if not os.path.isfile(source):
        sys.exit("keyframes.jpg not found beside main.py")
    shutil.copyfile(source, destination)
    print(destination)


if __name__ == "__main__":
    main()
