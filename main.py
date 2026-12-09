"""Astral Age Sprint entrypoint.

Hands the judges the stills sheet: copies keyframes.jpg (the 8-still
sheet sampled from video.mp4) into the output folder as entry.png
and prints where it landed.
"""

import os
import shutil
import sys


def sheet_location():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "keyframes.jpg")


def hand_in_sheet():
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(target_dir, exist_ok=True)
    destination = os.path.join(target_dir, "entry.png")
    source = sheet_location()
    if not os.path.isfile(source):
        sys.exit("keyframes.jpg is missing beside main.py")
    shutil.copyfile(source, destination)
    print(destination)


if __name__ == "__main__":
    hand_in_sheet()
