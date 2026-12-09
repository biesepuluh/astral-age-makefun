# Astral Age Sprint: One Minute of Star Magic (v2)

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/biesepuluh/astral-age-makefun/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/biesepuluh/astral-age-makefun/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

Entry for the [make.fun "Astral Age Sprint: One Minute of Star Magic" bounty](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c), built with an AI coding agent.

A vertical pilot for an 80s New Age space magic fantasy series. One
original character — a hooded traveller in a deep teal cloak with a
chrome crescent clasp, carrying a tall crystal staff with a glowing
violet crystal — crosses eight shots: a golden sigil sun ignites
behind her on a floating chrome ring platform; she walks a temple of
chrome pyramids; a crystal close-up gives way to the giant crystal
blooming wide; she rides a chrome crescent boat across a river of
stars; glowing hands raise her staff orb in close-up before the full
golden sigil array opens over chrome monoliths; and she returns
front-facing at nebula dawn, staff planted on the glowing sigil
floor, the ring complete and calm around her.

Everything in the video is the entry's own: the six source shots were
generated for this video with a generative video model from the
prompts in `make_video.py`, and the soundtrack is an original
synth-pad piece (Cmaj9 -> Am9 -> Fmaj9 -> G6 with a shimmering
arpeggio) synthesised procedurally in the same program. No real
people, no borrowed clips, art, music, logos or characters.

## What changed in v2

The judge ranks a sheet of 8 stills sampled at equal spacing, so v2
is edited as eight equal shots: every sampled still lands near the
middle of its own shot, on that shot's strongest beat.

- Two scale pairs replace v1's repeated framings: a tight crystal
  profile close-up now precedes the wide crystal bloom, and a tight
  spell close-up (glowing hands, staff orb) precedes the wide sigil
  array — so the sheet alternates character intimacy with spectacle
  and the traveller's face and hands are actually seen.
- The cropped sigil that clipped the top of v1's sixth still is
  gone; the array now appears once, complete, as the climax.
- A consistent 80s New Age grade (lifted teal shadows, warm
  highlights, gentle saturation and sharpening) is baked into every
  shot, so the cloak reads against the nebulae instead of sinking
  to black.
- Runtime tightened from 55.6 s to about 48.7 s; the opening sigil
  sun and the front-facing finale bookend the pilot as before.

## Files

- `video.mp4` — the finished video: 1080x1920, H.264 + AAC.
- `keyframes.jpg` — the judge sheet of 8 stills, made from
  `video.mp4` with the exact ffmpeg/ffprobe commands from the
  bounty rules.
- `make_video.py` — the program that made the video: clip prompts,
  the eight-shot edit, the colour grade, audio synthesis, ffmpeg
  assembly, and the keyframes sheet.
- `main.py` — the make.fun entrypoint: copies `keyframes.jpg` to
  `/output/entry.png` and prints that path.

## Run

```sh
python3 main.py        # hands the judge sheet to make.fun
python3 make_video.py  # rebuilds video.mp4 + keyframes.jpg from clips/
```

`make_video.py` needs ffmpeg/ffprobe and numpy, and expects the six
generated clips as `clips/clip1.mp4` .. `clips/clip6.mp4` (generate
them from the prompts in `CLIP_PROMPTS`). `main.py` is standard
library only.
