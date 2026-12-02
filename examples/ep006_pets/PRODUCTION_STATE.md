# Episode 006 "In This Town, You're Not Allowed to Have Pets": production state

Read this first after a context compaction or a restart, then continue from "Next". Do not redo finished steps.

## Brief (user, 2026-12-02) - the points that differ from the house rules

- Target **2:45-3:00** (this episode's own length). **No cut to black**, no end card: the final scene (Max + Lucky,
  hundreds of dogs moving toward town, creatures fleeing) plays out with narration + music.
- Captions: NOT one word at a time -> new plan "captions": "phrases" (post.build_caps: clauses of <= 5 words,
  longer ones in balanced 3-4 word parts, never ending on a little word; style "phrase" Fredoka yellow, ~70 %).
- Native 1080x1920 (the pod final already renders 1080x1920, samples 24: verify on the final file).
- Lucky must be the same golden puppy everywhere and move a lot (walk, run, head tilt, bark, growl, jump).

## Stage

- [x] Inspected: git clean, pods all EXITED, ElevenLabs "Roblox" OK
- [x] Script (examples/ep006_pets/script.txt): user's story + bonding lines, a planted clue (Lucky never barks at
      Mom, hides when Dad walks past), raid + chase escalation, closing line "And now, the dogs were taking their
      town back."; 62 lines, 453 words; MAYOR (en-GB-RyanNeural -8Hz -12%) and MAX (en-US-BrianNeural +14Hz)
- [x] Voice test + full narration: 439/439 narrator words timed, **154.9 s** (+ tail 10 s = ~165 s), ~2,450 credits
- [x] Phrase captions (post.build_caps, shared by story_render and splice_segments)
- [x] Assets: render/proplib_ep006.py (puppy + anims trot/run/tilt/look/bark/growl/jump/shiver/sit/sleep, puppy_held,
      pet_held (grey hook dog), letter_pet, dog_pack, rain, police_glow, cardboard_box, black_drip), imposters
      outfit.py imp_* (white_eyes, long arms, claws), set town_edge (dawn_gold), looks rain_dusk / dawn_gold /
      raid_night, pictures make_ep006_papers.py, sounds audio_tools/ep006_sounds.py
- [x] Plan (make_plan.py, 62 beats): check **0 problems** (2 picture waivers: "dogs" on the sign line, "dog" = a wish);
      framing **62 / 31 / 7 %** (+18 object shots: signs, Lucky alone, the letter)
- [x] Stills round 1 (beats 0-24): fixed car covering the sign, back-of-head shots (kid, Lucky growling), empty run
      shot, Lucky facing away from the front door (door = living_room right wall x 16, y 1.5), sleeping Max + Lucky
      on the bed (puppy anim "sleep"), mayor through the window (telephoto 30), rain kept off the lens
- [x] Stills rounds 2-6 (all beats, then every changed beat): living room raid brightened (raid_night + police_glow
      inside), Max / Dad / creature facing each other, carried puppy level (hold_rot -90 + hold_forward), creatures
      placed in depth (9:16), police car moved off the road, pit threshold 0.25 (no rubble at running feet),
      sleeping shot from the foot of the bed, hook / dining / mailbox / bedroom cameras
- [x] Plan final: check **0** (2 waivers), framing **63 / 29 / 8 %**, music 10.5 dB under the voice (brief: a little
      louder than Episode 005's 12), local audio-only mix OK (164.87 s, -14.4 LUFS, peak -4 dB, 414 sound events)
- [x] Text deliverables in Episode_006/: SCRIPT, CAPTIONS.srt (sentences), CAPTIONS_ONSCREEN.srt (phrases), NARRATION
      wav, YouTube / TikTok / Instagram texts
- [x] GPU final: all five pods busy -> new pod `zkc11kucowsh1r` (user: "U can create a new pod just do the video";
      host approved), 1080x1920 30 fps, 4946 frames, $0.51; QC 15/15
- [x] Review of every half-second: 7 shots repaired (police car through the lens at 1 s / 76 s, Lucky under the
      captions at 33 s / 49 s, caption over the letter at 73 s, chase camera through a parked car at 135.5 s, Max
      barely in the town-edge shot at 142 s) -> CPU stills -> remote_gpu/fix_segments.py (SPENT guard on the episode
      total) $0.12 -> splice_segments.py -> QC 15/15 again; GPU total **$0.63**; all pods EXITED, none deleted
- [x] Delivery: Episode_006/DanBloxStory_EP006_FINAL.mp4 (87.8 MB, two-pass, no cut to black, ends on the dawn
      scene) + MASTER (162 MB) + THUMBNAIL + REPORT + script / captions / narration / titles

**DONE** (2026-12-02).
- [ ] GPU final (<= $0.80; fall back to new pods if the usual are busy), QC, review every shot, deliver

## Line timings

```
 0   0.00-  2.38 In this town, nobody was allowed to own a pet.
 1   2.62-  4.92 Dogs, cats, birds, even fish were illegal.
 2   5.16-  8.48 If the police found an animal in your house, they took it away immediately.
 3   8.72- 10.13 But nobody knew why.
 4  10.67- 13.80 Until one boy found a tiny dog abandoned outside his house.
 5  14.70- 15.70 His name was Max.
 6  15.94- 20.35 He had always wanted a dog, but his parents refused because of the town's strict rules.
 7  20.59- 24.88 One rainy evening, Max found a little golden puppy hiding inside a cardboard box.
 8  25.12- 26.48 It was freezing and hungry.
 9  26.72- 28.55 So Max secretly brought it home.
10  28.79- 30.28 He named the puppy Lucky.
11  30.52- 34.33 Lucky followed him everywhere, and slept at the end of his bed every night.
12  34.57- 36.12 Max had never been so happy.
13  36.35- 38.84 For the first few days, everything was perfect.
14  39.38- 41.44 Until Lucky started acting strangely.
15  42.34- 45.98 Every night, at exactly two in the morning, Lucky barked at the front door.
16  46.22- 48.40 At first, Max thought it was just a normal dog.
17  48.63- 50.28 But Lucky never barked at his mom.
18  50.52- 54.26 And whenever his dad walked past, Lucky hid under the bed and shook.
19  54.50- 56.56 But one night, he looked through the window.
20  57.10- 58.98 There was a man standing outside.
21  59.72- 60.72 It was the mayor.
22  60.95- 61.95 He wasn't moving.
23  62.19- 63.91 He was just staring directly at the house.
24  64.15- 65.38 Then Lucky started growling.
25  65.92- 68.01 The mayor slowly smiled, and walked away.
26  68.75- 71.47 The next morning, Max found a letter in the mailbox.
27  72.31- 73.54 We know you have an animal.
28  74.44- 77.34 That night, police cars surrounded Max's house.
29  77.58- 80.06 Red and blue lights flashed through every window.
30  80.30- 82.03 His parents told him to hide Lucky.
31  82.27- 85.61 But Lucky suddenly ran downstairs and started barking at Max's father.
32  85.85- 87.11 Max was confused.
33  87.35- 89.21 Then Lucky bit his father's hand.
34  89.75- 91.06 His father didn't bleed.
35  91.30- 93.68 Instead, a strange black liquid dripped out.
36  93.92- 95.23 Max stepped backwards.
37  95.47- 97.28 His father slowly turned around.
38  97.52- 98.93 His face started changing.
39  99.77-100.93 It wasn't his father.
40 101.17-103.13 It was something pretending to be him.
41 103.37-105.33 Suddenly, Lucky jumped at the creature.
42 105.57-106.56 And it screamed.
43 108.26-109.75 Max ran outside with Lucky.
44 109.99-112.66 The entire street was filled with strange creatures.
45 112.90-115.14 And every single house had one thing in common.
46 115.98-116.92 No pets.
47 117.16-119.83 Then Max saw the mayor, standing in the middle of the road.
48 120.07-121.76 The mayor looked at Lucky, and whispered.
49 122.06-123.61 MAYOR: That's why we banned them.
50 123.91-124.31 MAX: Why?
51 124.91-127.55 MAYOR: Because animals can see what we really are.
52 128.55-131.35 Suddenly, every creature in the street turned towards Lucky.
53 131.59-134.10 And for the first time, they all started running.
54 134.34-137.79 Max picked up Lucky and ran through the town, as the creatures chased them.
55 138.03-141.33 His neighbours, his teachers, even the police were all chasing them.
56 141.57-143.24 They finally reached the edge of town.
57 143.48-145.55 There, hundreds of other dogs were waiting.
58 146.39-147.75 Max realized the truth.
59 147.99-149.48 The pets were never dangerous.
60 149.72-151.55 They had been protecting humans all along.
61 152.09-154.52 And now, the dogs were taking their town back.
```

## Spend

- ElevenLabs ~2,450 characters. GPU $0.63 (final $0.51 + 7-shot repair $0.12, pod zkc11kucowsh1r at $0.57/h).

## Lessons (this episode)

- police_car prop: yaw 0 = nose toward +x (length along x), NOT +y like the other props.
- A prop "anim" key name can clash between libraries (Episode 005's eye "look" took the puppy's "look"):
  proplib_story now sends dog / drip props only to proplib_ep006.animate.
- Rain: keep every camera of a beat outside the rain box (rain(x, y, w, d)): a drop at the lens is a white streak.

## Next

Nothing: Episode 006 is delivered. Not published (the user publishes); the soundtrack rights are still to be confirmed.
