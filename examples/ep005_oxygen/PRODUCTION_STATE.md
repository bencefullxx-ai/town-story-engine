# Episode 005 "Everyone Had 10 Minutes of Oxygen Left": production state

Read this first after a context compaction or a restart, then continue from "Next". Do not redo finished steps.

## Stage

- [x] Project inspected (git clean, ElevenLabs check OK, pods ukdjbax8mkfe71 / sm539bzevmxeak / 2p917p7x4z5bdk
      all EXITED, RTX PRO 4000 Blackwell $0.57/h)
- [x] Script (`script.txt`: 47 NARRATOR lines + DANIEL + CREATURE, 319 words), HPC: rule + stakes in line 1,
      blackout at 7.6 s, countdown 10 -> 8 -> 5 -> 1 min -> 10, 9, 8 s, the eye at 69 s, the twist at 105-110 s
- [x] Voice test (3 narrator lines + Daniel + creature): alignment 40/40, levels matched; Whisper model download is
      blocked here (huggingface), so pronunciation was checked by ElevenLabs' character alignment (numbers written
      as words: "two thirteen")
- [x] New in `audio_tools/dialogue_voice.py`: voice.json `"fx": "monster"` (rubberband pitch 0.62 + 0.44 layers,
      cavern echo; word times unchanged) and character lines levelled to the narrator's speech (+ `"gain_db"`)
- [x] Full narration: ElevenLabs "Roblox" 0.95, 309/309 words timed, **110.1 s** (gap 0.2 / 0.26 / scene 0.5,
      countdown pauses). ~1,760 credits (cached in bounce/clips/ep005_oxygen/audio/lines)
- [x] Music: signature v2 at **12 dB under the voice** (brief: ~3 dB louder than Episode 004's 15 dB)
- [x] Sets (render/setlib): oxy_city (night city + plaza, render/oxy_kit.py), oxy_roof, oxy_gate, oxy_tunnel,
      oxy_pipes, oxy_core; looks city_night / city_dark / tunnel / tunnel_red / chamber / chamber_on (sets.py)
- [x] Lights: switchable lamps now have groups ("street", "windows") and inverted emergency lamps (ON in the
      blackout); plan "lamps": ["street"] / "lights": [..., group]; haze no longer hijacks a lamp's emission
- [x] Props (render/proplib_ep005.py): oxy_tower (fans "fans" speed), city_screen (images, pole, glow, blink),
      city_car (crash), grate_shadow (slide, bang), restart_console (open, press, alarm, screen), power_lever,
      creature (open, look, glow_eye, shake, stir; eye over the engine), steam, tower_beam, phone_hand
- [x] Pictures bounce/tools/make_ep005_papers.py (20 ox_*), sounds audio_tools/ep005_sounds.py (14)
- [x] Daniel: outfit.py "daniel" (navy coveralls, orange hi-vis, MAINTENANCE, yellow work hat)
- [x] Plan shots: "shake": [ref0, ref1, amp %] and "handheld": true (plan_story._shot_extras)
- [x] Plan (make_plan.py, 49 beats), check **0 problems** (3 waivers: walls x2, "pipes ran")
- [x] CPU stills review, 3 rounds (scratchpad stills2.py CLIPNAME=ep005_oxygen <out> [beats]); fixes: hook =
      aerial push, screens without blink (strobing), red fill at the plaza screens, brighter underground looks,
      tunnel end walls (sky showed), cavern walls to the roof, eye lids 7.5 (iris poked through), Daniel at the
      console (20, -0.85) yaw 150, restart lights "all" at once, cameras out of walls / the engine's line
- [x] Framing 64 / 23 / 13 % (+30 object shots: screens, eye, phone, signs)
- [x] GPU final on the new pod 86qlucscgjz9ba ($0.42; usual pods had no free GPU, user: "U can choose another one")
- [x] Review found 2 black shots (camera inside a far-side building) + 7 more issues -> 9 beats re-drawn on pod
      xrfzt5riqh8izi ($0.13, remote_gpu/fix_segments.py) and spliced (bounce/tools/splice_segments.py); GPU total $0.55
- [x] Delivery: cut to black at 109.95 s, two-pass 6113k -> Episode_005/DanBloxStory_EP005_FINAL.mp4 (87 MB, 110.73 s,
      3322 frames); QC 15/15 (black = the planned cut only); every second reviewed
- [x] Deliverables: FINAL mp4, THUMBNAIL png, SCRIPT, CAPTIONS srt, NARRATION wav, REPORT, titles/captions texts

**DONE** (2026-12-01).

## Scene timings (real narration, seconds)

```
 0   0.00-  4.57 In this city, if the oxygen machine ever stops, everyone has exactly ten minutes to live.
 1   4.77-  7.10 That's why nobody is ever allowed to turn it off.
 2   7.60- 11.15 But last night, at two thirteen in the morning, the entire city went dark.
 3  11.35- 13.23 Every screen turned red at the same time.
 4  13.43- 14.51 Oxygen failure.
 5  14.71- 15.91 Ten minutes remaining.
 6  16.41- 18.79 People ran into the streets, gasping for air.
 7  18.99- 20.53 Cars crashed into each other.
 8  20.73- 23.24 One by one, the buildings started shutting down.
 9  23.74- 27.71 Across town, a maintenance worker named Daniel got a message from an unknown number.
10  27.91- 29.03 Only three words.
11  29.23- 30.59 Restart the machine.
12  30.79- 33.17 Daniel raced to the old facility under the city.
13  33.37- 36.04 But when he got there, the doors were already open.
14  36.24- 38.74 Nobody had been down here in over twenty years.
15  39.24- 40.47 Eight minutes left.
16  40.67- 43.59 As he walked deeper, he heard something moving behind the walls.
17  43.85- 46.40 DANIEL: Hello? Is somebody down here?
18  47.06- 49.08 Suddenly, the emergency lights turned on.
19  49.28- 53.93 Hundreds of giant pipes ran along the walls, and every single one led deeper underground.
20  54.13- 56.64 Daniel followed the cables all the way to the main chamber.
21  57.14- 58.18 Five minutes left.
22  58.38- 59.56 The machine wasn't broken.
23  59.76- 61.43 Someone had turned it off on purpose.
24  61.63- 64.43 And behind the giant engine, something was breathing.
25  64.93- 66.05 Daniel stepped closer.
26  66.25- 67.92 The whole chamber started shaking.
27  68.12- 69.59 And a massive eye opened.
28  70.49- 72.69 The oxygen machine was never making oxygen.
29  72.89- 74.66 It was keeping something alive.
30  74.86- 77.63 And the entire city had been built right on top of it.
31  78.13- 79.02 One minute left.
32  79.22- 81.31 Daniel ran to the emergency restart button.
33  81.51- 83.34 But a warning flashed on the screen.
34  83.54- 85.22 Restarting will wake the subject.
35  85.42- 87.74 Up in the city, people were dropping to their knees.
36  87.94- 88.60 Ten seconds.
37  89.15- 89.77 Nine.
38  90.37- 91.13 Eight.
39  91.53- 92.79 Daniel pressed the button.
40  93.59- 94.84 The lights came back on.
41  95.04- 96.35 The air came rushing back.
42  96.55- 97.86 The whole city cheered.
43  98.06- 99.31 Daniel had saved everyone.
44  99.81-102.14 But deep underground, something started to move.
45 102.34-104.35 Every screen in the city changed at once.
46 104.55-105.49 Subject awake.
47 105.69-107.36 Then the entire city heard a voice.
48 107.97-109.77 CREATURE: Who turned on the lights?   (then cut to black)
```

## Key decisions

- Genre: sci-fi survival thriller with a creature twist (night city, red emergency light, underground industry).
- Planted rewatch clues: the city's logo is an EYE (screens, flags, the oxygen tower); the facility door says
  "SUBJECT HOLDING - LEVEL 9" before the reveal; pipes pulse like breathing from the first tunnel shot.
- The creature is shown in pieces: shadows / something moving behind grates -> breathing behind the engine ->
  the eye opens (69 s) -> moving at the end; never fully shown (the voice is the last hit).
- Captions: house style ("reference" yellow, ~75 %) unless the framing needs reference3.
- GPU: no episode budget in the brief -> CLAUDE.md: automatic only if the whole job <= $0.80.

## GPU log

- 16:07-16:45: all three pods "not enough free GPUs" on their machines (nothing started, $0); the driver died with a
  session restart at 16:45 (pods checked: all EXITED). 18:52: driver restarted (scratchpad gpu_ep005.py, retries
  every ~2 min, up to 30 rounds). A NEW pod on another machine needs the user's network approval (CLAUDE.md).
- Done meanwhile: thumbnail Episode_005/DanBloxStory_EP005_THUMBNAIL.png (CPU frame of beat 13, "10 MINUTES / OF AIR
  LEFT"), script / captions .srt / narration .wav / titles in Episode_005/, report generator scratchpad
  ep005_report.py (needs ep5/report_extra.json + ep005_spend.json + qc.json).

## Spend

- ElevenLabs: ~1,760 characters (credits). GPU: $0.00 so far.

## Next

GPU final: scratchpad gpu_ep005.py <log> final (guard $0.78, ledger ep005_spend.json; pods ukdjbax8mkfe71,
sm539bzevmxeak, 2p917p7x4z5bdk). No GPU preview (budget: CPU stills instead). Then cut to black at 109.95 s
(ffmpeg drawbox, keep out_raw.mp4), QC, thumbnail (bounce/tools/thumbnail.py), deliverables Episode_005/.
