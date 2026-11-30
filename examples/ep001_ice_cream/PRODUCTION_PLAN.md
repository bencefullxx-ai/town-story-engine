# Episode 001 "Never Buy Ice Cream After Sunset": production plan

Benchmark: `bounce/REFERENCE_BENCHMARK.md`. Storyboard: `bounce/clips/ep001_ice_cream/STORYBOARD.md` (from
`storyboard.py`, timecodes from the real Fish narration). Everything below is CPU work; the paid GPU is used only
after approval, for test frames, the animated preview and the final.

## 1. Engine upgrades (reusable for every episode)

| upgrade | why | how |
|---|---|---|
| **30 fps** | the brief (and the reference) | `FPS` in plan_story / run / qc; walk / run / scurry cycle steps re-snapped to the 1/30 s grid (BOUNCE_ANIMATION_GUIDE 4.8 rule, now for 30) |
| **Reference captions** | match the benchmark | one lowercase word, Montserrat Black, #E2FD07, thick black outline + soft shadow, centred at 75 % height, short pop-in |
| **Melody layer** | separate audio layers | a 5th stem (narration / signature music / ambience / melody / effects) through mix.py, own level, ducked like the music |
| **Flashback look** | 20 years ago vs today | a warm, faded, lightly grained grade per beat (`"grade": "flashback"`) |
| **Switchable streetlights** | "every streetlight went out" | street lamps whose lights + glowing heads turn off one by one on a word, and back on |
| **Animated text props** | menu names, posters, newspaper, signs | text textures on props; letters that fade in ("Jake's name was slowly appearing") |
| **Transformation rig** | gradual monster | the driver's face swaps (smile wider in steps, white glowing eyes), arms scaling longer, then the monster creature |

## 2. Sets (new, saved in `bounce/render/setlib/`)

- **maple_street**: two rows of houses (porches, windows lit at night, lawns, fences, mailboxes), sidewalks, a road
  with markings, street lamps, trees, parked cars; looks: day, sunset, night, foggy dawn. Jake's house and Oliver's
  house are two of its houses (one window per bedroom faces the street).
- **town_aerial**: the whole town from above (dozens of houses, the town hall, the police station, roads, park) for
  establishing shots, search scenes and the "different neighborhood" (recoloured).
- **police_station**: inside (desks, files, cassette recorder, corkboard with posters and red string, window).
- **town_hall**: steps, columns, podium with microphones, banner, crowd area.
- **jake_bedroom**: from `bedroom`: window onto the street, bed with pillow, bedside clock, piggy bank, wall clipping,
  night / morning looks. **oliver_bedroom** recoloured from it.
- **town_edge**: the road out of town, TOWN LIMIT sign, barriers, room for police cars.

## 3. Props and vehicles

ice cream truck (one design for the whole episode: serving window, menu board, freezer chest with frost, speaker
horn, headlights, FREE ICE CREAM sign, driver's door that opens), police car (flashing light bar) x3, road barriers,
warning signs (NO ICE CREAM AFTER SUNSET, new and rusty), MISSING posters (portraits rendered from the avatars),
newspaper (headline + the driver's photo), ice cream cone (unfinished, melting), five-dollar bill, crayon drawing,
cassette recorder, corkboard, podium + banner, bedside clock (11:00 PM), piggy bank, flashlights, glowing music notes.

## 4. Characters

Jake (hero, same clothes in every shot), Oliver, Emma, Oliver's mom and dad, Jake's mom, the investigating officer
(young, then grey 20 years later), 2-3 more officers, the mayor (existing `mayor`), the driver (ice cream man:
white cap and uniform), townspeople and kids (existing cast as extras), the **monster** (new creature: very tall and
thin, very long arms, glowing white eyes, a huge stretched smile, the driver's uniform torn; frightening, no gore).

## 5. Sound (separate layers, mixed with FFmpeg)

narration (Fish) | signature soundtrack (looped, under the voice) | ambience (suburb day / night, wind, crowd) |
**ice cream melody** (an original music-box tune; a slightly different version after each missing child; muffled
under the pillow; with Jake's voice humming it at the end) | effects (engine, sirens, police radio, kids playing,
freezer rattle and knocks, whisper, electrical buzz and lights off, newspaper, clock, footsteps, running, money,
heartbeat, breathing, growls, transformation cracks, doors and locks, final impact).

## 6. GPU (only after approval)

1. a few test frames of key shots (street at night, truck, monster, bedroom) next to the benchmark frames;
2. a low-resolution animated preview of the whole episode;
3. the final 1080x1920 30 fps render, frames saved as they finish (resumable), downloaded and checked, pod stopped.
Estimate from Death Clock v2 (2089 frames in ~11 min of GPU, $0.12): ~5000-6500 frames at 30 fps with richer night
scenes, about 1.5-2.5 GPU hours for the final (~$1-1.50 at $0.57/h), plus ~$0.30 for the tests and the preview.
