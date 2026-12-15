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


## Rules for every new Short (from channel results)
1. **Hook in the first 1–2 seconds.** Open on the funniest or most dramatic action, never a slow intro, title card or loading screen.
2. **Keep it 25–30 seconds.** Cut anything that doesn't add a laugh or an emotion.
3. **Post at 7–8 PM IST** (weekends: around noon or 7–10 PM). Never near midnight.
4. **Space uploads at least 3–4 hours apart.**
5. **Pin a short comment** and reply to comments in the first 30 minutes.
6. **Ride the news:** post the same day as big cricket moments when possible.

7. **Emotion + aggression beats jokes** for legend stories: tell them as a memory or flashback (rise → glory → pain → goodbye → "the fire never left").
8. **Open with a question or symbol** ("Remember him?", the #18 jersey), then a loud payoff in the first second.
9. **Premium cinematic score:** one recurring melody that builds chapter by chapter, with braams and taikos on the cuts. Balance it for phone speakers.
10. **End with an easy comment prompt** ("your favourite ___ memory?").

Why: King's City 18 (41s, slow loading-screen opening, posted at 12 AM) got 316 views and 33% stayed to watch.
Best so far: "Whites. A Memory." (28s, emotional memory reel, cinematic score) got 3.1k views and 58 likes.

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

37.4s. It opens cold on the emotional payoff, then rewinds into the backstory so viewers don't swipe.

| Time | Beat |
|---|---|
| 0–2s | **Hook:** Kohli on his knees in fountain tears, fireworks: "18 YEARS FOR THIS...", then a ◀◀ REWIND glitch |
| 2–4.6s | 2008→2024 flies past (0.15s/year): NOT THIS YEAR / LOST FINAL stamps |
| 4.6–6.4s | Rain cloud: "3 FINALS. 0 TROPHIES." |
| 6.4–9s | 2025: "SEASON 18. JERSEY 18." "Coincidence...?" |
| 9–14.4s | IPL 2025 final: RCB 190/9, target 191, last over, "RCB WIN BY 6 RUNS!" |
| 14.4–16.6s | Tears: "18 YEARS. FINALLY." |
| 16.6–19.6s | Trophy lift: "EE SALA CUP NAMDU!" |
| 19.6–25.6s | 2026 final vs Gujarat: Kohli 75*, won by 5 wickets, two trophies |
| 25.6–34s | Dhoni: "3 more to catch me." Rohit: "Same, bro. Mumbai has 5 too... wait, what was I saying?" Kohli: "MINE!!!" |
| 34–37.4s | Subscribe with all three |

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

---

# Episode 5: "IPL Auction: Anime Battle Arc" (v2 visual style)

36s. The first episode with the v2 look: shading, rim light, depth of field, light beams, auras and impact frames.

| Time | Beat |
|---|---|
| 0–1.3s | **Hook:** extreme close-up of Kohli's eyes, lightning glint: "THE AUCTION..." |
| 1.3–3s | Gavel slam, impact frame, shockwave, screen crack: "...HAS BEGUN." |
| 3–5s | Lot 1: uncapped youngster, base ₹30 lakh |
| 5–10s | Kohli powers up (aura, floating debris): "50 CRORE!!!", power scanner: "OVER 9000 CRORE!" |
| 10–14.5s | Rohit bids "51 crore!" with Kohli's paddle. "Sir, that's BENGALURU's paddle!" "...whose paddle is this?" |
| 14.5–19.5s | Dhoni's slow-mo entrance (letterbox, petals), scanner: "POWER LEVEL: CALM", "Only players above 38." |
| 19.5–21.5s | Everyone else falls over: legs up behind the tables, *THUD* |
| 21.5–24s | Final lot: MS DHONI (UNCAPPED). "HE'S MINE!!!" / "NO, MINE!!!" |
| 24–28.5s | Paddle beam clash, ₹9999 CRORE, white-out explosion |
| 28.5–32s | Smoke clears, Kohli and Rohit sooty: "Retained. Definitely." SOLD... TO HIMSELF? |
| 32–36s | Sepia freeze, TO BE CONTINUED: "Comment your team to unlock Episode 2" |

```bash
./build_auction.sh   # -> out/auction_battle_arc_short.mp4 (~5 min render: the v2 filters are heavier)
```

---

# Episode 6: "Travis Headache" (v2 visual style)

34.5s. Rohit visits a doctor about his recurring Travis Head nightmare. Every score shown is a real innings.

| Time | Beat |
|---|---|
| 0–3.2s | **Hook:** Rohit bolts up in bed screaming, Head grinning in the dream bubble, thunder: "ROHIT, EVERY NIGHT SINCE 2023..." |
| 3.2–6.4s | Clinic: "Doctor... I keep seeing a MOUSTACHE." "Let's do an X-ray." |
| 6.4–9.8s | X-ray shows Head's face in the skull: DIAGNOSIS: TRAVIS HEADACHE |
| 9.8–14.6s | Sepia flashbacks: Symptom #1 WTC final 2023, HEAD 163; Symptom #2 WC final 2023, HEAD 137: "1 lakh fans. Total silence." |
| 14.6–19s | Prescription: REVENGE. Hitman mode, T20 WC 2024: ROHIT 92 (41), India win by 24 runs |
| 19–22s | Relapse: Dec 2024, HEAD 140 / 152: "Chronic, I'm afraid." |
| 22–26.2s | Champions Trophy 2025 semi: HEAD OUT FOR 39, India win the trophy: "CURED!" |
| 26.2–31.2s | Head walks in: "Doc... I've got a terrible ROHIT-ACHE." Rohit: "...sorry, who are you?" Head falls over |
| 31.2–34.5s | "Like if Head gave you a headache too", "No hard feelings, mate!" |

```bash
./build_headache.sh   # -> out/travis_headache_short.mp4
```

---

# Episode 7: "The Last Walk" (imagined-future fan tribute, v2 style)

42s, emotional. An imagined day when Kohli plays his last match for RCB, labelled on screen as **IMAGINED FUTURE · FAN TRIBUTE**, then a Dhoni twist.

| Time | Beat |
|---|---|
| 0–3.2s | **Hook:** empty dark stadium, spotlight on the hanging KOHLI 18 shirt, a tear lands: "ONE DAY... THIS DAY WILL COME." |
| 3.2–9.4s | Slow-mo last walk-out of an older Kohli (grey beard) through a guard of honour; phone torches and "18" placards: "HIS LAST MATCH FOR RCB." |
| 9.4–19.4s | Polaroid memories: 2008 young Kohli, 2016: 973 runs, 2025: 18 years finally, 2026: again |
| 19.4–24.4s | The last cover drive: FOUR!, bat raised |
| 24.4–31.6s | Kneels with hand on heart, touches the pitch, tears: "ONE TEAM. EVERY SEASON." "THE KING TAKES A BOW." |
| 31.6–38.6s | Tape stop. "MEANWHILE..." white-haired Dhoni with a walking stick and chai: "One more season." "MAHI BHAI?!" "Definitely not retiring." "LEGENDS RETIRE. THALA IS ETERNAL." |
| 38.6–42s | "Comment 'KING' for Virat Kohli" |

Soundtrack: synthesized piano (Am–F–C–G) with string swells and a stadium chant rhythm, then a tape stop into Dhoni's flute theme.

```bash
./build_lastwalk.sh   # -> out/the_last_walk_short.mp4
```

---

# Episode 9: "Bowler's Nightmare" (video-game boss rush, v2 style)

38s. Jasprit Bumrah (#93) must bowl to the RCB-era trio, in an ironic parody of the world's best bowler. A confidence bar drains to GAME OVER.
Bumrah's action (`pose: 'bumrah'`, back view): short shuffling run-up that slows almost to a walk, the hop,
left arm thrust up at the target, a stiff straight bowling arm, then a late hyper-extended whip and a follow-through across the body.
Every ball is shot like TV coverage: behind the bowler for the run-up, then a camera push down the pitch
tracking the ball to a batter in a real side-on stance (guard, backlift, shot), then a cut that follows the ball.

| Time | Beat |
|---|---|
| 0–3.2s | **Hook:** CHOOSE YOUR NIGHTMARE select screen: "ALL THREE?!" |
| 3.2–4.6s | LEVEL 1: UNIVERSE BOSS card (175* off 66 · 30-ball 100) |
| 4.6–11.2s | Gayle (long locks) yawns in his stance, then the slog: camera tilts up past the floodlights, SIX!!, it hits the moon ("NOT AGAIN!!"). "Universe Boss doesn't run." "Fetch it, man." |
| 11.2–12.6s | LEVEL 2: MR. 360 card |
| 12.6–19.6s | ABD drops to one knee and scoops; reverse angle as it sails over the keeper. "THAT'S NOT A REAL SHOT!" "It is now." |
| 19.6–21.2s | FINAL BOSS: THE CHASE MASTER card (973 runs, 2016) |
| 21.2–29s | Kohli's eyes, dolly zoom on Bumrah, slow-mo full toss, then the **anime cover drive** (square-on camera, stumps behind, bowler to the right, right-handed): a front-foot stride with the back leg stretched, a straight bat down past the pad, bat smear, impact frame + shockwave, a held follow-through freeze on gold rays ("COVER DRIVE · THE KING'S SIGNATURE"). Then a low tracking shot to the rope, the fielder dives and misses, FOUR!, aura roar, GAME OVER |
| 29–34.6s | CONTINUE? YES. BONUS LEVEL: ALL THREE AT ONCE. All three at the crease, Bumrah drops the ball and sprints off: "BUMRAH HAS LEFT THE GAME." |
| 34.6–38s | "Who would you hate bowling to? Comment 1, 2 or 3" |

Rig additions in `lib.js`: batting handedness (right-handed by default, `lefty: true` for Gayle; mirrors stance, bat path and top-hand arm), `stance` (knees bent, low; `step` = front-foot stride), `drive` (cover-drive bat path, `drivePath()`), `pose: 'bat'` (lift / swing / scoop + `scoopKneel`),
`back: true` (rear view with name on the shirt), `pose: 'bowl'`, Gayle `locs`.
Score: menu chiptune, reggae (Gayle), jazz-funk (ABD), epic taiko/brass/choir (Kohli), plus run-up footsteps,
pitch bounce, bat/scoop contact, rolling ball and bonus-level chip stings.

```bash
./build_nightmare.sh   # -> out/bowlers_nightmare_short.mp4
```

## Batting rig (`batrig.js`): accuracy notes

**Why Kohli looked left-handed and upright (root cause):** the old 2D `player()` rig always faces the camera with a
rigid upright torso and arms hanging from fixed shoulder points. The `'swing'` arc was authored with the bat on the
*left* of the body (a left-hander's swing), and the batting legs only bent at the knee without moving the hips,
shoulders or head with them. Mirroring the bat alone couldn't fix that.

**Fix:** a 3D joint skeleton (ankles, knees, pelvis, spine, shoulder axis, elbows, top/bottom hands, bat) with
fixed limb lengths and 2-bone IK for knees and elbows. Shots are keyframed in a right-handed world frame
(x towards the bowler, z the off side) and mirrored for left-handers. They are projected into the camera
(`view: 'point'` square-on, `view: 'bowler'` TV angle) and drawn with the existing cartoon heads and kits.

| Player | Hand | Keyframes |
|---|---|---|
| Kohli | right | `KF.kohliDrive`: slight crouch, still head; late backlift with an open face; front (left) foot to the pitch of the ball, front knee bent, head over the front knee, weight forward and back heel lifting; straight bat down beside the pad (contact at 0.70); compact, balanced high finish over the left shoulder |
| Gayle | **left** | `KF.gayleSlog`: very wide, still base; minimal foot movement that opens to the leg side; big, timed swing; full finish |
| ABD | right | `KF.abdScoop`: low hands; front foot forward and across, drops onto the back knee, bat face up in front of the body, paddles the ball over the keeper |
| Bumrah | right-arm | `pose: 'bumrah'` (back view): shuffling run-up, hop, front arm up, stiff arm, late hyper-extended whip |

---

# Episode 10: "18 & 17" (Kohli and ABD, v2 style)

48s. Mostly visual storytelling with cinematic subtitles at key beats (real Kohli quotes in serif italics). Every gag doubles as an emotional beat.

| Time | Beat |
|---|---|
| 0–3s | Hook: 2025, tearful Kohli runs to ABD, freeze, rewind: "THIS HUG TOOK 14 YEARS…" |
| 3–6.2s | 2011, AB joins RCB: young Kohli offers a handshake, AB offers a fist; "?", shrug, the first glove bump |
| 6.2–8.4s | 14·05·2016, walk out, giant glove bump |
| 8.4–10s | Gag: helmets CLONK (stars); Kohli's quiff is squashed flat, then BOING |
| 10–15.3s | Split-screen partnership, counter to 229, "HIGHEST PARTNERSHIP IN IPL HISTORY" |
| 15.3–16.6s | Gag: the shot hits the scoreboard, the 9 falls, Kohli catches it |
| 16.6–18.3s | #18 109 / #17 129*: "TWO HUNDREDS. ONE INNINGS." |
| 18.3–22.3s | Running three at illegal speed; the umpire spins, his hat flies off |
| 22.3–31.3s | 2021: "AB SAYS GOODBYE." Kohli calls "YES!" out of habit, sprints, dives, and the other end is empty ("OLD HABITS…"); ghost AB; the empty glove bump ("This hurts my heart."); walks off ("…I love you.") |
| 31.3–41.7s | 2025: AB trips over the boundary rope and rolls into the hug; a tear puddle; the umpire slips and flips over them (WHOOPS!); "Equally yours."; the trophy lifted together; the chant (AB a beat late); facepalm; laughter |
| 41.7–48s | Sunset: their shadows replay the 2011 bump; fists to camera, "Be the third glove 🤜🤛", SUBSCRIBED + bell |

Score (`audio_1817.py`): one melody played three ways: rock guitar (2016), solo piano in rain (2021), brass, strings and choir (2025). The 2016 riff returns for the end card and the bell ding.

```bash
./build_bromance.sh   # -> out/kohli_abd_18_17_short.mp4
```

---

# Episode 11: "KING'S CITY 18" (open-world game parody)

41s. Kohli as the hero of an original open-world crime-game parody. The title, HUD, city and score are all our own, with no game or league assets. The score is an original West Coast hip-hop theme: swung beat, sliding 808s, Rhodes chords and a whistle-synth lead.

| Time | Beat |
|---|---|
| 0–3s | Painted loading screen: Kohli in shades, loading bar stuck at 18% |
| 3–11s | Mission 1, gully cricket: cover drive smashes a window, AUNTY ALERT, chase |
| 11–19s | Mission 2: traffic jam, auto ride, running between wickets, hop over a cow, stadium gate |
| 19–26s | Mission 3: "Easy wicket…" sledge, IGNORE / ROAR prompt, aggression stars overflow |
| 26–31s | Cheat code ABD17: "PLAYER 2 HAS JOINED" |
| 31–37s | 6 off 1, slow-mo cover drive, SIX!, MISSION COMPLETE, + AURA 1,000,000 |
| 37–41s | Pause menu: SUBSCRIBE ✓, DIFFICULTY: UNIVERSE BOSS, Gayle in a street fit gets the THUG LIFE shades drop |

```bash
./build_kingscity.sh   # -> out/kings_city_18_short.mp4
```
This episode also upgrades Kohli's head in `lib.js`: almond eyes with iris gradients and a clean lid line (no lash flick), tapered brows,
a strand-textured beard and hair, nose and lip shading. Every episode that uses `KOHLI` gets the new look.

---

# Episode 12: "BOOED → BELOVED" (Hardik's comeback arc)

28s, made under the new rules: the hook lands in the first second.

| Time | Beat |
|---|---|
| 0–1.8s | Hook: "BOOOO!!!" at the new captain (C badge); "wait for the hair check..." teaser; BOO METER (flips to LOVE METER at the win) |
| 1.8–4s | Phone full of hate notifications, "Trolled. Everywhere."; then shades on, "His reply? Silence." |
| 4–7s | TRAINING ARC in 1s cuts: gym, one-stump bowling, slow-mo hair flip |
| 7–10s | World Cup final, 30 off 30, their best batter on fire → Hardik bowls the 17th over → edge, CAUGHT BEHIND |
| 10–11.2s | LAST OVER, 16 off 6: eye close-up, heartbeat |
| 11.2–13s | Right-arm delivery from behind, batter lofts it |
| 13–16.4s | Surya leaps at the rope: catch, toss, out, back in, catch. CAUGHT!!! |
| 16.4–17.8s | INDIA WIN BY 7 RUNS, Hardik on his knees in tears |
| 17.8–20s | "Then... THE HUG." from his captain |
| 20–22.2s | "Same crowd. 3 months later." BOOs flip to hearts, trophy, "HARDIK! HARDIK!" |
| 22.2–25.5s | Selfie hair check: "Hair status: PERFECT ✓" |
| 25.5–28s | BOOED (crossed out) → BELOVED, comment prompt, subscribe |

```bash
./build_hardik.sh   # -> out/booed_to_beloved_short.mp4
```
`HARDIK` in `lib.js`: bleached textured crop with a dark skin fade, a trimmed beard on the jaw, an ear stud,
sleeve tattoos on both forearms, a paw-print neck tattoo and a chunky watch. Generic India-style kit, #33.

## Episode 13: "WHITES. A MEMORY." (Kohli's Test era, 28s)

Build: `./build_whites.sh` → `out/whites_a_memory_short.mp4`. No jokes: an emotional, aggressive memory reel. The past is shown as faded film with grain, gate flicker and a "MEMORY n" tag; the present day is in full colour.

| Time | Beat |
|---|---|
| 0–2s | Hook: a white #18 jersey falls in a spotlight with a heartbeat, then a BRAAM and Kohli roaring as the stumps shatter. "Remember him?" |
| 2–5s | Memory 1, Adelaide 2014: first Test as captain, 115 and 141 slammed on screen |
| 5–8s | Memory 2, the grind: dawn sprint, then FITNESS. FIRE. NO EXCUSES. |
| 8–11s | Memory 3, the pace army: three quicks in shades, a stump cartwheels, "...that feared NO ONE." |
| 11–14s | Memory 4, Pune 2019: slow-motion cover drive, then 254* career best |
| 14–17s | Memory 5, Australia 2018-19: first Test series win there. EVER. |
| 17–20s | Memory 6, the era: 3 aggressive cuts, a win counter to 40, WORLD No.1 · 5 YEARS |
| 20–23s | Memories 7–8: WTC final 2021 lost in the rain, captaincy given up in 2022 (the C badge falls) |
| 23–26s | Present: May 2025, he touches the #18 jersey on the hook, tears |
| 26–28s | "But the fire... NEVER LEFT.", comment prompt, subscribe |

Score (`audio_whites.py`): an original cinematic score in D minor at 120 bpm.
- One piano motif runs through every chapter:
  - soft piano in the memories
  - strings and brass in the pace-army section
  - a broken solo in the rain
  - sung by a cello at the goodbye
  - the full orchestra at the end
- Spiccato string ostinato, taiko ensemble, trailer braams on the cuts, choir, harp and celesta.
- Projector clicks under the memories; rain and thunder in the pain section.
- Mixed with a low-shelf and presence EQ so it holds up on phone speakers.

## Episode 14: "THE HELICOPTER EXPRESS" (MS Dhoni's journey, 28s)

Build: `./build_heli.sh` → `out/helicopter_express_short.mp4`. The story is told as a train ride rather than as "memories": Dhoni started as a railway ticket collector, so every chapter arrives as a yellow platform signboard, with a train streaking across the frame.

| Time | Beat |
|---|---|
| 0–1.4s | Hook: cold open on the 2011 six. "ONE SHOT. A WHOLE NATION SCREAMED." |
| 1.4–2.2s | Tape rewind to a platform ticket: M.S. DHONI, from RANCHI, to ??? → punched: HISTORY |
| 2.2–4.6s | KHARAGPUR: a ticket collector on the platform as a train thunders past. "...with a dream." |
| 4.6–7.6s | CHITTAGONG 2004: debut, run out for 0 → JAIPUR 2005: 183* |
| 7.6–10.4s | RANCHI: practising the helicopter. "A shot no coach taught him." |
| 10.4–13.2s | JOHANNESBURG 2007: new captain, first World Cup. WON. |
| 13.2–17.2s | WANKHEDE 2011: 4 needed off 11 → the helicopter six, fireworks, "Finished it. HIS WAY." |
| 17.2–19.8s | Three trophies: the only captain with all 3 ICC trophies |
| 19.8–22.6s | MANCHESTER 2019: direct hit, bat inches short of the crease. "Inches short." |
| 22.6–25.6s | 15 AUG 2020: phone at 19:29, "from 1929 hrs consider me as retired", #7 jersey on the hook |
| 25.6–28s | "But the helicopter... NEVER LANDED.", comment prompt, subscribe |

Helicopter shot (matched to reference footage):
- high backlift
- a fast downswing to a yorker-length ball, with contact at the toes
- a bottom-hand wrist whip
- one loop over the head that eases into the finish

Looks (`lib.js`, `DHONI.look`):
- `'long'`: 2004–07, dark straight shoulder-length hair
- `'short'`: 2011, spiky crop
- default: today

Score (`audio_heli.py`): an original calm-heroic cinematic score in D major at 120 bpm.
- A flute and piano theme.
- Train-wheel clacks and a helicopter-rotor chop as the pulse.
- A three-note station chime at every stop.
- A full orchestral climax on the 2011 six.
- Piano and cello for the run-out and 19:29.

### Episode 15: "43 Wickets. Still Dropped?" (Mohammed Siraj)
`./build_siraj.sh` → `out/siraj_still_dropped_short.mp4` (28s). Rides the Dec 2026 news: Siraj (43 wickets in 11 Tests, India's top wicket-taker this WTC cycle) left out of the NZ Test squads.
Hook: the roar freezes and cracks, stamped DROPPED? → Hyderabad (son of an auto driver) → Australia 2020 (father passed away, he stayed) → Gabba 2021 five-for → counter 1→43 → squad sheet, name struck through, rain → Legends vs Coach split screen (no faces, no invented quotes) → night nets, "He's not done." → "Coach or Legends?" comment prompt.
Score (`audio_siraj.py`): one continuous piece in D minor, the theme passed from piano to cello to strings to brass. Siraj's rig: `SIRAJ` in lib.js (kohliHead with `siraj: true`: trimmed full beard, wavy top, #73); look sheet `siraj_look.html`.

### Episode 16: "Dear Diary — by Virat Kohli's Bat" (33s)
`./build_diary.sh` → `out/dear_diary_kohli_bat_short.mp4`. Kohli's career told by his bat, a talking character (`batchar.js`), in handwritten diary strips (Caveat font, OFL, in `fonts/`).
Hook: eyes in a kit-bag zip → the bat pops out: "I'm Virat Kohli's bat. AND I HAVE COMPLAINTS." → Delhi, chole bhature → Dec 2006, his father passes, he bats next morning (the shaking hands stop) → "90. For Papa." → he gets LOUD → every hundred he kisses the ring, not the bat (it falls over) → 2019–22 drought, 1020+ days, bandaged in the bag → Sept 2022, the 71st hundred, "...Fine. I missed this." → today: 60–60 with Sachin in List A, headband on, fire → "Will he do it on 13 Dec? Comment YES".
Score (`audio_diary.py`): one continuous piece in D. Pizzicato and bassoon for the comedy, solo piano for 2006, a lone cello in the rain, brass and taikos for the 71st, ticking hype drums for 60–60. Look sheet: `diary_look.html`.

### Episode 17: "Rohit Forgets Everything... Except This" (33s)
`./build_rohit.sh` → `out/rohit_forgets_everything_short.mp4`. Rides the Dec 2026 news (Rohit in the ODI squad v Sri Lanka, first ODI 13 Dec; his stated goal is the 2027 World Cup). Device: sticky notes.
Hook: notes slap onto his head, "ROHIT SHARMA FORGETS EVERYTHING." → three one-second gags (passport left as the bus leaves, phone ringing in his own hand, the toss "..." bubble) → silence, one note on the mirror: 19 NOV 2023 → Ahmedabad, cap low, tears → Barbados 2024, he eats the grass, T20 World Cup → Champions Trophy 2025, "TWICE." → the CAPTAIN note peeled off his chair, he nods → LIGHTER / HUNGRIER, the pull for six, "JUST A BATTER." → old notes crossed out, new note "WC 2027", "13 DEC vs SRI LANKA" → "Will HITMAN win 2027? Comment 🔥".
Score (`audio_rohit.py`): one continuous piece. Pizzicato + bassoon for the gags (wah-wah stings, crickets at the toss), a drone and one piano note at the turn, piano + cello for 2023, brass and taikos for both trophies, a lone cello for the captaincy, hype drums for the comeback. `lib.js`: kiss pose `grass: true`.

## Episode 18: "The One-Rupee Coin" (Sachin Tendulkar, 51 s + 0.4 s cover)

- `sachin.html` scenes, `audio_sachin.py` score, `build_sachin.sh` build → `out/sachin_one_rupee_coin_short.mp4`
- Device: the ₹1 coin his coach put on the stumps. Spinning-coin wipes between chapters.
- Anime cut (matches the channel: funny, emotional, epic): money eyes, sweat drops, waterfall tears, glowing eyes + aura,
  comet balls, tornado, cracked-screen impact, comic SFX words (`sfx`), short manga narration panels (`mangaBox`); hype bass + brass stings.
- Beats: hook (coin on stumps) → Shivaji Park nets (×13 coins) → Karachi 1989 ("Main khelega", next ball four)
  → Sharjah 1998 Desert Storm → 1999 (father, flew home, came back, 100, looked up) → 2011 carried on shoulders
  → 2013 farewell touching the pitch, 100 hundreds → today: Kohli level on 60 List A hundreds, the coin passes on → end card (13 Dec).
- Character: `sachinHead()` / `SACHIN` in `lib.js` (curls when `kid`/`young`, short crop, `grey` for today). Look sheet: `sachin_look.html` → `out/sachin_look.png`.
- Thumbnail: `renderThumb()` → `out/sachin_thumbnail.png`, prepended as the first 0.4 s.
- Pacing: the scenes are written in 33 s of "story time"; `WARP` (sachin.html) / `_WR,_WS` (audio_sachin.py) stretch them to 51 s,
  giving caption-heavy beats the most extra time. Score at 100 bpm in real time, theme lines 1.3× longer.
- Shorts safe zone: captions sit below the top 200px (`SAFE_TOP`), big text stays above y≈1480 (title/subscribe area)
  and away from the right-hand button column; the "fan animation" label is at bottom-left of the safe area.

## "The Chase" (Kohli anime edit, 15 s + 0.4 s cover)

- `kohli_chase.html` scenes, `audio_kohli_chase.py` score, `build_kohli_chase.sh` build → `out/kohli_chase_master_short.mp4`
- Beats: glowing-eyes close-up ("TARGET: 300") → walk-out with aura, fielders gulp → side-on cover drive in slow motion,
  comet along the grass, diving fielder, bowler's waterfall tears → montage (RUN!, NEED 30→0, winning hit) → roar → ring kiss + look up → "THE CHASE MASTER."
- Reuses the anime FX from episode 18 (`glowEyes`, `aura`, `sfx`, `mangaBox`, `comet`, `waterfall`, `sweat`). Shorts safe zone.

## "POV: You're the Ball" (Kohli, 19 s + 0.4 s cover)

- `pov_ball.html` scenes, `audio_pov_ball.py` score, `build_pov_ball.sh` build → `out/pov_ball_kohli_short.mp4`
- 11 scenes (`T` table): hook (scared ball close-up, Kohli silhouette) → run-up in the grip → recognition zoom ("NUMBER 18?!",
  record scratch) → fear (aura, power-up) → side-on slow-mo cover drive, full stroke from the stance → impact (0.1 s hit-stop,
  flash, shockwave, KRAK!) → spinning flight → descent into raised hands → TV-style catch by a kid in a plain yellow tee (SIX! banner)
  → twist (kid celebrates, pull back to Kohli pointing, soft piano) → purple/gold end card with a comment question.
- Red stitched eyelids (`lids`) only on the ball's POV shots (`POV()`); external shots have none. The ball's thoughts are the subtitles.
- Whip-pan cuts (`WHIPS`, horizontal blur filter `#whip`) at drive, flight, catch and end card.
- No "CAUGHT!" text anywhere, so the catch can't read as a dismissal. A small "Fan Animation" label sits on every frame.

## "HARDIK × PUNJAB" (IPL 2027 trade, 30 s)

- `hardik_pbks.html` scenes, `audio_hardik_pbks.py` score, `build_hardik_pbks.sh` build → `out/hardik_punjab_short.mp4`
- Kit design sheet: `hardik_pbks_look.html` (2022 navy, 2024 blue & gold, India blue, 2027 red). `HARDIK` in lib.js now supports `glow`.
- Story: cold open in red smoke (flash-forward) → tape rewind → 2022 title as captain → 2024 boos in the rain → June 2024
  World Cup tears → Nov 2026 phone call ("TRADE") → jersey swap #33 ⇄ #2 over a Mumbai → Punjab map → empty red stadium
  → handshake with captain Shreyas Iyer under one spotlight (15.2–17.2 s) → build-up (back view "PANDYA 33", gloves, eyes snap open, floodlights clank on) → walk-out + side-on six → title → end card.
- Retention fix after the POV Short's 20% stayed-to-watch: no static cover frame; frame 1 is moving and bright, with a hit on the soundtrack at 0.0 s.
- `SHREYAS` in lib.js (Kohli-rig head with a dark swept-back pompadour, faded sides, light stubble, gold "C" badge in-scene); design sheet `shreyas_look.html`.
- Hardik never speaks (captions are narration). Teams are plain jersey colours, no logos; Arshdeep appears only as a #2 jersey.

## PLAN A TO PLAN Z — ABD (30 s)
`./build_abd_plans.sh` → `out/abd_plan_a_to_z_short.mp4` (scene `abd_plan.html`, score `audio_abd_plans.py`).
- **Hook (0–2s):** "HOW DO YOU STOP AN ALIEN? 👽". On frame 1 an alien craft is already swooping in. Its landing beam brings down ABD's #17 jersey, then ABD materialises in it with a flash.
- **Story:** the bowling coach (a generic character) writes Plan A (wide), B (bounce) and C (yorker). Each one is answered with a six and crossed out. Then a panic flip through Plans D–Y, a fan catching sixes in a bucket, "PLAN Z…", ball 31 in slow motion, 💯, and Plan Z: "Enjoy the show 👏". The scorecard is written in marker, followed by the end card: the UFO beams him back up ("Mission complete. Returning to Planet 360… 🛸").
- **Facts:** 18 Jan 2015, Johannesburg, vs West Indies; 50 off 16 balls and 100 off 31 (both ODI records); 149 off 44 with 16 sixes. Shot directions are representative.
- A continuous whiteboard state (`boardSvg`) keeps every cut consistent, and the HUD shows a 360° compass and a ball counter.
- **Narration:** off in the final cut (music and SFX only). `NARRATION=1` adds a Gen-Z deadpan voice (12 lines with subtitles) using an original voice from the open Kokoro TTS model, so no real person is imitated. The script is `vo_abd_plans.py`. The build adds a light EQ and a small room and ducks the music under it. Set `KOKORO_DIR` to the folder with `kokoro-v1.0.onnx` and `voices-v1.0.bin` (from the kokoro-onnx GitHub release); `pip install kokoro-onnx soundfile`. Use `SKIP_RENDER=1` to re-mix audio only.

## 17 — ABD × Bengaluru (33 s, music only)
`./build_abd17.sh` (scene `abd17.html`, score `audio_abd17.py`) makes two files:
- `out/abd17_short.mp4`: the full emotional score, plus crowd and sound effects.
- `out/abd17_short_nomusic.mp4`: only crowd, rain and impacts, kept quieter, for adding a song in the Shorts editor. `NOMUSIC=1` makes the score script write this bed.

The story is told through the #17 shirt:
- the trophy-night hook
- 2011, a new home
- the 360° montage
- 2016, the 229 stand with Kohli
- the 2016 final, lost by 8 runs
- the grey years, 2017–2021
- Nov 2021, the goodbye
- 26 Mar 2023, the Hall of Fame and #17 retired
- 3 Jun 2025, the hug and the trophy
- "Once RCB. Always RCB."

Kits are generic with no logos, and real players never speak.

## INSIDE THALA'S BRAIN — Dhoni's last ball (30 s, SFX only)

`./build_dhoni_brain.sh` → `out/dhoni_brain_short.mp4`. India v Bangladesh, World T20, Bengaluru, 23 Mar 2016:
11 needed off Pandya's last over, 2 off 3 after two fours, two catches in the deep, Dhoni takes his glove off and
runs out the last-ball runner, India win by 1 run. Heart-monitor hook (crowd 180, Pandya 200, Dhoni 60), a chibi
brain-cell control room that pushes the best fielders to the fence (then the two deep catches), the glove-off plan,
a high-angle last ball, and a slow-mo side replay of the runner diving inches short. No music: add a song in the
Shorts editor. Bangladesh players are generic green-kit figures; real players never speak.

## ONE JERSEY. 19 SEASONS. — Kohli × Bengaluru (38 s v2, SFX only)

Loyalty story told through a slot machine of team shirts: everyone's jersey spins through team colours, only his
stays red. SFX only; an emotional song is added in the YouTube Shorts editor. v2: every cut flies *through*
something (`TRANS` in `kohli_loyal.html`), and the end dives back into the reels so it loops.

| Time | Beat | Transition out |
|---|---|---|
| 0–2.5 | **Hook:** reels stop one by one; his is padlocked on red #18 · "Everyone switched teams… / He never did." | dive into the "8", iris open |
| 2.5–5 | 2008: the red #18 shirt lands on the 19-year-old | giant bat sweep |
| 5–8.5 | 2009→2016: shirts flip each year, the heart cracks at the 3 lost finals · "He stayed." | the frame shatters |
| 8.5–10.5 | 2016 with AB: fist bump, 109 + 129*, the partnership locks on **229** | card flip |
| 10.5–12.5 | 2016: cover drive, four 💯, **973** (still the record) | a six into the lens |
| 12.5–15 | **8,000 IPL runs, first ever, all for RCB** · Orange Cap 2024 (741) | card flip |
| 15–20 | 3 June 2025: knees and tears → runs to hug AB → Kohli, AB & Gayle chant "Ee Sala Cup Namdu" | into a fan's phone |
| 20–24 | The fans: out of the phone into a sea of red · "I've never seen loyalty like that." (Kohli, 2025) | polaroid flip |
| 24–28 | "I've given this team my youth, my prime, my experience." (ESPNcricinfo) over era cards | light-speed |
| 28–32 | 2026: back-to-back, 75* (42), the winning six | giant jersey wipe |
| 32–37.3 | One jersey rises into phone lights · "19 seasons. One jersey." | dive into the "8" → reels (loop) |

Build: `./build_kohli_loyal.sh` → `out/kohli_loyal_short.mp4`.

## 61. ONE MORE THAN SACHIN. — Kohli, 1st ODI v Sri Lanka, 13 Dec 2026 (30 s, SFX only)

| Time | Beat |
|---|---|
| 0–2.5 | **Hook:** "SACHIN 60 = KOHLI 60"; a ball already flying on frame 1 smashes Kohli's card to **61** · "Sachin's record… BROKEN. 👑" |
| 2.5–4.7 | 2 days earlier in the nets: a six, then bhangra 😂 |
| 4.7–7 | Fielding drills: two dives · "38 years old. Still diving. 😤" |
| 7–9.4 | 13 Dec · Vizag: the cover drive for four |
| 9.4–11.4 | Fist bump with Rohit (116), partnership locks on **230** |
| 11.4–14.7 | Counter locks on **136** (96 balls), "ODI 💯 No. 56" stamp · 14 fours, 6 sixes |
| 14.7–17.5 | **The remark:** quote card, attributed: "So-called great captains have come here and lost series." — Gautam Gambhir, press conference (after the 2nd Test v NZ, Christchurch; no name given) · "Fans heard: Kohli. 👀" → split panel: Kohli's bat up, "KOHLI'S REPLY: 136 🏏" / cartoon Gambhir double-take (wide eyes, gasp, sweat drops). Parody reaction; he never speaks. |
| 17.5–21.1 | Bars: Sachin 60, Kohli 61 · "MOST EVER. 🐐" |
| 21.1–25.5 | Twist: SL 345/4, won by 6 wickets; alone on the boundary · "His 136… wasn't enough. 💔" |
| 25.5–29.4 | He rises, eyes glow · "NEXT: BENGALURU 🔥 His home. 16 Dec. The King replies. 👑" → loops |

Transitions (shared with `kohli_loyal.html`): ball into lens, bat sweep, warp, flip, jersey wipe, dive into the
counter, shatter, polaroid, warp back to the hook. Build: `./build_kohli61.sh` → `out/kohli61_short.mp4`.

