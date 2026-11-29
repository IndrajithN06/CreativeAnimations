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

---

# Episode 3: "The Dhoni Review System" (parody)

34.5s. Built on real cricket lore fans know: Dhoni's uncanny DRS calls, Kohli appealing for everything,
the ~0.08s lightning stumping, the helicopter shot, and a 2011-final-style "4 to win, he hits a six" finish.

| Time | Beat |
|---|---|
| 0–3.6s | "Why fans call it D.R.S": DECISION is crossed out, DHONI written in |
| 3.6–8.8s | Ball thuds into the pad, Kohli: "HOWZAAAT!!!", umpire: "Not out." Kohli: "REVIEW IT!!!", Dhoni thinks... T-sign |
| 8.8–12.8s | Ball tracking: pitching in line, impact in line, wickets hitting. OUT! "DHONI 1 – UMPIRE 0" |
| 12.8–17s | Ball clearly hits the bat, Kohli: "REVIEW!!!!", Dhoni sips chai, shakes his head: "Bat first, Cheeku." |
| 17–22.4s | "And those gloves..." Lightning stumping, freeze frame, "0.08 SECONDS. FASTER THAN YOUR WIFI" |
| 22.4–31s | World Cup final, 4 to win. HELICOPTER SHOT, SIX! Kohli: "WORLD CHAMPIONS!!!", Dhoni: "Relax. It's just a World Cup." |
| 31–34.5s | Kohli: "SUBSCRIBE!!!", Dhoni: "Definitely... subscribe." |

```bash
./build_dhoni.sh   # -> out/dhoni_review_system_short.mp4
```

## Shared character library
`lib.js` holds the rig, poses and backgrounds shared by episodes 2 and 3:
`KOHLI`, `DHONI` and `ROHIT` have custom caricature heads (`kohliHead`, `dhoniHead`, `rohitHead`), plus `DHONI_KEEPER`, `DHONI_BAT`, `UMPIRE` and `BATTER`.
Poses: rest, pray, flex, chai, swing, celebrate, keeper, tsign, finger, heli, stump, thumb, trophy, trophy2, hug, face, scratch, wave (+ `kneel: true`).

---

# Episode 4: "Ee Sala Cup Namdu" (RCB win IPL 2025 + 2026 fan edit)

43s. The real story: 17 seasons without a title (finals lost in 2009, 2011, 2016), then season 18 in 2025,
with Kohli wearing no. 18. RCB 190/9 beat Punjab by 6 runs in the final, and Kohli broke down in tears.

| Time | Beat |
|---|---|
| 0–6.2s | Calendar flips 2008→2024, "EE SALA CUP NAMDE!", NOT THIS YEAR / LOST FINAL stamps, Kohli gets sadder |
| 6.2–9.2s | Rain cloud over Kohli: "3 FINALS. 0 TROPHIES." |
| 9.2–12.4s | 2025. "SEASON 18. JERSEY 18." "Coincidence...?" |
| 12.4–19s | IPL 2025 final: RCB 190/9, target 191, last over, sweating Kohli... "RCB WIN BY 6 RUNS!" |
| 19–22s | Kohli kneels, cartoon fountain tears: "18 YEARS. FINALLY." |
| 22–25.2s | Trophy lift: "EE SALA CUP NAMDU!" |
| 25.2–31.2s | "And then... 2026": final vs Gujarat, Kohli 75* finishes the chase, "RCB WIN BY 5 WICKETS!", two trophies: "Waited 18 years... then won twice in a row" |
| 31.2–39.6s | Dhoni (yellow) with chai: "Congrats, Cheeku. 3 more to catch me." Rohit (blue #45) walks in: "Same, bro. Mumbai has 5 too." ... "...wait, what was I saying?" Kohli: "MINE!!!" |
| 39.6–43s | Subscribe with all three. Dhoni: "Ee sala... subscribe." Rohit: "Which channel was it?" |

```bash
./build_rcb.sh   # -> out/rcb_ee_sala_cup_namdu_short.mp4
```
Generic red/black and yellow kits and a generic gold cup: no team or league logos.

---

# Channel branding (`branding/`)

| File | Use | Size |
|---|---|---|
| `branding/out/logo.png` | Profile picture with the name ribbon | 800×800 (YouTube crops it to a circle) |
| `branding/out/logo_icon.png` | Icon-only profile picture, more readable when small | 800×800 |
| `branding/out/banner.png` / `banner.jpg` | Channel banner (JPG is smaller, use it if an uploader struggles with the PNG) | 2560×1440 |
| `branding/out/banner_safe_area_preview.png` | What phones show (1546×423 safe area) | preview only |

Regenerate with `node branding/render_brand.js` (design in `branding/brand.html`).
