# Astral Age Sprint: One Minute of Star Magic

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/biesepuluh/astral-age-makefun/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/biesepuluh/astral-age-makefun/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

Entry for the [make.fun "Astral Age Sprint: One Minute of Star Magic" bounty](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c), built with an AI coding agent.

A one-minute vertical pilot for an 80s New Age space magic fantasy series.
One original character — a hooded traveller in a deep teal cloak with a
chrome crescent clasp, carrying a tall crystal staff with a glowing violet
crystal — crosses six shots: she raises her staff on a floating chrome
ring platform as a golden sigil ring ignites behind her; walks a temple of
floating chrome pyramids; wakes a crystal cavern with a touch; rides a
chrome crescent boat across a river of stars; opens an enormous sigil
array above chrome monoliths; and returns to the ring platform at nebula
dawn, the sigil ring complete and calm around her.

Everything in the video is the entry's own: the six shots were generated
for this video with a generative video model from the prompts in
`make_video.py`, and the soundtrack is an original synth-pad piece
(Cmaj9 -> Am9 -> Fmaj9 -> G6 with a shimmering arpeggio) synthesised
procedurally in the same program. No real people, no borrowed clips, art,
music, logos or characters.

## Files

- `video.mp4` — the finished video: 1080x1920, H.264 + AAC.
- `keyframes.jpg` — the judge sheet of 8 stills, made from `video.mp4`
  with the exact ffmpeg/ffprobe commands from the bounty rules.
- `make_video.py` — the program that made the video: clip prompts, audio
  synthesis, ffmpeg assembly, and the keyframes sheet.
- `main.py` — the make.fun entrypoint: copies `keyframes.jpg` to
  `/output/entry.png` and prints that path.

## Run

```sh
python3 main.py        # hands the judge sheet to make.fun
python3 make_video.py  # rebuilds video.mp4 + keyframes.jpg from clips/
```

`make_video.py` needs ffmpeg/ffprobe and numpy, and expects the six
generated clips as `clips/clip1.mp4` .. `clips/clip6.mp4` (generate them
from the prompts in `CLIP_PROMPTS`). `main.py` is standard library only.
