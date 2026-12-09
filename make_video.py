#!/usr/bin/env python3
"""Astral Age Sprint: One Minute of Star Magic.

Builds the entry video for the make.fun bounty
u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.

Pipeline
--------
1. Six ~10-second vertical clips are generated with a generative video
   model from the prompts in CLIP_PROMPTS below (the same character and
   style blocks are reused verbatim so the traveller is recognisably the
   same person in every shot). The generated clips are expected in
   ``clips/clip1.mp4`` .. ``clips/clip6.mp4`` next to this file.
2. Each clip is normalised to 1080x1920 at 30 fps (centre-crop to 9:16
   when a clip comes back in another aspect; never stretched, no bars).
3. The shots are joined with 0.4 s crossfades.
4. An original synth-pad soundtrack is synthesised procedurally (slow
   chord pads + a shimmering arpeggio; no samples, no borrowed music)
   and muxed in as AAC.
5. The result is encoded as H.264 (yuv420p) in ``video.mp4`` and the
   judge sheet ``keyframes.jpg`` is produced with the exact ffmpeg /
   ffprobe commands given in competition.yaml.

Usage:  python3 make_video.py
Requires: ffmpeg + ffprobe on PATH, numpy.
"""

import math
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _find_clips_dir():
    """Generated clips live in clips/ beside this file, or in the
    sibling astral-scratch/clips/ working folder used while building."""
    candidates = [
        os.environ.get("ASTRAL_CLIPS_DIR", ""),
        os.path.join(HERE, "clips"),
        os.path.join(HERE, "..", "astral-scratch", "clips"),
    ]
    for cand in candidates:
        if cand and os.path.exists(os.path.join(cand, "clip1.mp4")):
            return os.path.abspath(cand)
    return os.path.join(HERE, "clips")


CLIPS_DIR = _find_clips_dir()
WORK_DIR = os.path.join(HERE, "_work")
VIDEO_PATH = os.path.join(HERE, "video.mp4")
KEYFRAMES_PATH = os.path.join(HERE, "keyframes.jpg")
AUDIO_PATH = os.path.join(WORK_DIR, "pads.wav")

WIDTH, HEIGHT, FPS = 1080, 1920, 30
CROSSFADE = 0.4          # seconds of xfade between neighbouring shots
CRF = 31                 # v1 CRF 25 -> 38 MB, v2 CRF 30 -> 21.3 MB; 31 < 20 MB

# Per-shot edit: (head trim s, source seconds used, playback speed).
# Revision 2 (after viewing the v1 sheet): the uniform 0.5 s trim left
# still 1 before the sigil ignites and still 2 with the traveller half
# out of frame at the temple entrance. Each shot now starts deeper into
# its clip and plays slightly slowed, so every sampled still lands on a
# settled, character-forward moment of a shot that really plays:
#   1 sigil sun igniting, 2 temple mid-walk, 3 crystal emerging,
#   4 crystal bloom, 5 crescent boat, 6 staff raised over monoliths,
#   7 sigil array climax, 8 finale on the ring platform.
SEGMENTS = [
    (2.0, 7.6, 0.85),    # clip1 opening hero
    (1.8, 7.8, 0.90),    # clip2 pyramid temple
    (2.2, 7.4, 0.90),    # clip3 crystal cavern
    (0.8, 8.6, 0.85),    # clip4 crescent boat
    (0.3, 9.2, 0.78),    # clip5 sigil array climax
    (0.6, 8.8, 0.90),    # clip6 finale
]

CHARACTER = (
    "an original hooded traveller in a deep teal hooded cloak with a chrome "
    "crescent clasp, carrying a tall crystal staff with a glowing violet "
    "crystal, face softly shadowed by the hood, no real person"
)
STYLE = (
    "1980s New Age space magic fantasy, airbrushed nebula skies in magenta "
    "and teal, chrome geometry, glowing golden sigils, neon rim light, "
    "sense of wonder, vertical 9:16 portrait composition, cinematic, "
    "no text, no watermark, no logo"
)

CLIP_PROMPTS = [
    # 1 — opening hero shot
    f"{CHARACTER} stands on a floating chrome ring platform high above a "
    f"nebula sea and raises her crystal staff as a huge rotating golden "
    f"sigil ring ignites behind her, comet streaks crossing the sky. {STYLE}",
    # 2 — chrome pyramid temple
    f"{CHARACTER} walks slowly through a temple of floating chrome pyramids "
    f"and prisms, neon reflections on a mirror floor, small glowing sigils "
    f"drifting like fireflies around her. {STYLE}",
    # 3 — crystal cavern
    f"{CHARACTER} touches a giant glowing crystal in a crystal cavern and "
    f"light blooms through the surrounding crystals in violet and cyan "
    f"glow. {STYLE}",
    # 4 — crescent boat on a river of stars
    f"{CHARACTER} rides a chrome crescent boat across a river of stars "
    f"between nebula clouds, her staff trailing ribbons of light behind "
    f"the boat. {STYLE}",
    # 5 — climax spell
    f"{CHARACTER} casts a spell as an enormous rotating golden sigil array "
    f"opens in the sky above chrome monoliths, a comet shower falling, "
    f"her cloak billowing in cosmic wind. {STYLE}",
    # 6 — finale, back on the ring platform
    f"{CHARACTER} stands again on the floating chrome ring platform at "
    f"nebula dawn in rose and gold, plants her crystal staff, and the "
    f"golden sigil ring stands complete and calm around her, hopeful "
    f"ending. {STYLE}",
]


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def probe_duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path], text=True)
    return float(out.strip())


# ---------------------------------------------------------------- audio

# Chord voicings (Hz) for a slow New Age pad progression.
# Cmaj9 -> Am9 -> Fmaj9 -> G6, each held for a quarter of the runtime.
def _hz(midi):
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


CHORDS = [
    [_hz(m) for m in (48, 55, 59, 62, 64)],   # Cmaj9: C3 G3 B3 D4 E4
    [_hz(m) for m in (45, 52, 55, 59, 64)],   # Am9:   A2 E3 G3 B3 E4
    [_hz(m) for m in (41, 48, 52, 55, 57)],   # Fmaj9: F2 C3 E3 G3 A3
    [_hz(m) for m in (43, 50, 55, 59, 64)],   # G6:    G2 D3 G3 B3 E4
]
ARP_NOTES = [_hz(m) for m in (72, 76, 79, 83, 79, 76)]  # gentle shimmer


def synth_audio(duration, path, sample_rate=44100):
    """Original procedural synth pads + arpeggio, written as 16-bit WAV."""
    n = int(duration * sample_rate)
    t = np.arange(n) / sample_rate
    mix = np.zeros((n, 2), dtype=np.float64)

    chord_len = duration / len(CHORDS)
    for ci, chord in enumerate(CHORDS):
        start = int(ci * chord_len * sample_rate)
        # Each pad overlaps the next by 2 s so the progression breathes.
        end = min(n, int(((ci + 1) * chord_len + 2.0) * sample_rate))
        seg_t = t[start:end] - t[start]
        env = np.minimum(1.0, seg_t / 2.5)                     # slow attack
        tail = np.clip((seg_t[-1] - seg_t) / 2.0, 0.0, 1.0)    # slow release
        env = env * np.minimum(1.0, tail + 0.15)
        for vi, freq in enumerate(chord):
            # Two slightly detuned sines per voice = warm chorus pad.
            for detune, gain in ((0.0, 0.16), (1.7, 0.10)):
                wave_ = np.sin(2 * np.pi * (freq + detune) * seg_t + vi)
                # Slow tremolo keeps the pad alive without pulsing hard.
                wave_ *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.07 * seg_t + vi)
                pan = 0.35 + 0.3 * (vi / max(1, len(chord) - 1))
                mix[start:end, 0] += wave_ * env * gain * (1.0 - pan * 0.5)
                mix[start:end, 1] += wave_ * env * gain * (0.5 + pan * 0.5)

    # Shimmering arpeggio: soft sine plucks, one every 0.75 s.
    step = 0.75
    for k, onset in enumerate(np.arange(1.0, duration - 1.0, step)):
        freq = ARP_NOTES[k % len(ARP_NOTES)]
        s = int(onset * sample_rate)
        e = min(n, s + int(1.6 * sample_rate))
        seg_t = t[s:e] - t[s]
        env = np.exp(-seg_t * 2.2) * np.minimum(1.0, seg_t / 0.02)
        tone = np.sin(2 * np.pi * freq * seg_t) + 0.3 * np.sin(4 * np.pi * freq * seg_t)
        pan = 0.5 + 0.35 * math.sin(k * 1.7)
        mix[s:e, 0] += tone * env * 0.07 * (1.0 - pan * 0.4)
        mix[s:e, 1] += tone * env * 0.07 * (0.6 + pan * 0.4)

    # Overall fade in / out.
    fade_in = int(2.0 * sample_rate)
    fade_out = int(3.0 * sample_rate)
    mix[:fade_in] *= np.linspace(0.0, 1.0, fade_in)[:, None]
    mix[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)[:, None]

    peak = np.max(np.abs(mix)) or 1.0
    mix = mix / peak * 0.82
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    print(f"audio: {path} ({duration:.2f}s)")


# ---------------------------------------------------------------- video

def normalise_clip(src, dst, head, source_seconds, speed):
    """Scale/crop one generated clip to 1080x1920, 30 fps, edited.

    ``head`` seconds are trimmed from the clip start, ``source_seconds``
    of source are kept, and playback is retimed by ``speed`` (< 1 slows
    the shot down, which suits the drifting, dreamlike motion).
    """
    vf = (
        f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={WIDTH}:{HEIGHT},"
        f"trim=duration={source_seconds},"
        f"setpts=(PTS-STARTPTS)/{speed},"
        f"fps={FPS},format=yuv420p"
    )
    run(["ffmpeg", "-v", "error", "-y",
         "-ss", str(head), "-i", src,
         "-vf", vf, "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", dst])


def assemble(segments, audio_path, out_path):
    """Join normalised segments with xfades and mux the synth audio."""
    inputs = []
    for seg in segments:
        inputs += ["-i", seg]
    inputs += ["-i", audio_path]

    durations = [probe_duration(s) for s in segments]
    total = sum(durations) - CROSSFADE * (len(segments) - 1)
    print(f"segments: {[round(d, 2) for d in durations]} -> {total:.2f}s")

    # xfade chain: [0][1] -> v1, [v1][2] -> v2, ...
    filters = []
    label = "0:v"
    offset = durations[0] - CROSSFADE
    for i in range(1, len(segments)):
        out_label = f"v{i}"
        filters.append(
            f"[{label}][{i}:v]xfade=transition=fade:"
            f"duration={CROSSFADE}:offset={offset:.3f}[{out_label}]")
        label = out_label
        offset += durations[i] - CROSSFADE
    filtergraph = ";".join(filters)

    audio_index = len(segments)
    run(["ffmpeg", "-v", "error", "-y", *inputs,
         "-filter_complex", filtergraph,
         "-map", f"[{label}]", "-map", f"{audio_index}:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", str(CRF),
         "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "160k", "-shortest",
         "-movflags", "+faststart", out_path])
    return total


def make_keyframes(video_path, out_path):
    """Judge sheet, built with the exact commands from competition.yaml."""
    duration = probe_duration(video_path)
    stills = []
    for i in range(8):
        ts = (i + 0.5) * duration / 8
        still = os.path.join(WORK_DIR, f"still-{i}.png")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ts:.3f}",
             "-i", video_path, "-frames:v", "1",
             "-vf", "scale=248:441:force_original_aspect_ratio=decrease,"
                    "pad=248:441:(ow-iw)/2:(oh-ih)/2:black", still])
        stills.append(still)
    run(["ffmpeg", "-v", "error", "-y",
         "-i", os.path.join(WORK_DIR, "still-%d.png"),
         "-vf", "tile=4x2:padding=4:color=black",
         "-frames:v", "1", "-q:v", "3", out_path])
    size = os.path.getsize(out_path)
    if size > 1_048_576:  # gate cap: rerun the last command at -q:v 8
        run(["ffmpeg", "-v", "error", "-y",
             "-i", os.path.join(WORK_DIR, "still-%d.png"),
             "-vf", "tile=4x2:padding=4:color=black",
             "-frames:v", "1", "-q:v", "8", out_path])
    print(f"keyframes: {out_path} ({os.path.getsize(out_path)} bytes)")


def main():
    os.makedirs(WORK_DIR, exist_ok=True)
    sources = [os.path.join(CLIPS_DIR, f"clip{i}.mp4") for i in range(1, 7)]
    missing = [s for s in sources if not os.path.exists(s)]
    if missing:
        print("Missing generated clips (generate them from CLIP_PROMPTS):")
        for m in missing:
            print("  ", m)
        sys.exit(1)

    segments = []
    for i, (src, (head, seconds, speed)) in enumerate(
            zip(sources, SEGMENTS), start=1):
        dst = os.path.join(WORK_DIR, f"seg{i}.mp4")
        normalise_clip(src, dst, head, seconds, speed)
        segments.append(dst)

    total = sum(probe_duration(s) for s in segments) \
        - CROSSFADE * (len(segments) - 1)
    synth_audio(total, AUDIO_PATH)
    assemble(segments, AUDIO_PATH, VIDEO_PATH)
    make_keyframes(VIDEO_PATH, KEYFRAMES_PATH)
    print(f"done: {VIDEO_PATH} ({os.path.getsize(VIDEO_PATH)} bytes)")


if __name__ == "__main__":
    main()
