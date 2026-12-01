# Episode 004 "The World's Most Useless Superpower": production state

Read this first after a context compaction or a restart, then continue from "Next". Do not redo finished steps.

## Stage

- [x] Script word for word (`script.txt`, 43 NARRATOR lines, 345 words), comedy pacing (`voice.json` gap 0.10,
      scene 0.25, pauses only after punchlines)
- [x] Fish narration "roblox rant", speed 0.95: **114.0 s** (331/345 words aligned) -> with a 1.5 s tail ~115.5 s
- [x] CLAUDE.md permanent rules (90-120 s default, genre rotation, PRODUCTION_STATE, verify before delivery,
      signature-track rights note)
- [x] Sounds (`audio_tools/ep004_sounds.py`, 18 new) + original score (`audio_tools/ep004_music.py` -> audio/music.wav,
      115.52 s; regenerate: `python audio_tools/ep004_music.py bounce/clips/ep004_potato 115.52`)
- [x] Characters (`bounce/tools/outfit.py`: max, max_fry, max_hero, titan, nova, blink, bolt, tick, fire1, fire2;
      grandma laser face `assets/generated/faces/laser_eyes`); portraits p_max / p_max_shock / p_titan (thumb.py)
- [x] Props (`bounce/render/proplib_ep004.py`, 25) + pictures (`bounce/tools/make_ep004_papers.py`, 23)
- [x] Sets: `fry_shop`, `arena` (stadium + city skyline), `field`; coloured particles + plan "fx" key; new poses
- [x] Plan (`examples/ep004_potato/make_plan.py` -> plan.json): 43 beats, check **0 problems** (4 picture waivers),
      framing **61 / 31 / 8 %** (+ a Titan close-up the tool counts as an object)
- [x] CPU review stills (3 rounds: faces, framing, meteor size, grandma's scenes restaged)
- [x] GPU preview (8 min) + final (38.8 min) on 2p917p7x4z5bdk, $0.52 in all; pods stopped, temp key rotated (job total <= $0.80, CLAUDE.md auto limit), pods stopped
- [x] QC 15/15 (3466 frames, no flashes), frame review, deliverables in `Episode_004/` (78 MB final + a
      signature-music copy, thumbnail, texts, report), committed

**DONE** (2026-12-01).

## Key decisions

- Genre: bright superhero comedy-action (not horror). Looks: "day" / "room" / bright interiors; no night grades.
- Captions: `"captions": "reference"` (#E2FD07, Montserrat Black, ~75 % height) as the brief asks; full-body
  framing keeps faces above the caption band.
- Music: the signature track's commercial rights are NOT confirmed (no licence record) -> main delivery uses an
  original score generated in code (`"soundtrack": "generated"`, audio/music.wav); a second copy with the signature
  track is made by swapping the sound only (no render).
- GPU: no episode budget in the brief -> CLAUDE.md rule: start automatically only if the whole job is <= $0.80
  (Episode 003: preview $0.13 + final $0.42 at 122 s). Guard at $0.78 total; above it, stop and ask.

## Scene timings (real narration, seconds)

```
 0   0.00-4.19  In this town, everyone receives a random superpower on their eighteenth birthday.
 1   4.30-5.40  Some people can fly.
 2   5.50-6.65  Others can teleport.
 3   6.76-10.74 One guy could even stop time, but he only used it to finish his homework.
 4  11.25-16.12 When a boy named Max finally turned eighteen, his entire family gathered around him.
 5  16.22-18.43 A golden light appeared around his hands.
 6  18.54-21.18 Everyone thought he was getting a legendary superpower.
 7  21.30-24.45 But when Max touched the table, it turned into a giant potato.
 8  24.86-26.14 Everyone started laughing.
 9  26.25-28.97 Max had received the world's most useless superpower.
10  29.08-31.31 He could turn anything he touched into a potato.
11  31.56-33.74 Every superhero academy rejected him.
12  33.84-35.90 Even his grandma had a better superpower.
13  36.01-37.53 She could shoot lasers from her eyes.
14  37.84-40.71 Eventually, Max started working at a french fry restaurant.
15  40.97-44.57 But one morning, the government announced a superhero competition.
16  44.67-47.08 The winner would become the city's official protector.
17  47.19-48.79 Max immediately signed up.
18  48.89-52.68 His biggest rival was Titan, the strongest superhero in the country.
19  52.79-54.99 Titan told Max to go back to making french fries.
20  55.09-56.06 But Max refused.
21  56.32-59.61 In the first challenge, contestants had to destroy a concrete wall.
22  59.72-61.84 Max turned his wall into a potato.
23  62.20-65.88 In the second challenge, contestants had to rescue people from a burning building.
24  65.98-70.63 Max turned the blocked emergency exit into a potato, allowing everyone to escape.
25  70.73-72.66 Somehow, he reached the final.
26  72.91-74.75 Titan charged toward Max at full speed.
27  74.86-78.47 But Max touched the ground beneath Titan, turning it into a giant potato.
28  78.56-81.05 Titan slipped and flew straight out of the arena.
29  81.36-82.83 The entire crowd went crazy.
30  83.09-86.29 But suddenly, an enormous meteor appeared above the city.
31  86.40-88.40 Every superhero tried to destroy it.
32  88.50-90.12 Even Titan wasn't strong enough.
33  90.22-92.63 Max asked Titan to fly him toward the meteor.
34  92.74-94.78 For the first time, they worked together.
35  94.88-97.35 Just seconds before impact, Max touched the meteor.
36  97.65-99.97 It transformed into a gigantic potato.
37 100.07-102.40 Titan pushed it safely into an empty field.
38 102.66-104.37 The entire city celebrated.
39 104.47-106.87 Max became the world's most famous superhero.
40 106.97-107.66 And his grandma?
41 108.07-110.82 She used her laser eyes to cook the giant potato.
42 110.92-113.67 The entire town enjoyed free french fries for the next six months.
```

## Spend

- Fish: $0 (free engine). GPU: $0.00 so far.

## Next

GPU: scratchpad gpu_ep004.py <log> preview|final (guard $0.78 total, ledger ep004_spend.json, pods tried ukdjbax8mkfe71, sm539bzevmxeak, then the temporary 2p917p7x4z5bdk). Then QC, the 90 MB copy, report.
