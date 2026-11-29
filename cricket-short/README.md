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

---

# Episode 2: "Virat Kohli: Calm. Peaceful. Totally Zen." (parody)

34.5s, sarcastic take on Kohli's on-field aggression, with Dhoni as Captain Cool.

| Time | Beat |
|---|---|
| 0–5s | Zen Kohli: halo, praying hands, bird on his head, rainbow |
| 5–6.4s | "When a wicket falls..." stumps explode |
| 6.4–9.4s | ROAR #1: bird flees, halo drops |
| 9.4–10.9s | "When it's just a dot ball..." |
| 10.9–13.4s | ROAR #2 (closer) |
| 13.4–14.9s | "When the batsman... breathes" |
| 14.9–17.6s | ROAR #3: extreme close-up, the screen cracks |
| 17.6–22.6s | Dhoni walks in sipping chai: "Chill, Cheeku." Kohli calms down, halo returns |
| 22.6–25.4s | A fly buzzes past, eye twitch, ROAR. "Peace lasted 2 seconds" |
| 25.4–31.4s | "When he scores a century..." 99* → FOUR! → 100. Bat raised, helmet off, roaring: "Even his happy face looks angry" |
| 31.4–34.5s | Kohli yells SUBSCRIBE!!!, Dhoni: "Or don't. Relax." |

```bash
./build_kohli.sh   # -> out/calm_kohli_short.mp4
SCENE=kohli.html node preview.js sheet.png 3 7 16 19   # preview frames
```
Characters are original caricatures in generic India-style kits (no BCCI/IPL logos), and a small
"parody / fan animation" label is shown on screen. Timings are in the `T` object in `kohli.html`, SFX in `audio_kohli.py`.
