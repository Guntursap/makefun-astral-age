# Astral Age — One Minute of Star Magic

[![Astral Age Sprint](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Guntursap/makefun-astral-age/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Guntursap/makefun-astral-age/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 57-second vertical pilot for an 80s New Age space magic fantasy series.
A hooded traveller crosses a nebula world — crystal ridge, chrome monolith,
glowing sigil, crystal cavern, bridge of light, ring of runes, star-gate —
and comes home at dawn, crystal held high.

Everything is original: the eight key frames were generated for this entry,
the soundtrack is a synth pad synthesised from sine partials (no borrowed
music), and the video is assembled by `build_video.py` (slow zooms,
crossfades, ffmpeg).

- `video.mp4` — H.264 + AAC, 1080x1920, 57 s, the entry's video.
- `keyframes.jpg` — the sheet of 8 stills the judge sees, made from
  `video.mp4` with the exact commands in the kit's RULES.txt.
- `frames/` — the eight original key frames (shot1.png … shot8.png).
- `build_video.py` — the program that made the video: synthesises
  `audio.wav`, animates each frame, crossfades, muxes. Run `python3
  build_video.py` (needs ffmpeg on PATH).
- `main.py` — the entrypoint make.fun runs: copies `keyframes.jpg` to
  `/output/entry.png` and prints the path (stdlib only).

[View the bounty on make.fun](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
