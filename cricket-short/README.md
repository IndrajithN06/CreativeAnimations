# The Golden Bat — cartoon cricket Short

A 23-second vertical (1080×1920, 30 fps) animated Short: thick-outline, big-head cartoon style.
Everything (characters, backgrounds, music, SFX) is generated from code, so there are no third-party assets.

## Story
1. **0–7.5s** Lineup pan. A living "Golden Bat" trophy hops past eight cricketers ("WHO IS THE REAL G.O.A.T?").
2. **7.5–11.5s** It picks #99: gold glow, hearts, the other players turn into ghosts.
3. **11.5–17s** Night match, last ball, 6 to win. CRACK! A giant SIX, fireworks.
4. **17–20s** "Meanwhile, on the moon..." The ball BONKs the moon.
5. **20–23s** Subscribe end card.

## Build
```bash
./build.sh                # -> out/golden_bat_short.mp4  (~1.5 min)
node preview.js sheet.png 1 8.6 13.25 18.6   # quick contact sheet of chosen times
```
Needs Node + Playwright (Chromium), Python 3 + numpy, and ffmpeg.

## Customise
In `scene.html`, edit the `CONFIG` block at the top for your channel handle and captions.
Edit `CAST` / `HERO` for character looks (skin, hair style, jersey colours, number, pose).
Scene timings live in the `sceneN` functions. SFX cue times are in `audio.py`.
