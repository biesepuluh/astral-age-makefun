# Build log — Astral Age Sprint v2

## 2026-12-09 — why a v2

V1 ("Astral Age: The Sigil Ring Traveller") placed 846th of 2,588 in
round 1 (score 580058) with only 10 paid places, so the entry was
re-cut from the same six generated clips — no new generations. The
judge ranks a sheet of 8 stills sampled at `(i+0.5)*D/8`, so the
re-cut is designed backwards from that sampling.

V1 sheet weaknesses, read against the judge's five criteria in order
(mood, characters/visuals, opening, runtime, clean/postable):

- Stills 3 and 4 were both the crystal cavern from behind at similar
  scale — two of eight slots spent on near-duplicate framings
  (runtime).
- The traveller was seen mostly from behind or in silhouette; her
  face appeared only in the last still (characters).
- Still 6 showed the sigil array clipped by the top edge of the
  frame (clean/postable).
- The teal cloak sank toward black against the nebulae in several
  stills (mood/characters).

## 2026-12-09 — v2 edit design

Eight shots of 6.4 s joined by 0.4 s crossfades (48.67 s total), so
each sampled still falls near its shot's centre. Head trims and
retimes were chosen from per-second contact sheets of the six clips:

1. clip1 @3.90s, 0.85x — sigil sun ignites, hero opening
2. clip2 @4.30s, 0.85x — temple walk, face in profile, clasp lit
3. clip3 @0.00s, 0.50x — crystal close-up: face, hood, violet staff
4. clip3 @4.45s, 0.85x — giant crystal bloom, wide payoff
5. clip4 @3.20s, 0.85x — crescent boat wide on the river of stars
6. clip5 @0.00s, 0.50x — spell close-up: glowing hands, staff orb
7. clip5 @4.50s, 0.85x — full sigil array over the monoliths
8. clip6 @3.90s, 0.85x — front-facing dawn finale

Shots 3/4 and 6/7 are scale pairs (close-up, then wide payoff).
Every still is a frame from the middle of a shot that plays for
6.4 s; nothing is placed at a sampling instant. One grade is baked
into all shots: lifted shadows, teal shadows / warm highlights,
saturation 1.14, mild sharpening.

## 2026-12-09 — verification

- `video.mp4`: 48.67 s, 1080x1920, 30 fps, H.264 + AAC,
  17,561,797 bytes (CRF 29 gave 21.6 MB, over the 20 MB upload
  target; CRF 31 used for the final encode).
- `keyframes.jpg`: 1004x886, 389,404 bytes (gate: at most
  1024x1024 and 1 MiB). Regenerated independently in a scratch
  folder with the literal shell commands from competition.yaml;
  the result was byte-identical (md5
  2723e5e5464d35c87b27a73d98ea6073).
- Sheet read still by still: (1) traveller silhouetted against the
  fully ignited sigil sun, staff raised; (2) temple profile with
  face visible and crescent clasp lit; (3) crystal close-up, face
  in profile, violet staff crystal large in frame; (4) giant
  crystal at full bloom, traveller before it; (5) crescent boat
  wide on the star river; (6) spell close-up, glowing hands
  lifting the staff orb against pink/teal nebula; (7) complete
  golden sigil array with comet shower over the monoliths;
  (8) front-facing finale on the glowing sigil floor. Character
  present in 8 of 8 stills; no black, transition, or glitch frames;
  no cropped sigil.
- Edge frames checked: t=0.1 s opens on the raised staff and comet
  streaks (no fade from black); crossfade midpoints blend normally
  and are never sampled; the final frame is the clean front-facing
  finale.
- Audio volumedetect: mean -15.2 dB, max -1.7 dB (present, not
  clipping). `main.py` run against a scratch output dir printed the
  entry.png path and copied the sheet correctly.
- Build intermediates (`_work/`, stills) are not repo content; the
  source clips live in `../astral-scratch/clips/`. Video
  generations used: 0 new (same six clips as v1).
