---
name: make-town-video
description: Make a finished vertical "In this town..." Roblox-style story Short from an idea or a script, start to finish (script, characters, staging, voice, checks, render). Use when the user says "make a video", gives an "in this town / in this world" idea, pastes a script, or says "render it". Talks to the user like a beginner and does all the commands for them.
---

# Make a town story video

The user talks; you do the work. Keep them posted in short, friendly lines ("Writing the script...", "Now drawing
the video, this part takes a while"). Never show them JSON or code unless they ask.

## 0. Ready?

If `settings.json` is missing or a command says something isn't installed, use the `setup` skill first.

## 1. The story

- **They pasted a script:** use it word for word. Only change it if they ask. If a line names something the engine
  can't show (see step 3), tell them which line and suggest a small rewording.
- **They gave an idea:** write the script with the `town-story-scripts` skill. Show them the script (just the text,
  plus the title) and ask "Want me to make this, or change anything?" Wait for a yes.
- **They have nothing:** use `town-story-scripts` to pitch 3 ideas and let them pick.
- **Length: at least 61 s, aim for 65-90 s, always a complete standalone story** (town-story-scripts rule 0).
  Dialogue scripts (`NAME [emotion]: line`, one character per voice) are the default format.
- Pick a short folder name: lowercase, underscores (`nose_grows`).

## 2. Start it

```
python make_video.py new <name> --text "<the whole script>"
python make_video.py cast
```

That makes `bounce/clips/<name>/` with `script.txt` and a starter `plan.json` (one beat per sentence).
Look at `assets/cast_lineup.jpg` to choose who plays whom. Ask the user only if they care ("Want to pick the
characters, or should I?"). Need someone who doesn't exist (a coach, a robot kid)? Use the `new-character` skill.

## 3. Stage it: write plan.json

Before the first video in a session, read:
1. `bounce/STORY_PIPELINE.md` (all rules: hooks, sets, props, verbs, checks): the whole file.
2. The docstring at the top of `bounce/tools/plan_story.py` (the plan.json format and every verb).
3. `examples/demo/plan.json` (a small working example).

Then fill in every beat:
- `"cast"`: role -> character name (`{"leo": "red", "mia": "mia"}`).
- Each beat: `"set"` (the place the line names: school_front, school_hall, cafeteria, bedroom, driveway, park,
  playground, dining_room, doctor_office, north_pole, baseplate, ...), `"place"` (where everyone stands:
  `[x, y, yaw]`, yaw 0 faces the camera), `"do"` (actions on words: `"at": "w3"` = the 4th word of that beat).
- **Beat 1 is the hook:** the rule happening with big motion from the first frame (run, fall, crash, crowd...).
- Every object, place and action a line names must be on screen (props, `hold`, verbs). See STORY_PIPELINE.
- Shots are automatic. Add `"shots"` only to fix a problem. Sizes are `wide`, `medium`, `close`, `xclose`.
- Busy places get extras automatically; `"life": [walkers, groups]` changes it (`[0, 0]` = nobody).
- If no set fits a place in the script, you can build one (STORY_PIPELINE "Making and keeping new sets"), or pick
  the closest set. Tell the user which.
- **Dialogue scenes** (STORY_PIPELINE "Production v4"): group the lines of one scene into one beat. Stage people
  side by side, *cheated* to the camera (turned ~45 % toward their partner, never fully face to face: a Roblox
  profile reads as the back of a head). Leave `"shots"` out and the conversation coverage (over-the-shoulder,
  singles, reactions) and the acting (mouths, blinks, listeners looking at the speaker, gestures) are automatic.
  `"seated": {"mom": "chair2"}` keeps someone sitting across cuts. Give the lighting a story: `look` gloom /
  alley / room_night for tense or sad scenes, room_warm / day for warm endings; plan `"grade": "cinematic"`.
- Plan-level: `"tail": 1.8` (closing image after the last line), `"ambience": true`, `"structure"` (beat indices of
  hook / conflict / revelation / twist / resolution / ending), `"music"` sections with moods (tension, warm, sad,
  reveal, resolve, alley, home...) and `"ending": "fade"`. **Never an `end_card` with "to be continued".**
- A generator script like `examples/death_clock_v2/make_plan.py` (times from timings.json) is the easiest way
  to stage a long dialogue story.

## 4. Voice

```
python make_video.py voice <name> --target <seconds>
```

**Dialogue scripts** get one voice per character from the clip's `voice.json` (see town-story-scripts rule 0):
word timings come straight from the voices, so captions and mouths are exact. The video's length is the real
audio length (+ the plan's tail): it must be at least 61 s.

The narrator is always the Fish Audio voice "roblox rant" (settings.json "narrator", Fish speed 0.95, even pace):
the `(voiceover)` character's lines in a dialogue script, or the whole narration. Other characters keep their own
voices from voice.json. Needs the Fish key (FISH_AUDIO_API_KEY in .env, or the cloud's secure credential): if it is
missing, ask the user for it, never in the chat. No old voice style (1.15x / +2 semitones) on new videos. Plan enough
story: the video must be >= 61 s.
`--target` is the length they wanted. If the user recorded their own voice, put it at
`bounce/clips/<name>/audio/vo_raw.mp3` first; it always wins. `--redo` makes a fresh voice after a script change.

## 5. Check and fix (repeat until 0 problems)

```
python make_video.py check <name>
```

Fix **every** problem it lists in plan.json, then run it again. What the tags mean and how to fix each is in
STORY_PIPELINE section 5 (PICTURE, BACK, BLOCK, INSIDE, EDGE, TINY, CLIP, HOOK). Typical fixes: turn people to face
the camera, move them apart, give a shot a different `az` or size, fewer extras (`life`).

## 6. Preview and look

Tell the user: "Making a quick preview so I can check how it looks (a minute or two)."

```
python make_video.py preview <name>
```

Then **look at the contact sheets yourself**: `bounce/clips/<name>/sheet_01.jpg`, `sheet_02.jpg`, ... (one row = a
few seconds). Check: the right place for each line, faces visible, nobody tiny or cut off, no camera inside a wall,
the hook moves. Fix what's wrong in plan.json, then check + preview again. One or two rounds is normal.

You can offer the preview to the user too: `bounce/clips/<name>/out.mp4` (small, quick quality).

## 7. Final on the GPU (preferred): one command

If settings.json has `"runpod": {"pod_id": ...}` (the user's Runpod GPU, see remote_gpu/README.md):

```
python make_video.py produce <name>
```

It runs: story check -> voices (if the script changed) -> real-length check (>= 61 s) -> staging check (0
problems) -> music -> starts the pod (only now) -> uploads, renders on the GPU (EEVEE, Cycles fallback) ->
downloads and verifies the MP4 -> **QC** (`bounce/tools/qc.py`: >= 61 s, 1080x1920, H.264/AAC, every frame, no
black frames, loudness, captions, story rules, contact sheets) -> backs up the project files (git push) ->
**stops the pod** and logs GPU time and cost in `production.json`. Look at `qc_sheet_*.jpg` yourself before
delivering. If QC fails, fix the plan and run `produce` again: unchanged scenes are reused while the pod is on.
Never create, move or terminate pods without the user's permission (a busy GPU: wait and retry).

## 7b. Final on this computer

Tell the user: "Now drawing the full-quality video. This is the slow part: roughly 5-30 minutes depending on the
length and your computer. I'll tell you when it's done."

```
python make_video.py final <name>
```

Run it in the background if you can. If the computer struggles, set `"render_jobs": 1` in settings.json.

## 8. Done!

- Tell them the file: `bounce/clips/<name>/out.mp4` (1080x1920, ready for YouTube Shorts / TikTok). Open the
  folder for them if you can. Give the real duration (QC), the GPU time and cost (production.json), and confirm
  the backup and that the pod is stopped.
- Say what you checked (the pictures) and what you could not (you can't hear it): ask them to listen to the voice.
- **Music:** every video automatically has the user's signature soundtrack
  (`assets/music/DanBloxStory_background.wav`), looped seamlessly to the last frame, quieter than the voice, dipped
  under dialogue, fading out at the end. Never ask about music and never generate other music, unless they ask for a
  different track for one video (then plan.json `"soundtrack": "assets/music/<their file>"`).
- Want changes? Small sound/caption changes: `post`. Picture changes: edit plan.json, `check`, then `final` again.
- **Their own voice changer (only if they want it):** `produce` already made `bounce/clips/<name>/voice_export/voices_only.wav`
  (all the voices, nothing else, same length and pauses as the video). Send them that ONE file. When they send the
  changed file back, save it in `bounce/clips/<name>/voice_in/` and run
  `python make_video.py voices <name> replace bounce/clips/<name>/voice_in` (a minute, no render, no GPU). Give them
  `out_new_voices.mp4`, say how well every line lines up, and list any section it says needs lip-sync work (ask
  before re-rendering just those scenes). You can't hear it: ask them to listen.
