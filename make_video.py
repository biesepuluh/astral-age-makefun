#!/usr/bin/env python3
"""Astral Age Sprint — v2 build ("The Sigil Ring Traveller, re-cut").

Rebuilds the make.fun entry video for bounty
u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c from the
same six generated source clips as v1, but with a new edit designed
around how the judge actually sees the entry: a sheet of 8 stills
sampled at (i + 0.5) * D / 8.

Edit design
-----------
The video is eight shots of equal length (6.4 s each, joined by 0.4 s
crossfades, 48.4 s total), so every sampled still lands near the
middle of its own shot — never on a transition, never on a dead frame:

  1. Sigil-sun ignition   clip1  the golden ring sun flares up behind
                                 the traveller as she raises her staff
  2. Pyramid temple walk  clip2  profile walk past chrome prisms,
                                 crescent clasp catching the light
  3. Crystal close-up     clip3  tight profile: face, hood and the
                                 violet crystal staff fill the frame
  4. Crystal bloom        clip3  wide: the giant crystal answers
  5. Crescent boat        clip4  wide: the chrome boat crosses a
                                 river of stars
  6. Spell close-up       clip5  tight: glowing hands lift the staff
                                 orb, magic gathering
  7. Sigil array climax   clip5  wide: the full golden array opens
                                 over the monoliths, comet shower
  8. Dawn finale          clip6  front-facing on the glowing sigil
                                 floor, staff planted, ring complete

Shots 3/4 and 6/7 are deliberate scale pairs (close-up, then the wide
payoff), so the sheet alternates character intimacy with spectacle
instead of repeating one framing. The traveller is on screen in all
eight shots, opens the video in shot 1, and returns front-facing in
shot 8.

Grade
-----
One consistent 80s New Age grade is applied to every shot: shadows
lifted a touch so the teal cloak reads against the nebulae, a
teal-in-the-shadows / warm-in-the-highlights split tone, modest
saturation, and a whisper of sharpening. The grade is baked into the
video, so the judge sheet (sampled from the video) carries it too.

Audio
-----
An original procedural synth-pad piece (Cmaj9 -> Am9 -> Fmaj9 -> G6
with a shimmering arpeggio), synthesised with numpy; no samples and
no borrowed music. Motion and sound are not judged, but the rules
require a real, postable video file with a sound track.

Output
------
video.mp4 (1080x1920, H.264 + AAC, ~48 s) and keyframes.jpg, the
8-still judge sheet produced with the exact ffmpeg/ffprobe commands
from competition.yaml.

Usage:  python3 make_video.py
Requires: ffmpeg + ffprobe on PATH, numpy, and the six source clips
as clips/clip1.mp4 .. clips/clip6.mp4 (or in ../astral-scratch/clips).
"""

import math
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

WIDTH, HEIGHT, FPS = 1080, 1920, 30
SHOT_SECONDS = 6.4        # every shot is this long after retiming
CROSSFADE = 0.4           # xfade overlap between neighbouring shots
CRF = 31                  # CRF 29 gave 21.6 MB; 31 lands under 20 MB
                          # (the judge sheet is 248x441 per still, far
                          # below the size where one CRF step shows)

# (clip number, head trim in source seconds, playback speed).
# Source seconds consumed = SHOT_SECONDS * speed. Head trims were
# picked frame by frame from per-second contact sheets so that the
# still sampled at each shot's centre is the shot's strongest beat:
#   shot 1 centre -> source ~6.5 s: sigil sun fully ignited
#   shot 2 centre -> source ~6.9 s: temple profile, clasp glowing
#   shot 3 centre -> source ~1.6 s: crystal close-up profile
#   shot 4 centre -> source ~7.2 s: giant crystal at full bloom
#   shot 5 centre -> source ~5.9 s: crescent boat wide on star river
#   shot 6 centre -> source ~1.6 s: glowing hands raising the orb
#   shot 7 centre -> source ~7.3 s: sigil array complete, comets
#   shot 8 centre -> source ~6.8 s: front-facing finale portrait
SHOTS = [
    (1, 3.90, 0.85),   # sigil-sun ignition, hero opening
    (2, 4.30, 0.85),   # pyramid temple walk
    (3, 0.00, 0.50),   # crystal close-up (slow, dreamy push-in feel)
    (3, 4.45, 0.85),   # crystal bloom, wide payoff
    (4, 3.20, 0.85),   # crescent boat on the river of stars
    (5, 0.00, 0.50),   # spell close-up, magic gathering
    (5, 4.50, 0.85),   # sigil array climax over the monoliths
    (6, 3.90, 0.85),   # dawn finale, front-facing
]

# The prompts the six source clips were generated from (kept here so
# the entry documents how its own footage was made). One character
# block and one style block, reused verbatim in every prompt.
CHARACTER = (
    "an original hooded traveller in a deep teal hooded cloak with a "
    "chrome crescent clasp, carrying a tall crystal staff with a "
    "glowing violet crystal, face softly shadowed by the hood, "
    "no real person"
)
STYLE = (
    "1980s New Age space magic fantasy, airbrushed nebula skies in "
    "magenta and teal, chrome geometry, glowing golden sigils, neon "
    "rim light, sense of wonder, vertical 9:16 portrait composition, "
    "cinematic, no text, no watermark, no logo"
)
CLIP_PROMPTS = [
    f"{CHARACTER} stands on a floating chrome ring platform high above "
    f"a nebula sea and raises her crystal staff as a huge rotating "
    f"golden sigil ring ignites behind her, comet streaks crossing "
    f"the sky. {STYLE}",
    f"{CHARACTER} walks slowly through a temple of floating chrome "
    f"pyramids and prisms, neon reflections on a mirror floor, small "
    f"glowing sigils drifting like fireflies around her. {STYLE}",
    f"{CHARACTER} touches a giant glowing crystal in a crystal cavern "
    f"and light blooms through the surrounding crystals in violet "
    f"and cyan glow. {STYLE}",
    f"{CHARACTER} rides a chrome crescent boat across a river of "
    f"stars between nebula clouds, her staff trailing ribbons of "
    f"light behind the boat. {STYLE}",
    f"{CHARACTER} casts a spell as an enormous rotating golden sigil "
    f"array opens in the sky above chrome monoliths, a comet shower "
    f"falling, her cloak billowing in cosmic wind. {STYLE}",
    f"{CHARACTER} stands again on the floating chrome ring platform "
    f"at nebula dawn in rose and gold, plants her crystal staff, and "
    f"the golden sigil ring stands complete and calm around her, "
    f"hopeful ending. {STYLE}",
]

# 80s New Age grade, applied identically to every shot.
GRADE = (
    "eq=brightness=0.015:contrast=1.06:saturation=1.14,"
    "curves=all='0/0.03 0.25/0.27 0.5/0.52 0.75/0.77 1/1',"
    "colorbalance=rs=-0.06:gs=0.02:bs=0.10:rm=0.02:gm=0.0:bm=0.04:"
    "rh=0.08:gh=0.03:bh=-0.05,"
    "unsharp=5:5:0.45:5:5:0.0"
)


def clips_dir():
    for cand in (os.environ.get("ASTRAL_CLIPS_DIR", ""),
                 os.path.join(HERE, "clips"),
                 os.path.join(HERE, "..", "astral-scratch", "clips")):
        if cand and os.path.isfile(os.path.join(cand, "clip1.mp4")):
            return os.path.abspath(cand)
    return os.path.join(HERE, "clips")


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def probe_duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path], text=True)
    return float(out.strip())


# ---------------------------------------------------------------- audio

def _hz(midi):
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


CHORDS = [
    [_hz(m) for m in (48, 55, 59, 62, 64)],   # Cmaj9
    [_hz(m) for m in (45, 52, 55, 59, 64)],   # Am9
    [_hz(m) for m in (41, 48, 52, 55, 57)],   # Fmaj9
    [_hz(m) for m in (43, 50, 55, 59, 64)],   # G6
]
ARP_NOTES = [_hz(m) for m in (72, 76, 79, 83, 79, 76)]


def synth_audio(duration, path, sample_rate=44100):
    """Slow detuned-sine pads plus a soft arpeggio, as 16-bit WAV."""
    n = int(duration * sample_rate)
    t = np.arange(n) / sample_rate
    mix = np.zeros((n, 2), dtype=np.float64)

    chord_len = duration / len(CHORDS)
    for ci, chord in enumerate(CHORDS):
        start = int(ci * chord_len * sample_rate)
        end = min(n, int(((ci + 1) * chord_len + 2.0) * sample_rate))
        seg_t = t[start:end] - t[start]
        env = np.minimum(1.0, seg_t / 2.5)
        tail = np.clip((seg_t[-1] - seg_t) / 2.0, 0.0, 1.0)
        env = env * np.minimum(1.0, tail + 0.15)
        for vi, freq in enumerate(chord):
            for detune, gain in ((0.0, 0.16), (1.7, 0.10)):
                tone = np.sin(2 * np.pi * (freq + detune) * seg_t + vi)
                tone *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.07 * seg_t + vi)
                pan = 0.35 + 0.3 * (vi / max(1, len(chord) - 1))
                mix[start:end, 0] += tone * env * gain * (1.0 - pan * 0.5)
                mix[start:end, 1] += tone * env * gain * (0.5 + pan * 0.5)

    for k, onset in enumerate(np.arange(1.0, duration - 1.0, 0.75)):
        freq = ARP_NOTES[k % len(ARP_NOTES)]
        s = int(onset * sample_rate)
        e = min(n, s + int(1.6 * sample_rate))
        seg_t = t[s:e] - t[s]
        env = np.exp(-seg_t * 2.2) * np.minimum(1.0, seg_t / 0.02)
        tone = np.sin(2 * np.pi * freq * seg_t) \
            + 0.3 * np.sin(4 * np.pi * freq * seg_t)
        pan = 0.5 + 0.35 * math.sin(k * 1.7)
        mix[s:e, 0] += tone * env * 0.07 * (1.0 - pan * 0.4)
        mix[s:e, 1] += tone * env * 0.07 * (0.6 + pan * 0.4)

    fade_in = int(2.0 * sample_rate)
    fade_out = int(3.0 * sample_rate)
    mix[:fade_in] *= np.linspace(0.0, 1.0, fade_in)[:, None]
    mix[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)[:, None]

    peak = np.max(np.abs(mix)) or 1.0
    pcm = (mix / peak * 0.82 * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    print(f"audio: {path} ({duration:.2f}s)")


# ---------------------------------------------------------------- video

def build_shot(src, dst, head, speed):
    """Cut one shot: trim, retime, normalise to 1080x1920, grade."""
    source_seconds = SHOT_SECONDS * speed
    vf = (
        f"trim=duration={source_seconds:.3f},"
        f"setpts=(PTS-STARTPTS)/{speed},"
        f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={WIDTH}:{HEIGHT},"
        f"{GRADE},fps={FPS},format=yuv420p"
    )
    run(["ffmpeg", "-v", "error", "-y",
         "-ss", f"{head:.2f}", "-i", src,
         "-vf", vf, "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", dst])


def assemble(shot_paths, audio_path, out_path):
    """Join the eight shots with crossfades and mux the synth audio."""
    inputs = []
    for p in shot_paths:
        inputs += ["-i", p]
    inputs += ["-i", audio_path]

    durations = [probe_duration(p) for p in shot_paths]
    total = sum(durations) - CROSSFADE * (len(shot_paths) - 1)
    print(f"shots: {[round(d, 2) for d in durations]} -> {total:.2f}s")

    filters = []
    label = "0:v"
    offset = durations[0] - CROSSFADE
    for i in range(1, len(shot_paths)):
        out_label = f"v{i}"
        filters.append(
            f"[{label}][{i}:v]xfade=transition=fade:"
            f"duration={CROSSFADE}:offset={offset:.3f}[{out_label}]")
        label = out_label
        offset += durations[i] - CROSSFADE

    run(["ffmpeg", "-v", "error", "-y", *inputs,
         "-filter_complex", ";".join(filters),
         "-map", f"[{label}]", "-map", f"{len(shot_paths)}:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", str(CRF),
         "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "160k", "-shortest",
         "-movflags", "+faststart", out_path])
    return total


def make_keyframes(video_path, out_path, work_dir):
    """Judge sheet, with the exact commands from competition.yaml."""
    duration = probe_duration(video_path)
    for i in range(8):
        ts = (i + 0.5) * duration / 8
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ts:.3f}",
             "-i", video_path, "-frames:v", "1",
             "-vf", "scale=248:441:force_original_aspect_ratio=decrease,"
                    "pad=248:441:(ow-iw)/2:(oh-ih)/2:black",
             os.path.join(work_dir, f"still-{i}.png")])
    sheet_cmd = ["ffmpeg", "-v", "error", "-y",
                 "-i", os.path.join(work_dir, "still-%d.png"),
                 "-vf", "tile=4x2:padding=4:color=black",
                 "-frames:v", "1", "-q:v", "3", out_path]
    run(sheet_cmd)
    if os.path.getsize(out_path) > 1_048_576:  # gate cap: rerun at q8
        sheet_cmd[-2] = "8"
        run(sheet_cmd)
    print(f"keyframes: {out_path} ({os.path.getsize(out_path)} bytes)")


def main():
    src_dir = clips_dir()
    sources = {i: os.path.join(src_dir, f"clip{i}.mp4") for i in range(1, 7)}
    missing = [p for p in sources.values() if not os.path.isfile(p)]
    if missing:
        print("Missing source clips (generate them from CLIP_PROMPTS):")
        for m in missing:
            print("  ", m)
        sys.exit(1)

    work_dir = os.path.join(HERE, "_work")
    os.makedirs(work_dir, exist_ok=True)

    shot_paths = []
    for idx, (clip_no, head, speed) in enumerate(SHOTS, start=1):
        dst = os.path.join(work_dir, f"shot{idx}.mp4")
        build_shot(sources[clip_no], dst, head, speed)
        shot_paths.append(dst)

    total = sum(probe_duration(p) for p in shot_paths) \
        - CROSSFADE * (len(shot_paths) - 1)
    audio_path = os.path.join(work_dir, "pads.wav")
    synth_audio(total, audio_path)

    video_path = os.path.join(HERE, "video.mp4")
    assemble(shot_paths, audio_path, video_path)
    make_keyframes(video_path, os.path.join(HERE, "keyframes.jpg"), work_dir)
    print(f"done: {video_path} ({os.path.getsize(video_path)} bytes)")


if __name__ == "__main__":
    main()
