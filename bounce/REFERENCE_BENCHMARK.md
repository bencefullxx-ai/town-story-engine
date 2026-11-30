# Reference benchmark (DanBloxStory quality bar)

Measured 2026-11-30 from the user's reference video (a Roblox story Short, Google Drive link in the Episode 001
brief) with FFmpeg: cut detection, a frame from the middle of every shot, full-size caption crops, caption-change
counting. A production benchmark, not a story to copy. Its frames are not stored in the project (someone else's
work); only these measurements are.

## Numbers

| what | reference | our rule |
|---|---|---|
| length | 146.9 s (142 s story + a TikTok end screen) | > 90 s, target 120-150 s, no end screen / watermark |
| frame rate / size | 30 fps, 576x1024 (a re-encode) | 30 fps, 1080x1920 |
| shots | 83, average 1.77 s, median 1.76 s, 5 over 3 s, 11 under 1 s | a cut every 1.5-2 s, nothing over 3 s |
| narration pace | ~448 words in 142 s = **3.2 words/s**, each caption word ~0.2 s | calm and clear (user: "too fast" at 4.6 w/s) |
| loudness | -17.9 LUFS integrated, LRA 3.5 LU | -14 LUFS, true peak under -1 dB |

## Look

- **Captions:** one word at a time, lowercase, heavy rounded-geometric sans (our `Montserrat-900.ttf`), colour
  **#E2FD07** (electric yellow, RGB 226 253 7), thick black outline + soft drop shadow, centred at **~75 % of the
  height**, up to ~70 % of the width for long words; sizes vary (pop-in).
- **Town:** dense, colourful, detailed: aerial establishing shots of many buildings, roads with crossings, sidewalks,
  lamp posts, benches, flower beds, trees, parked and moving cars, police cars, fire trucks, vans; lots of extras
  (police, kids, firefighters, residents) doing things.
- **Story through objects:** readable signs ("WARNING NO WATER", "TOWN RULES", "POOL CLOSED"), a TV weather
  forecast, a glowing bedside clock "12:00": every fact the narrator says is shown on a sign, screen or prop.
- **Light:** bright saturated daytime with soft clouds; grey overcast with rain; night in deep blue with a moon,
  lit windows, wet reflective streets, rain streaks, lightning; strong mood changes between scenes.
- **Monster:** huge, readable silhouette; shown first in parts (teeth, eye, hand), glowing cyan eyes in the dark,
  extreme close-ups of eyes and teeth, low angles looking up; the full body comes late.
- **Camera:** aerial flyovers, low angles, tracking runs down streets, over-the-shoulder, POV (binoculars: round
  black mask), extreme close-ups of faces and details; always a reason for the cut.
- **Faces:** classic blocky Roblox characters with expressive faces (shocked "o" mouth, worried eyebrows, sweat
  drop), tight close-ups for reactions; the same hero in the same clothes in every scene.
- **Ending:** inside a house at night, the door opens onto the threat; a clear last image.
