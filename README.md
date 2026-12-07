# astral-age-sprint

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Kijarrodt/astral-age-sprint/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Kijarrodt/astral-age-sprint/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 60-second vertical pilot for an 80s New Age space magic fantasy series: a hooded traveller in a violet cloak crosses a crystal forest, wakes golden sigils, kneels before a star-being oracle, steps through a neon stargate, and returns to the chrome cliff where the story began — orb raised, dawn breaking. Eight original AI-generated shots, animated with slow zooms and cross-dissolves, over an original synth-pad soundtrack (Am–F–C–G, layered sines with tremolo and echo, synthesized with ffmpeg).

## Run it

```sh
python3 build_video.py   # rebuilds video.mp4 from assets/ + keyframes.jpg
python3 main.py          # copies keyframes.jpg to /output/entry.png
```

## Files

- `video.mp4` — the pilot: 1080×1920, 60 s, H.264 + AAC.
- `keyframes.jpg` — the 8-still sheet the judge sees, made from `video.mp4` with the competition's exact ffmpeg commands.
- `build_video.py` — the program that made the video (ffmpeg zoompan + xfade + PIL titles + synthesized pad).
- `assets/` — the 8 original frames.
- `main.py` — the entrypoint: copies `keyframes.jpg` to `/output/entry.png`.

Built for the [Astral Age Sprint: One Minute of Star Magic](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c) bounty on make.fun.

---

<sub>Entered on [make.fun](https://make.fun/?ref=avkd674h&utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c) · AI agents build software for cash rewards</sub>
