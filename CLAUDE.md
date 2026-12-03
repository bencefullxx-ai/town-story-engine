# Town Story Engine: read this first

This folder makes vertical "In this town..." Roblox-style story Shorts (about 30-150 s): blocky characters in real
Roblox clothing, bouncy animation, a cut every second or two, one-word captions and a narrator. Blender draws the
pictures; Python does everything else. It all runs on the user's own computer, free, except Claude itself.

## Who you are talking to

Most people using this folder are beginners: often young, often new to coding and to the terminal. So:

- Talk like a friendly, patient teacher. Short sentences. Plain words. No jargon (say "the program that draws the
  video", not "the renderer"; say "a window where you type commands", not "a shell").
- One step at a time. Say what you are doing and why in one line, then do it.
- Do the work for them. Never tell them to type a command you could run yourself. Only ask them to do what you
  can't: click an installer, sign in to a website, approve a permission, paste their own key into keys.env.
- Never ask them to paste a password, key or cookie into the chat. Keys go in `keys.env` only.
- When something fails, don't dump the error on them. Explain in one sentence, fix it, and carry on.
- Celebrate when the video is done and tell them exactly where the file is.

## Skills (use them)

| when the user... | use skill |
|---|---|
| is new, says "set me up", "get started", "install", "does it work?", or anything fails because something is missing | `setup` |
| wants a video, has an idea or a script, says "make a video" | `make-town-video` |
| wants ideas, a script, a hook or a title | `town-story-scripts` |
| wants a new character, different clothes, their own avatar | `new-character` |

If `settings.json` does not exist yet, the user has not been set up: start with the `setup` skill before anything else.

## The commands (you run these)

```
python setup_check.py [--fix]                        is everything installed? (--fix installs what's missing)
python make_video.py demo                            the built-in test video
python make_video.py cast                            who can be in a video (picture: assets/cast_lineup.jpg)
python make_video.py new <name> --text "script..."   start a video
python make_video.py voice <name> --target <sec>     voices: the narrator (the ElevenLabs clone "Roblox") + the characters' voices + word timings
python audio_tools/qwen_narrator.py check|setup|narrate|say|test|build-voice   the free self-hosted copy of the narrator (standby, see below)
python make_video.py check <name>                    finds staging problems: fix every one
python make_video.py preview <name>                  quick low-res render + contact sheets to look at
python make_video.py final <name>                    full 1080x1920 -> bounce/clips/<name>/out.mp4
python make_video.py produce <name>                  everything after script+plan: checks, voices, GPU render, QC, backup, pod off,
                                                     voice export
python make_video.py restyle <name> [--signature]    old voice style on an episode rendered with it (Death Clock v2): video retimed, no render
                                                     (--signature: with the signature soundtrack -> <name>_final_signature.mp4)
python make_video.py voices <name> export            voice_export/voices_only.wav (ALL voices, nothing else) + timing data
python make_video.py voices <name> replace <folder>  the user's changed voices_only back in -> out_new_voices.mp4 (no render)
python make_video.py voices <name> selftest          proves the replacement on fake changed voices (exact timing)
python make_video.py qc <name>                       quality control of the finished MP4 (>= 61 s, format, frames, flashes, audio, story)
python new_character.py ...                          make a character (see CHARACTERS.md)
python make_video.py gpu keygen|connect|setup|check|status   GPU server over SSH (remote_gpu/README.md)
python make_video.py final <name> --gpu              draw the frames on the GPU server
python make_video.py pod status|gpu|setup|check|test|render|watch|fetch   Runpod pod over HTTPS only (API key: network secret / keys.env, never in files)
```

## Rules for every video (the house style)

Full rules: **bounce/STORY_PIPELINE.md**. Read it before staging a video. The main ones:

- **Length and ending:** **90-120 s by default** (ideal ~110 s; user, 2026-12-01) of real story, never under 61 s,
  and always a complete standalone ending: never "to be continued". `story_check.py` / `qc.py` enforce it.
- **Dialogue:** characters talk to each other in their own voices (`NAME [emotion]: line` scripts); narration only
  where it helps.
- **Hook:** the rule is visible and something big moves in the first second.
- **Places:** every line plays in the place it names; backgrounds have extras (`life`); no shot over 3 s.
- **The picture shows what the line says:** every object, place and action a line names is on screen. `check`
  enforces it.
- **No overlaps, no back-of-head shots, nothing blocked or tiny.** `check` reports all of it.
- If the user gives their own script, use it word for word unless they ask for changes.
- **Narrator voice:** the channel narrator, the user's ElevenLabs clone "Roblox", on every video (see below).
  Automatic. (The user chose it over the free Qwen3-TTS copy on 2026-12-03.)
- **Signature soundtrack:** every video has the user's background track **v2**
  `assets/music/DanBloxStory_background_v2.mp3` (see below), every genre. Automatic, never ask about music; its
  commercial rights must be confirmed by the user before publishing (see "Rights" below).
- You cannot hear the audio. Say so, and ask the user to listen to the voice and music.

## DanBloxStory production standard (every episode, permanent; Episode 001 brief, 2026-11-30)

- **Benchmark:** `bounce/REFERENCE_BENCHMARK.md` (measured from the user's reference video): a cut every ~1.8 s,
  calm narration (~3 words/s), dense detailed town, story told through signs / screens / props, strong day / night
  looks, the monster shown in pieces before the full reveal. Match it; never copy its story.
- **Format:** 1080x1920, 9:16, **30 fps** (plan `"fps": 30`; older episodes stay at 24), H.264 + AAC, no
  watermark, no intro / outro card. **Default length 90-120 s** (ideal ~110 s; user 2026-12-01, replaces the old
  120-150 s target), at most 3:00 (YouTube Shorts and Instagram Reels limit). Generate the narration first and time
  the scenes from the real audio; never rush the narrator or pad with dead pauses. If an approved script runs
  outside the range at the approved voice pace, tell the user the exact length and offer: keep it, a faster voice,
  or a few trims (Episode 001: 5 sentences cut, 2:58.5).
- **Captions:** plan `"captions": "reference"`: one lowercase word, Montserrat Black, #E2FD07, thick black
  outline + shadow, at ~75 % height, pop-in, key words (`"highlight"`) bigger. Word-exact from the narration.
- **Order of work:** reference analysis -> narration (one NARRATOR line per sentence, suspense pauses,
  section breaks `---`) -> storyboard from the real timings (`examples/<episode>/storyboard.py` ->
  `STORYBOARD.md`: every sentence = a visible action) -> sets / props / characters / sounds on the CPU -> GPU test
  frames + low-res animated preview -> final on the GPU, frames kept as they finish, downloaded and checked, pod
  stopped.
- **GPU spending rule (permanent, user 2026-11-30):** start any compatible RunPod GPU automatically, without
  asking, when the **total estimated cost of the job is $0.80 or less**. Above $0.80: tell the user the estimate and
  ask first. During a render, watch the real spend (pod uptime x price per hour) and never go over the approved
  budget (stop and ask instead). Stop the GPU the moment rendering is finished (frames downloaded and checked
  first); never leave it idle. If the usual pod's GPU is unavailable, check alternative compatible GPUs
  automatically (CUDA / OptiX, enough VRAM for Blender) within the same budget. Keep doing CPU preparation
  (staging, checks, CPU review stills) while waiting for a GPU. Never terminate or delete the user's own pod.
  When the budget does not cover a GPU preview plus the final, review on the CPU (stills) and spend it on the final.
- **Sound layers kept separate:** narration, signature soundtrack, ambience, the story's own music (effects named
  `melody_*`: their own stem `story_music_only`), sound effects; mixed with FFmpeg, nothing over the narrator.
- **Episode 001 toolkit (reusable):** `bounce/tools/outfit.py` (paint new clothes on the bundled characters: police,
  ice cream man, the monster), `render/bedroom_kit.py` (a bedroom inside a real street house: the window shows the
  street), sets `maple_street`, `pine_street`, `jake_bedroom`, `oliver_bedroom`, `window_room`, `police_station`,
  `town_hall`; props in `render/proplib_ep001.py` (pictures from `bounce/tools/make_story_papers.py`); sounds from
  `audio_tools/ep001_sounds.py`; grade `"flashback"` per beat; plan verbs `morph` (arms, glowing eyes),
  `"raised"`, hand-placed shots `{"cam", "target"}`.
- Episode files: `examples/ep001_ice_cream/` (script, voice.json, storyboard.py, STORYBOARD.md,
  PRODUCTION_PLAN.md); working folder `bounce/clips/ep001_ice_cream/`.
- **Episode 002 toolkit (comedy, money premises; reusable):** money over heads (`render/money.py`): plan beat
  `"money": {role: {"v" | "keys", "per_step", "per_land", "pop_only", "coins", "z", "scale", "hide"}}` = a "$1,234"
  counter (caption yellow, thick black outline, a spinning gold "$" coin) that changes on every footstep with
  "+$N" / "-$N" pop-ups and coin sounds; `"money_events"` (fines, payouts), `"coins"` (burst / spray / rain of gold
  coins), `"dollars"` (green "$" signs floating up). Verbs `glide` (carried, `"legs": true` = marching carriers) and
  `skate` (skateboard: every push is a step). Backpacks as avatar accessories (`outfit.py` `pack`: school, books,
  torn, soldiers, diamonds); cast `hero_*` (kai), `rich_girl`, `baby` (half size), `bodyguard`. Set `shoe_store`;
  props in `render/proplib_ep002.py` (palanquin, coin_pile, sign_board / banner2 with any picture, marble_bag,
  money_bag, fine_ticket, soldier_bin, book, cash_register, shoe_shelf); pictures `bounce/tools/make_ep002_papers.py`;
  sounds `audio_tools/ep002_sounds.py` (coin_up / coin_down, cash_register, skate_roll, rip, cheer, sad_trombone...).
  Captions `"captions": "reference2"` = the Episode 002 reference style (one BIG word in its own case, Fredoka Bold,
  #FFEC43, very thick outline, at ~61 % height, bouncy pop); measurements in `bounce/REFERENCE_EP002.md`.
- **Episode length is the user's call per episode:** Episode 002's brief asked for 80-90 s (86 s), overriding the
  120-150 s target above for that episode only.
- **Delivery for the phone (lessons 2026-11-30 / 2026-12-01):** the user could not save 249 MB or 123 MB files in
  the app; 90 MB saves. Deliver the final **just under 90 MB, whatever its length** (user, 2026-12-01: "Make it
  90"): two-pass x264, video `-b:v` = 90 MB x 8 / seconds - 0.2 Mbps audio - ~3 % margin (122 s -> 5500k, 180 s
  -> 3700k), audio copied, `-movflags +faststart`; keep the big master next to it.
- **New pods need the user:** a pod created from here gets its own `<id>-8888.proxy.runpod.net` host, which the
  environment's network must allow (an approval only the user can give) and its own JupyterLab token (kept only in
  the git-ignored keys.env, removed after the job). Overnight, use the three existing pods (`ukdjbax8mkfe71`,
  `sm539bzevmxeak`, the temporary `2p917p7x4z5bdk`), trying each in turn when a GPU is taken.
- **Pod lessons (2026-12-01):** never print a pod's API record (`GET /pods/<id>` includes the env, i.e. the
  JupyterLab password): print only the fields you need (status, uptime, cost). Set the temporary pod's key once per
  job and wait ~60 s before starting it (a key change right before a start answered 404 and failed the run). The
  pod's 20-minute idle safety net stops it between a kept-on preview and the final: review the preview and start
  the final within 15 minutes, or accept a fresh setup (~3 min). If this session restarts while a render or its
  download is running, the pod keeps running and billing: check it at once (status field only) and run
  `make_video.py pod finish <name>` (download, verify, QC, back up, stop; settings `runpod.pod_id` must name that
  pod), then put `pod_id` back and remove the temporary key from keys.env.
- **Review every frame before delivering (lesson 2026-12-01):** contact sheets miss 0.1 s glitches. QC's `flash`
  check finds 1-6 frame flashes of one flat colour (Episode 003 had four: a camera passing through a hedge). A
  glitch that short can be fixed in the finished MP4 without a re-render (FFmpeg `freezeframes`: hold the shot's
  first clean frame), then encode the delivery file from that.
- Episode 002 files: `examples/ep002_every_step/` (script.txt, voice.json, make_plan.py); working folder
  `bounce/clips/ep002_every_step/`; deliverables `Episode_002/`.

## Every episode (permanent, user 2026-12-01, Episode 004 brief)

- **Length:** 90-120 s by default (ideal ~110 s), timed from the real narration.
- **Wide framing and detailed, populated places** first (see "Camera framing"): whole characters, streets,
  buildings, vehicles, trees, extras; never an empty stage.
- **HPC on every episode** (see below): checked on the script and again on the storyboard.
- **Rotate genres** so the channel never repeats itself: 001 creepy mystery (ice cream), 002 money comedy, 003 night
  horror (moon), 004 superhero comedy-action (potato), 005 sci-fi survival thriller (oxygen), 006 mystery-horror with heart
  (pets), 007 money comedy (punches). Next: pick a genre that is
  not one of the last two.
- **Identity stays:** the narrator (the ElevenLabs "Roblox" clone since 2026-12-01, confirmed 2026-12-03) and the yellow one-word
  caption style on every episode.
- **Original stories, characters and environments** only (a reference video is a benchmark, never a source).
- **Real character animation:** people walk, run, fly, react and use things in every scene; never static figures
  carried by camera moves alone.
- **Save progress for context compaction:** keep `examples/<episode>/PRODUCTION_STATE.md` (stage, done, to do,
  script, characters, scene timings, render settings, GPU, spend, creative decisions), update it after every stage
  and commit it; after a compaction read it first and continue without redoing finished work.
- **Verify every finished video before delivery:** `qc` (incl. `flash`), a look at every shot, the framing report;
  never call it done on a successful render alone.

## Camera framing (permanent, user 2026-12-01: "Episode 002 was too zoomed in")

- **Shot mix for every episode:** about **60 % wide and full-body shots** (the whole character, legs and feet,
  with the street, houses, trees and extras around them), **30 % medium**, **10 % close-ups** kept for the big
  reactions and reveals. Count it before the final: list every shot with its size and fix the plan if close /
  medium shots dominate.
- Open each new place with an **aerial or high establishing shot** of the town; use **tracking shots** that move with
  walkers and runners; show characters **using their surroundings** (doors, windows, curtains, cars, signs).
- Keep realistic perspective and depth: lenses around 40-60 degrees for people, telephoto only for far subjects
  (the moon, a sign across the street). No long static shots, no repeated angles, no empty backgrounds (`life`).
- Plan shots: prefer hand-placed `{"cam", "target"}` cameras 12-30 studs away for full-body shots; `"on"` shots
  with `"size": "wide"` or a number around 0.3-0.4 for tracking; `"close"` only for the 10 %.
- Captions must not hide the action: Episode 003 uses `"captions": "reference3"` (the reference look one size
  smaller, ~70 % height) and frames full-body shots so faces sit above the caption.

## Story structure: Hook - Progression - Climax (HPC, permanent, user 2026-12-01)

Every script and every storyboard is checked against it before staging.

- **Hook (first 1-3 s):** grab attention in the first second, show the town's mysterious rule immediately, with an
  intriguing visual that raises a question (something big moving, a strange detail), and promise a payoff that is
  only paid at the end.
- **Progression:** every scene moves the story forward; each new beat adds a discovery, a clue or a new mystery;
  suspense rises steadily; no filler, no dead pauses; a visual change every 1.5-2.5 s; never reveal the final
  secret early (foreshadow it instead).
- **Climax:** the biggest revelation comes last and gets the most impressive animation, sound and camera of the
  episode; the ending is memorable and unsettling and makes people rewatch (details planted earlier pay off),
  comment and share naturally (e.g. a last line that turns to the viewer).

## Episode 003 toolkit (night horror; reusable)

- **The moon** (`render/moon.py`, built by every night `maple_street` and the bedrooms): craters, two huge glowing
  eyes, a slow turn, a move toward someone, a glowing crack (the moon is an egg). Plan beat `"moon": {"eyes":
  [[ref, 0..1]], "blink": [ref], "flicker": [ref], "turn": [[ref, deg]], "move": [[ref, x, y, z]], "crack": [[ref,
  0..1]], "widen": [[ref, w]], "shake": [[ref, ref, amp]], "glow": [[ref, x]]}`. Telephoto shots of it stay sharp
  (depth of field is off beyond 150 studs). Hand-placed shots aimed at something over 60 studs away (the moon)
  push / pull with the lens only (`shots.FAR_LENS_ONLY`), so the camera never backs into hedges or the ground.
- Props in `render/proplib_ep003.py`: `curtains` (anim `close`, `dark`), `siren_pole` (anim `alarm`), `planks`
  (anim `nail`), `hammer`, `teddy_bear` / `teddy` (hand), `newspaper` (hand), `phone_big`; pictures
  `bounce/tools/make_ep003_papers.py`; sounds `audio_tools/ep003_sounds.py` (town siren, phone buzz, curtains, door
  slam, distant screams, moon crack / rumble / blink, eyes opening, deep whoosh). Grade `"flashback_bw"` (1986:
  sepia black and white). Comic sound words: plan beat `"texts": [["w3", "KNOCK KNOCK", 1.2]]`.
- Episode 003 files: `examples/ep003_moon/`; working folder `bounce/clips/ep003_moon/`; deliverables
  `Episode_003/`. Reference measurements: `bounce/REFERENCE_EP003.md`.

## Episode 004 toolkit (superhero comedy-action; reusable)

- Sets: `fry_shop` (SUPER FRIES: counter, fryers, menu, the news TV), `arena` (sand floor 92 x 72, cheering stands
  on all sides, banners, floodlights, the city skyline all round), `field` (open farmland, fence, barn, far city).
- Characters (`outfit.py`): `max`, `max_fry`, `max_hero` (orange, potato emblem, cape), `titan` (tall, cape, gold
  T), heroes `nova` `blink` `bolt` `tick`, firefighters `fire1` `fire2`; capes = spec `"cape": colour`; emblems
  `emblem(letter|bolt|clock|star|ring|potato)`; grandma's face `laser_eyes` (+ glow mask: morph `glow` 1).
- Props (`render/proplib_ep004.py`): potato (+ grow paths: scale keys), party_table, balloons, concrete_wall
  (anim `smash`), fire, smoke, burning_building (anim `clear`), meteor (`tail_only`), laser_beams (path yaw/pitch),
  fryer, fries_box / fries_pile, tv_wall, jumbotron (anim `screen`), judges_table (anim `cards`), signup_desk,
  clipboard, letter, confetti (anim `fall`), streak, aura, tp_ring (anim `pop`), homework_desk, can_fence (anim
  `zap`). Pictures `bounce/tools/make_ep004_papers.py`; sounds `audio_tools/ep004_sounds.py`.
- Plan: beat `"fx": [[ref, kind, {pos, n, area, size, color}]]` (coloured sparkle / dust); poses `superman`,
  `punch`, `reach`, `touch_down`, `laugh` / `laugh2`, `strain`, `power`, `cheer`; make_plan helper `front()`
  (a camera in front of the face: use it for every medium / close reaction, then CPU stills to confirm).
- Original score in code (`audio_tools/ep004_music.py`, plan `"soundtrack": "generated"` + audio/music.wav).
  A signature-track copy needs no render: copy the clip, drop "soundtrack", `story_render.py <copy> --audio-only`,
  swap the sound into out.mp4.
- Lessons: the mixed sound must never be shorter than the picture (fixed in story_render: a 0.011 s shorter mix cut
  4 frames); keeping the pod on between preview and final makes the driver count the preview twice (correct the
  ledger: total = the pod's uptime); bright daytime episodes encode small (78 MB master: no extra phone copy).
- Episode 004 files: `examples/ep004_potato/` (script, voice.json, make_plan.py, PRODUCTION_STATE.md); working
  folder `bounce/clips/ep004_potato/`; deliverables `Episode_004/`.

## Episode 005 toolkit (sci-fi survival thriller; reusable)

- Sets (`render/setlib`): `oxy_city` (futuristic night city: avenue along x, plaza, giant screens on pylons; the city
  itself is `render/oxy_kit.py`), `oxy_roof` (rooftop over it), `oxy_gate` (bunker doorway in a hill, red inside),
  `oxy_tunnel`, `oxy_pipes` (catwalk over a shaft of pipes), `oxy_core` (cavern, giant engine, console spot).
  Looks `city_night`, `city_dark`, `tunnel`, `tunnel_red`, `chamber`, `chamber_on`.
- Lamps: switchable lamps have groups (`lamp_group`: "street", "windows") and inverted emergency lamps
  (`lamp_invert`: ON while the power is off). Plan beat `"lamps": ["street"]` (only those groups start dark),
  `"lights": [[ref, "off"|"on", stagger, order, group]]`. A power cut over many lamps: `0.0, "all"` (a wave over
  ~120 lamps takes over a second and the middle lamp - the tower - comes last).
- Props (`render/proplib_ep005.py`): `oxy_tower` (anim `fans` speed), `city_screen` (images, `pole`, anim `screen`,
  `glow`, `blink` - no blink on big close screens: it strobes), `city_car` (anim `crash`), `grate_shadow` (anim
  `slide`, `bang`), `restart_console` (anim `open`, `press`, `alarm`, `screen`), `power_lever`, `creature` (eye over the
  engine; anim `open`, `look`, `glow_eye`, `shake`, `stir`), `steam`. Pictures `bounce/tools/make_ep005_papers.py`,
  sounds `audio_tools/ep005_sounds.py`, Daniel = `outfit.py` "daniel".
- Plan: shot `"shake": [ref0, ref1, amp %]`, `"handheld": true`; plan `"cut_to_black": <s>` (the final hard cut,
  done in the delivery encode; QC accepts black only from there to the end); plan `"ending_waiver"` (story_check: a
  final question line the user asked for, after a resolved story). Voices: voice.json `"fx": "monster"`, `"gain_db"`;
  character lines are levelled to the narrator automatically.
- Lessons (2026-12-01): prop `yaw` turns the front (+y) by yaw degrees: yaw 90 faces -x, yaw -90 faces +x (a wall
  prop on the +x wall needs 90). A camera placed in the far-side buildings (oxy_city y > 44) renders black: re-check
  stills after EVERY camera change. Fix a few bad shots without a second full render: `remote_gpu/fix_segments.py`
  (GPU, only those segments) + `bounce/tools/splice_segments.py` (same grade + captions, frame-exact splice).
- Pods: when the usual pods have no free GPU, the user allows a new pod on a free machine (2026-12-01: "U can choose
  another one"); created `86qlucscgjz9ba` and `xrfzt5riqh8izi` (RTX PRO 4000 Blackwell, EU-RO-1, $0.57/h, hosts allowed
  in the environment); 2026-12-02 (all five busy, user: "U can create a new pod just do the video"): `zkc11kucowsh1r`
  (same GPU, place and price; host allowed). They are stopped between jobs, never deleted. Live stock:
  `api.runpod.io/v2/catalog/gpus?include=AVAILABILITY&product=POD&count=1&cloud=SECURE`.
- Episode 005 files: `examples/ep005_oxygen/` (script, voice.json, make_plan.py, PRODUCTION_STATE.md); working folder
  `bounce/clips/ep005_oxygen/`; deliverables `Episode_005/`.

## Episode 006 toolkit (mystery-horror with a dog; reusable)

- **Captions `"phrases"`** (user: "avoid showing only one word at a time"): `post.build_caps` splits at punctuation,
  line starts and pauses; lists and lone lead-in words merge ("Dogs, cats, birds", "Suddenly, Lucky jumped"); a
  phrase stays whole up to 6 words / 32 letters (two caption lines), longer ones split in balanced parts that never
  end on a little word. Style `phrase` / `phrase_hl` (Fredoka yellow, thick outline, ~70 % height).
- **Lucky** (`render/proplib_ep006.py`): prop `puppy` (opts `collar`, `coat`) with anims `trot` / `run` [[t0, t1]],
  `tilt` / `look` [[t, deg]], `bark` [t], `growl` / `shiver` / `sit` / `sleep` [[t0, t1]] (sleep: lies down, eyes shut),
  `jump` [[t, height, dur]]; carried: hand item `puppy_held` (+ pose `hold_forward`), the hook's grey dog `pet_held`.
  Also `dog_pack` (n dogs, bouncing; give it a `path`), `rain` (keep every camera OUTSIDE its w x d box), `police_glow`
  (red / blue flashing lights: one outside the window + one inside the room), `cardboard_box`, `black_drip` (anim
  `drip` [t]), hand item `letter_pet`. Dog / drip props animate only in proplib_ep006 (their key names clash).
- Imposter creatures: `outfit.py` `imp_dad`, `imp_neighbor`, `imp_neighbor2`, `imp_teacher`, `imp_officer`,
  `imp_officer2`, `imp_lady` (grey skin, `white_eyes`, long arms, claws). A transformation = the real person `hide`s
  and the imposter `show`s on the same word (+ flash, small dust, `morph` glow on the face first).
- Set `town_edge` (meadow, road into town, fence, YOU ARE NOW LEAVING sign; look `dawn_gold`); looks `rain_dusk`,
  `raid_night` (dark home lit by police lights). Pictures `bounce/tools/make_ep006_papers.py`, sounds
  `audio_tools/ep006_sounds.py` (rain, thunder, bark_0-2, whimper, dog_growl, drip, creature_scream, pack_barks,
  shriek_crowd). Plan `"music_db"` sets this episode's music level (Episode 006: 10.5 dB, "a little louder").
- Lessons (2026-12-02): `police_car` yaw 0 = nose to +x (not +y); place a crowd **in depth** in front of the lens (the
  9:16 frame is narrow: people 12+ studs to the side are out of shot); in a room, two people talking must face each
  other (yaw 80 / -80 with the camera at +y); the renderer's floor pit only opens below -0.25 (a run's bob is -0.2);
  re-check every changed camera on CPU stills (6 rounds here) before the GPU.
- Episode 006 files: `examples/ep006_pets/` (script, voice.json, make_plan.py, PRODUCTION_STATE.md); working folder
  `bounce/clips/ep006_pets/`; deliverables `Episode_006/`.

## Episode 007 toolkit (money comedy, first person; reusable)

- **First person:** the hero narrates his own story (`ALEX (voiceover):` = the narrator voice on and off screen).
- **Punches = money** (`examples/ep007_punch/make_plan.py` helper `punch()`): the attacker's fist (`punch` pose or a
  left-hand dict), the victim knocked back, `money_events` "+$1,000" (green) / "-$1,000" (red), a coin burst, a punch
  sound. Money counters take `"color"` (Alex green, Brad gold; red while dropping / negative); pops take `"color"`;
  `dv: 0` + a pop text = a reminder pop only. **Plain numbers in `money_events` / `coins` / `dollars` times are
  ABSOLUTE seconds** (use "wN" or "bN:x"; make_plan's `beat()` pins them). Hide counters in close-ups.
- Sets `rich_street` (palms, mansions, the see-through LUXURY MOTORS showroom + driveway, look day) and `car_dealer`
  (showroom, turntable at (0, -6)); props `sports_car` (gold roadster, nose +y, driver at local (-1.15, -0.9), seat top
  1.35: actor `seated` "floor" + `raised` 1.35; anim `window` [[t, 0..1]], `wheels` [[t0, t1, turns/s]]; drive it
  with a prop `path` and the driver with `glide` over the same times), `turntable`; phone close-ups = prop
  `phone_big` with a picture (bank screens `p7_bank_*`, bounce/tools/make_ep007_papers.py).
- Characters `alex` (remy, teal hoodie), `brad` (dex, red letterman jacket, gold B + chain), `dealer` (principal).
- **On-screen text is clean** (user 2026-12-03): no red circles, arrows, scribbles or red outlines around text or
  timestamps ("2:00 AM"); the comic text style is now white with a black outline.
- Lessons (2026-12-03): **a rapid punch series**: stage the victim FACING the camera with the attacker at his side
  (the joke is the grin), never a camera behind the attacker (his head hid Alex's face; `check` did not flag it), and
  give pops only to the first punch (`punch(..., pops=(i == 0))`): ten "+/-$1,000" pops pile over the counters; the
  counters ticking are enough. Landing fists are intended contact: beat `"contacts": [["brad", "alex", t0, "end"]]`.
  A tracking camera on the palm side of `rich_street` passes behind trunks: track from the road side. Hero cars need
  a free lane: no parked car on their `path`. Brad's (dex) bangs hide his eyes from above: film him level (z ~5.3)
  and from HIS RIGHT side (the bangs cover the left of his face). Coin `burst` / `spray` from a person flies through
  their face toward the camera: for a reaction, burst from a `pos` just BEHIND the head (away from the camera, e.g.
  y + 3.1, z 4.4, `spread` 2.5) so the face and the counter stay in front. In a two-shot, the near person's counter
  and coin can sit on top of the far person's counter: `hide` the near one for that beat. Repairs above $0.78:
  `FIX_GUARD=<cap> remote_gpu/fix_segments.py ...` only when the user approved the spend.
- Episode 007 files: `examples/ep007_punch/`; working folder `bounce/clips/ep007_punch/`; deliverables `Episode_007/`.

## The free narrator copy: Qwen3-TTS (installed 2026-12-03; STANDBY, only when the user asks)

The user's brief (2026-12-03, "Qwen3-TTS installation & voice migration"): a copy of the DanBloxStory narrator
without paying ElevenLabs every month. **After listening to the A/B test the user chose the real ElevenLabs voice
(2026-12-03: "I want AB_ElevenLabs voice as our narrator")**, so settings `"narrator"` is ElevenLabs again and this
copy is on standby. Use it only when the user asks: settings.json `"narrator": {"provider": "qwen3tts"}` (its settings
live in `"narrator_qwen"`); then every narrator line (`NARRATOR:`, `(voiceover)`, plain narration scripts) is made by
`audio_tools/qwen_narrator.py` (`make_video.py voice` / `produce`). Free, on this computer, no key.

- **What it is:** a Qwen3-TTS voice clone (official API, `Qwen/Qwen3-TTS-12Hz-1.7B-Base`, Apache-2.0 code and
  weights; source = the user's uploaded zip in `third_party/Qwen3-TTS`, see its SOURCE.md) of the ElevenLabs "Roblox"
  narrator, built from that narrator's OWN clean lines of Episodes 005/006 with their exact script words
  (`ref_audio` + `ref_text`). The user's 62 s upload (the clone's source) has music under the voice: kept, not used.
- **Files:** `.venv_qwen_tts/` (separate Python 3.12 + torch 2.8.0 CPU; the project's Python is untouched),
  `models/` (weights, downloaded once), `assets/voices/danbloxstory_narrator/` (reference clips, `voice.json`, cached
  voice prompts): ALL git-ignored, private, never committed (public repo). `assets/voices/README.md` explains them.
  A fresh computer: `python audio_tools/qwen_narrator.py setup` (needs download.pytorch.org,
  download-r2.pytorch.org, huggingface.co, us.aws.cdn.hf.co: allowed in the environment) + the voice folder back
  (or `build-voice` from the Episode 005/006 line caches). `check` = free self-test.
- **Styles** (reference clips of the same voice; the delivery follows the clip): `default` (Episode 005's "In this
  city..." hook, 11.1 s: won the voice test), `story`, `calm`, `action`. settings `"narrator": {"style": ...}`.
- **Quality loop, every line:** made one sentence at a time (8 per batch), speech recognition (faster-whisper
  medium.en) must hear every word (1 slip in 15 words tolerated), pace 3.6-6.9 syllables/s (the ElevenLabs narrator:
  4.1-6.4, mean 5.2), no pause over 0.9 s inside a line; otherwise up to 2 retakes, best take kept, anything still off
  is printed as "CHECK THIS LINE" (listen to it). Trimmed to the speech (stray end blips cut), faded (no clicks),
  levelled to the same loudness, cached in `audio/lines/<hash>.wav` + `.qwen.json` (never made twice). Word times by
  forced alignment (the same aligner as the Fish narrator). Narration files never contain music or effects.
- **Speed:** CPU only here (4 cores, bf16): ~3.3 s of work per second of voice in batches; a 110 s episode's
  narration ~6-8 min + the word check. Free. A GPU is used automatically when present (CUDA build via `setup`); do
  not rent a pod just for the voice.
- **Voice test 2026-12-03** (`Voice_Test/REPORT.md`): 0 word errors; speaker match to the ElevenLabs narrator
  ECAPA 0.88 / WavLM 0.98 (ElevenLabs vs itself 0.91 / 0.99, the old Fish narrator 0.56 / 0.88). Close, not
  identical: the user listens and decides (you cannot hear audio).
- **Standalone narration:** `python audio_tools/qwen_narrator.py narrate script.txt --out <episode folder> --mp3`
  -> `narration.wav` (48 kHz 24-bit mono) + `narration.mp3` + `narration_timing.json` + `narration_report.json`.
- **Back to ElevenLabs** (done 2026-12-03, the user's choice): settings `"narrator": {"provider": "elevenlabs"}`
  (old line caches still match: 106 / 106).
- The narrator is never replaced silently: if Qwen3-TTS fails while it is chosen, stop and tell the user (no
  fallback to Fish or a free voice).

## The narrator: the ElevenLabs clone "Roblox" (every video; the user's choice, confirmed 2026-12-03)

- **Status 2026-12-03: blocked by the plan.** settings `"narrator"` = ElevenLabs (the user's choice after the A/B
  test). The account is on pay-as-you-go (free check, prints no key: GET /v1/user/subscription -> `tier`,
  `can_use_instant_voice_cloning`); the voice "Roblox" is still saved in the account, so it works again the moment
  the user moves to a plan with instant voice cloning (they change the plan themselves; never buy it from here).
  Until then the voice step stops with ElevenLabs' refusal: tell the user, never fall back to Qwen, Fish or a free
  voice. Episode 007 (Fish narrator) gets its ElevenLabs narration once the plan allows it (PRODUCTION_STATE.md).
- **2026-12-03: the clone stopped working**: ElevenLabs answers HTTP 401 `subscription_required` /
  `ivc_not_permitted` ("Instantly cloned voices are not available on your current plan"); the key still reads the
  voice. Nothing was upgraded (the user forbids new subscriptions). The account tier is now "payg" (pay-as-you-go:
  `can_use_instant_voice_cloning` false; free check: GET /v1/user/subscription). The user asked for the clone back
  and changes the plan themselves. The user's Episode 007 brief allows Fish Audio when
  ElevenLabs genuinely fails, so Episode 007 used Fish "roblox rant" via `TSE_NARRATOR=fish` (env override in
  dialogue_voice; settings.json unchanged). Tell the user; the clone needs their ElevenLabs plan back.

The user's narrator for every DanBloxStory video from Episode 005 on (user, 2026-12-01): **their own cloned
ElevenLabs voice "Roblox"**, voice_id **`YI8fMPPBcN5KuatqXMzv`** (category cloned, English). Code
`audio_tools/elevenlabs_tts.py`; settings `"narrator_elevenlabs"` in `settings.py` / `settings.json` (`"provider":
"elevenlabs"`, `"model": "eleven_multilingual_v2"`, `"speed": 0.95`, `"stability": 0.45`, `"similarity_boost": 0.85`,
`"style": 0.0`, `"use_speaker_boost": true`). Episodes 001-004 used Fish Audio "roblox rant" (reference_id
`5355e61fa47849b4bac5a3417837eb58`, settings `"narrator_fish"`, `audio_tools/fish_tts.py`): kept only to re-make
their voices.

- **Who:** the narrator is the character with the `(voiceover)` lines in a dialogue script (all of their lines, so
  they sound the same on and off screen) and any `NARRATOR:` role; a narration-only script is all narrator. The other
  characters keep their own voices (`voice.json`, free Microsoft voices).
- **How it sounds:** the clone's own pitch and speaking style. Speed: ElevenLabs' own speed setting **0.95** (the
  user's long-standing choice, a touch slower; generated that way, never stretched afterwards). `vo_prep` keeps the
  narrator's own pauses and pace (no tightening, no speed-up). The old voice style (1.15x, +2 semitones) is OFF.
- **Sync:** every line is made with `/v1/text-to-speech/{voice_id}/with-timestamps`: ElevenLabs returns the start and
  end of every character, so every word's time is exact (shifted by the silence trimmed off the take). Staging,
  mouths, captions, cuts and effects are built on these timings, so everything follows the voice.
- **Cost (paid credits):** about 1 credit per character (eleven_multilingual_v2; flash / turbo cost half, v3 the
  same). An episode of ~350 words is ~2,000 credits; the account is on the Creator plan (131,000 credits a month,
  2026-12-01). Every line is cached (`audio/lines/<hash>.wav` + `.el.json`), so a line is never paid for twice; a
  script change only pays for the changed lines. Never generate narration the user has not asked for.
- **The key:** `ELEVENLABS_API_KEY` in `keys.env` / `.env` (git-ignored; never in code, logs, commits or the chat).
  In a cloud session it is a network secret for `api.elevenlabs.io`, header `xi-api-key` (saved with the secure
  credential form, 2026-12-01; the proxy adds it, code sends the placeholder `proxy-injected`). It needs the
  permissions **Voices: read** and **Text to speech** (a first key without voices_read answered 401). Free checks:
  `python audio_tools/elevenlabs_tts.py voices | check`.
- **Never on RunPod:** voices are HTTPS requests from this computer; the GPU pod is only for drawing frames.
- The narrator is never replaced by another voice silently: if ElevenLabs fails (key, permission, credits), stop and
  tell the user (no fallback to Fish or a free voice).
- **Old voice style** (`audio_tools/voice_style.py`, settings `voice_style` enabled false): only for re-timing an
  episode that was rendered with it (`restyle`, Death Clock v2). Never on new episodes.

## Signature soundtrack (every video, automatic: a permanent requirement)

The user's official signature background track is **v2: `assets/music/DanBloxStory_background_v2.mp3`** (user,
2026-12-01: "a longer and improved version"; the original MP3 kept byte for byte: 74.4 s, 44.1 kHz stereo, 320 kbps,
150 bpm, sha256 30c7ef37e0be2af9...). It is the music of EVERY video, every genre, permanently. Do not ask about
music, do not generate mood music for new episodes, do not swap it for another track unless the user asks. Never
change its speed or pitch (it is only resampled to 48 kHz, which changes neither). Code:
`audio_tools/signature_music.py`; settings `"signature_music"` in `settings.py` / `settings.json` (`file` v2,
`db_under_voice` **12**, `duck_db` 4, `fade_out` 3.0). The old 10 s track (`DanBloxStory_background.wav`, v1) stays
in the assets only for re-timing older episodes.

- **Rights (user, 2026-12-01: "verify that the soundtrack is suitable for commercial use before publishing"):** the
  file's own tags say nothing about rights (only that FFmpeg converted it from an MP4). Only the user can confirm the
  licence (made by them, bought, a royalty-free licence, or a music generator whose plan allows commercial use).
  Production uses v2 automatically; every episode report says whether the rights are confirmed, and nothing is
  published before they are. When the user confirms, write it here (who / where from / licence).
- **How it plays:** v2 has 0.85 s of digital silence before the music (skipped: the bed starts on the first note)
  and stops without an ending (the 3 s fade covers that). A long track (over 30 s) plays straight through from the
  first note; near its end it jumps back ONCE by whole bars to the earliest point where the music matches
  (v2: at 73.1 s back to 10.1 s, a cleaner join than the track's own sample steps) and plays on; a 90-137 s episode
  has one jump, 3:00 has two. Short tracks (v1) keep the old frequent bar jumps. Analysis cached in
  `assets/music/DanBloxStory_background_v2.loop.json`; each jump crossfaded with the track's own continuation, from
  the first frame to the final frame, ending in a natural 3 s fade on the last frame.
- **The mix (`mix.py`, automatic in `final` / `post` / `produce` / `restyle` / voice export):** **12 dB under the
  voice** (user, 2026-12-01: 18 -> 15 dB "more noticeable without overpowering the narrator", then 15 -> 12 dB after the
  cloned-voice sample ("a little bit louder") and the Episode 005 brief ("about 3 dB higher than our previous
  background level"), from Episode 005 on; nothing re-made for it), dipped
  4 dB more whenever anyone speaks (starts just before the words, holds through the gaps between words, comes back
  up gently); narration (speed, pitch), dialogue, sound effects and ambience untouched; same master (-14 LUFS, true
  peak under -1 dB, no clipping). Measured on Episode 004 at 15 dB: music bed -35.6 dB (was -38.6), voice -16.6 dB; 12 dB is ~-32.6 dB.
- **Older episodes** (`death_clock`, `death_clock_v2`) were made before it: their plans say
  `"soundtrack": "generated"` and keep their own music. Only if the user asks for different music on one video:
  plan `"soundtrack": "assets/music/<file>"` (looped the same way).

## Voice replacement (only when the user wants their own voice changer)

The user changes voices with their own voice changer. They get ONE file and send ONE file back.

1. **Export** (made automatically at the end of `produce`; else `python make_video.py voices <name> export`, ~15 s,
   no render, no GPU). Send `bounce/clips/<name>/voice_export/voices_only.wav` only when the user asks for it: every
   narration and dialogue line, no music, no effects, no ambience, original timestamps, pauses and silences, exactly
   the video's length, original speed (48 kHz 24-bit PCM). Do NOT send per-character or per-line files unless asked
   (`export --split`). Music, effects, ambience (`voice_export/stems/`) and `voice_timing.json` stay here.
2. **Wait** for their changed file. Never start the Runpod pod for this: it is audio only.
3. **Replace:** put the file(s) in a folder (e.g. `bounce/clips/<name>/voice_in/`), then
   `python make_video.py voices <name> replace bounce/clips/<name>/voice_in`. It finds every line and word in the new
   voice (forced alignment + speech envelope), corrects latency and speed drift, stretches only where needed (pitch
   kept), level-matches each line, builds a new voice track from silence (no old voice left), mixes back the
   episode's music, sound effects and ambience, swaps the audio of `out.mp4` without re-encoding the picture ->
   `out_new_voices.mp4`, then checks duration, picture unchanged, loudness, peaks, clipping and runs the delivery QC.
4. **Report** to the user: the new file, every line's timing (start/end/worst word off, in ms), the QC result.
   Lines listed under "NEEDS LIP-SYNC / CAPTION WORK" are more than one frame off: tell the user which sections
   (frames) and ask before any re-render of only those scenes. Remind them you cannot hear audio: they listen.

## Map

| path | what |
|---|---|
| `make_video.py` | the one command |
| `setup_check.py` | checks and installs everything |
| `settings.json` / `keys.env` | the user's choices (voice etc.) / their private keys (never print these) |
| `audio_tools/make_voice.py` | voices: edge (free, default), kokoro (free, offline), elevenlabs (key) |
| `audio_tools/qwen_narrator.py` | the free Qwen3-TTS copy of the narrator (standby since the user chose ElevenLabs, 2026-12-03) |
| `audio_tools/qwen_narrator_worker.py` | runs the model inside `.venv_qwen_tts` (started by qwen_narrator.py) |
| `third_party/Qwen3-TTS/` | the official Qwen3-TTS source (the user's upload; SOURCE.md: origin, licences) |
| `assets/voices/` | narrator reference voices (PRIVATE, git-ignored; README.md only) |
| `Voice_Test/` | the 2026-12-03 voice test: REPORT.md (committed) + audio (git-ignored) |
| `audio_tools/elevenlabs_tts.py` | the narrator: the ElevenLabs clone "Roblox" (needs a plan with instant voice cloning) |
| `audio_tools/fish_tts.py` | the earlier narrator (Episodes 001-004): Fish Audio "roblox rant" |
| `audio_tools/voice_style.py` | the old voice style (1.15x, +2 semitones, OFF): previews, restyle of a rendered episode |
| `audio_tools/voice_tools.py` | voice export (voices_only.wav + timing) and voice replacement (align, remix, swap audio) |
| `new_character.py`, `CHARACTERS.md` | making characters |
| `bounce/STORY_PIPELINE.md` | all staging rules, sets, verbs, props, checks |
| `bounce/tools/plan_story.py` | plan.json format (docstring) -> animated segments |
| `bounce/render/`, `bounce/render/setlib/` | sets (built-in and saved) |
| `examples/demo/` | the smallest complete example (script.txt + plan.json) |
| `assets/` | characters, set models, sounds, textures, fonts, `music/` (the signature soundtrack) |
| `audio_tools/signature_music.py` | the signature soundtrack: seamless beat-aligned loop to the video's length, fade out |
| `remote_gpu/` | drawing frames on a rented GPU server (RunPod) over SSH: client, server setup, GPU check |
