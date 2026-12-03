# Episode 007 "In This Town, Every Punch Makes You $1,000 Richer": production state

Read this first after a context compaction or a restart, then continue from "Next". Do not redo finished steps.

## Brief (user, 2026-12-03) - the points that differ from the house rules

- Comedy / money. Target **1:35-2:10**. FIRST PERSON: Alex tells his own story ("Hi, my name is Alex, and...").
- Money math (never unexplained money): Alex $5 -> 2 punches $2,005 -> 10 punches $12,005 -> pays Brad $5,000 ->
  $7,005 -> sports car $7,000 -> $5. Brad $8,000 -> $6,000 -> -$4,000 -> +$5,000 = $1,000 -> punches the officer: $0.
  Officer +$1,000.
- Every transaction visible: money counters over heads (Alex green, Brad gold; red when dropping / negative), "+$1,000"
  / "-$1,000" pops, coins, phone bank screens, cash sounds. NO red circles / arrows / scribbles on text: the "comic"
  text style is now white with a BLACK outline (post.py, permanent).
- Captions: phrases (Episode 006 style). CTA last: "Would you let someone punch you for $1,000? Follow for more
  crazy town rules." No black screen at the end.
- Spending: the user approves GPU / cloud rendering and one-time production costs for this episode (no
  subscriptions, no unrelated purchases, track every cost). Do not publish.

## Stage

- [x] Inspected: git clean (branch claude/wizardly-davinci-kmi77o), pods all EXITED, soundtrack v2 present
- [x] Script (examples/ep007_punch/script.txt): 47 lines, 310 words; ALEX (voiceover) = narrator voice on and off
      screen; BRAD (en-US-EricNeural +10Hz), DEALER (en-US-RogerNeural)
- [x] **ElevenLabs FAILED for real** (2026-12-03): HTTP 401 "subscription_required / ivc_not_permitted: Instantly
      cloned voices are not available on your current plan" (the key still reads the voice). Not upgraded (no
      subscriptions). Brief allows Fish when ElevenLabs genuinely fails -> narrator = Fish Audio "roblox rant" (the
      Every Step Costs $1 voice), run with env TSE_NARRATOR=fish (settings.json unchanged)
- [x] Narration: 110.9 s, 47 lines (Fish 42 lines, 268/281 words timed; the untimed word in 13 lines is a $ amount,
      interpolated)
- [x] Characters: outfit.py alex (remy, teal hoodie), brad (dex, red letterman jacket, gold B + chain, 1.1x),
      dealer (principal, black suit); officer = existing "officer"
- [x] Sets rich_street (palms, mansions, see-through LUXURY MOTORS showroom + driveway), car_dealer (showroom,
      turntable); props sports_car (gold roadster: window rolls down, wheels spin), turntable; pictures
      make_ep007_papers.py (bank screens a5..a5end / b1000 / b0, TOWN RULE billboard, LUXURY MOTORS, $7,000 price)
- [x] Plan (make_plan.py, 47 beats): check 0 (waiver "on the spot"); framing 68 / 22 / 10 %; money counters
      verified punch by punch; music 9.5 dB under the voice (brief: a little louder than Episode 006's 10.5)
- [x] CPU stills rounds 1-3 (money times pinned to beats: plain numbers in money_events / coins / dollars are
      ABSOLUTE seconds; counters hidden in close-ups; facings toward the road cameras; showroom / car framing)
- [x] GPU preview (540x960, 8 samples, pod zkc11kucowsh1r, 3399 frames in ~8 min; QC 14/15, only "format" = preview
      size). Reviewed every half-second. Fixed: b19 Alex close-up too high; b27/b28 Brad close-ups lower and wider (his
      eyes show under the bangs), no walker crossing the phone; b29 Brad's wind-up in frame; b30/b31 Alex steps to
      (-4.2, -3.6) so he no longer hides the officer being punched; b34 tracking camera on the road side (palm trunks
      blocked Alex), slower walk from x -28; b36 the dealer no longer turns his back; b43 two-shot (Alex's face, the
      window going down, Brad); b46 last shot down the avenue after the car; rich_street red sedan moved out of the
      hero car's lane (the car drove through it). Check 0, CPU stills of every changed shot OK.
- [x] ElevenLabs re-tested 01:04 (one line): still 401 ivc_not_permitted -> Fish narration stays
- [x] GPU final v1 (1080x1920, 24 samples, pod zkc11kucowsh1r, ~19 min, $0.36): QC 15/15 (113.30 s, 3399 frames,
      30 fps, -14.3 LUFS, no black / static / flash; ends on the car driving away). Kept as scratchpad ep7/final_v1.mp4.
- [x] Review of every half-second of the final. Fixed in make_plan.py (CPU stills checked): b20 the ten-punch montage
      (Alex faces the camera, Brad at his side, pops only on the first punch, contacts to "end"); b13 Alex turns to
      yaw 70 (no back); b14 Brad filmed level; b16 Alex opened to yaw -115 + camera (5.5, -5.4) for the offer, then
      Brad's shocked reaction from HIS RIGHT side (front ang -40: his bangs hide his face from the left), Alex's counter
      hidden in b16 (his coin covered Brad's "$6,000"); b17 "Deal!" camera from (-5, 5.5). Framing 68 / 23 / 10 %.
- [x] Repairs on pod zkc11kucowsh1r (fix_segments, pod stopped after each): beats 13,14,16,17,20 ($0.11); then 17
      (Alex's counter hidden: it overlapped Brad's) + 20 (coins burst from just behind Alex's head) ($0.064); then 10
      ('Another $1,000!' coin fountain behind his head) ($0.043). Spliced into final_v1 -> scratchpad ep7/final_v3.mp4:
      3399 frames, QC 15/15; repaired stretches checked at 5 fps; sound rebuilt from the final plan = identical.
- [x] Thumbnail rebuilt from the final montage frame 92 (scratchpad ep7/thumb.py). Delivery: deliver.sh final_v3.

## Line timings

```
 0  0.00-  2.96 Hi, my name is Alex, and I actually LOVE getting punched.
 1  3.16-  7.19 Because in my town, every time someone punches me, I get $1,000.
 2  7.39-  8.59 But here's the crazy part.
 3  8.79- 11.46 The person punching me LOSES $1,000.
 4 11.96- 13.63 At first, I thought this was a joke.
 5 13.83- 15.73 I only had $5 to my name.
 6 15.93- 19.51 Until Brad, the richest bully in school, walked up to me and punched me.
 7 19.71- 22.69 My phone immediately showed plus $1,000.
 8 22.95- 24.38 BRAD: Out of my way, loser!
 9 24.64- 25.76 He punched me again.
10 25.96- 27.70 Another $1,000!
11 27.90- 29.06 I checked my balance.
12 29.26- 32.25 I had gone from just $5 to $2,005.
13 32.75- 34.71 Then I noticed something even crazier.
14 34.91- 38.58 Every time he punched me, his balance went down by $1,000.
15 38.78- 40.20 So I came up with a plan.
16 40.40- 44.05 ALEX: Hey Brad! I'll pay you $5,000 if you punch me ten more times.
17 44.31- 46.78 BRAD: Easiest money ever. Deal!
18 47.04- 48.81 He thought he was making easy money.
19 49.01- 51.41 But he had absolutely no idea what I was planning.
20 51.91- 53.27 He punched me ten times.   (+1.6 s punch montage)
21 55.07- 57.09 My balance went up by $10,000.
22 57.29- 59.81 I paid him the $5,000 I promised.
23 60.01- 62.34 But he had lost $10,000 from punching me.
24 62.54- 64.68 I had just made $5,000 profit.
25 64.88- 66.65 And he had lost $5,000.
26 66.85- 68.55 Then he finally checked his phone.
27 68.81- 71.95 BRAD: One thousand dollars?! I had eight thousand!
28 72.21- 72.90 He was furious.
29 73.10- 74.98 He tried to punch me one last time.
30 75.48- 76.58 But I stepped aside.
31 76.78- 78.91 He accidentally punched a police officer.
32 79.11- 81.09 The officer got $1,000.
33 81.30- 83.41 And Brad lost his last $1,000.
34 83.91- 86.00 Now I had $7,005.
35 86.19- 88.78 So I walked into the richest car dealership in town.
36 89.04- 92.67 DEALER: Our most expensive sports car. Seven thousand dollars!
37 92.93- 94.10 I bought it on the spot.
38 94.30- 96.31 Back to $5, but totally worth it.
39 96.51- 98.00 And guess who was standing outside?
40 98.20- 98.70 Brad.
41 98.90-100.09 He was completely broke.
42 100.36-101.55 BRAD: Can you spare some money?
43 101.81-103.41 I rolled down my window and said:
44 103.61-105.21 ALEX: You should've watched where you were punching.
45 105.71-108.41 Would you let someone punch you for $1,000?
46 108.61-110.56 Follow for more crazy town rules.
```

## Narrator remake (user, after delivery: "Do the elevenlabs voice not this voice")

- 2026-12-03: clone still refused (401 ivc_not_permitted). Account tier = "payg" (pay-as-you-go),
  can_use_instant_voice_cloning False (GET /v1/user/subscription, free). User chose: they change their plan
  themselves; scratchpad ep7/el_wait.py polls (free) until cloning is allowed.
- When allowed: narration in the "Roblox" clone (no TSE_NARRATOR), new timings, plan rebuilt from them, check,
  CPU stills, GPU final (+QC, full review), delivery as v2 files (keep the Fish version), report, commit.
- Superseded the same day: the user asked for a free self-hosted clone instead (Qwen3-TTS brief). The poller was
  stopped. The narrator is now Qwen3-TTS (settings "narrator" = qwen3tts; Voice_Test/REPORT.md). Episode 007 stays
  the Fish version as delivered. A Qwen remake of Episode 007 only if the user asks (same steps as above, with
  the default narrator; keep the Fish files).
- Later on 2026-12-03, after the A/B test, the user chose the real ElevenLabs voice again ("I want AB_ElevenLabs
  voice as our narrator for our video"): settings "narrator" = elevenlabs. Free check right after: tier still "payg",
  can_use_instant_voice_cloning False; the voice "Roblox" is still in the account. Waiting for the user to change the
  plan; then the ElevenLabs remake of Episode 007 (steps above; GPU final ~$0.36, inside the $0.80 rule).

## Spend

- ElevenLabs: 0 (refused before any audio; re-test refused too). Fish Audio: ~2,000 characters (existing account).
- GPU: preview $0.23 (pod zkc11kucowsh1r uptime 1454 s x $0.57/h; it stayed on across a failed first try and the
  preview). Ledger: scratchpad ep007_spend.json (corrected; episode cap $1.50).

## Next

Done except sending: report Episode_007/DanBloxStory_EP007_REPORT.txt. GPU total $0.81 (preview 0.23 + final 0.36
+ repairs 0.22), ledger scratchpad ep007_spend.json; pod EXITED, settings pod_id ukdjbax8mkfe71.
