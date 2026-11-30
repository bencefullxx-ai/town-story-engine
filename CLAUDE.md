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
python make_video.py voice <name> --target <sec>     narration (free voice by default) + word timings
python make_video.py check <name>                    finds staging problems: fix every one
python make_video.py preview <name>                  quick low-res render + contact sheets to look at
python make_video.py final <name>                    full 1080x1920 -> bounce/clips/<name>/out.mp4
python make_video.py produce <name>                  everything after script+plan: checks, voices, GPU render, QC, backup, pod off,
                                                     voice export
python make_video.py restyle <name> [--signature]    house voice style on an episode rendered before it: video retimed, no render
                                                     (--signature: with the signature soundtrack -> <name>_final_signature.mp4)
python make_video.py voices <name> export            voice_export/voices_only.wav (ALL voices, nothing else) + timing data
python make_video.py voices <name> replace <folder>  the user's changed voices_only back in -> out_new_voices.mp4 (no render)
python make_video.py voices <name> selftest          proves the replacement on fake changed voices (exact timing)
python make_video.py qc <name>                       quality control of the finished MP4 (>= 61 s, format, frames, audio, story)
python new_character.py ...                          make a character (see CHARACTERS.md)
python make_video.py gpu keygen|connect|setup|check|status   GPU server over SSH (remote_gpu/README.md)
python make_video.py final <name> --gpu              draw the frames on the GPU server
python make_video.py pod status|gpu|setup|check|test|render|watch|fetch   Runpod pod over HTTPS only (API key: network secret / keys.env, never in files)
```

## Rules for every video (the house style)

Full rules: **bounce/STORY_PIPELINE.md**. Read it before staging a video. The main ones:

- **Length and ending:** at least 61 s (65-90 s target) of real story, and always a complete standalone ending:
  never "to be continued". `story_check.py` / `qc.py` enforce it.
- **Dialogue:** characters talk to each other in their own voices (`NAME [emotion]: line` scripts); narration only
  where it helps.
- **Hook:** the rule is visible and something big moves in the first second.
- **Places:** every line plays in the place it names; backgrounds have extras (`life`); no shot over 3 s.
- **The picture shows what the line says:** every object, place and action a line names is on screen. `check`
  enforces it.
- **No overlaps, no back-of-head shots, nothing blocked or tiny.** `check` reports all of it.
- If the user gives their own script, use it word for word unless they ask for changes.
- **Signature soundtrack:** every video has the user's background track `assets/music/DanBloxStory_background.wav`
  (see below). Automatic, never ask about music.
- You cannot hear the audio. Say so, and ask the user to listen to the voice and music.

## Voice style (the default voice, every episode)

The user chose (2026-11-30, from previews A/B/C) **preview B: every voice 1.15x faster and 2 semitones higher**,
formants kept (higher but the same person, no chipmunk), clarity EQ, de-essing, light compression, loudness
normalised. Saved in `settings.py` defaults and `settings.json` `"voice_style": {"enabled": true, "speed": 1.15,
"semitones": 2.0}`; code in `audio_tools/voice_style.py` (FFmpeg rubberband, CPU only, never the GPU).

- **New episodes:** nothing to do. `make_video.py voice` (and `produce`) applies the style right after the voices are
  made, BEFORE staging: `audio/vo.wav` and `timings.json` are the styled ones (originals kept as
  `audio/vo_unstyled.wav`, `timings_unstyled.json`), so the animation, mouths, captions and effects are built on
  the faster voice at normal 24 fps. The length check (>= 61 s) uses the styled length: write enough story.
- **An episode rendered before the style** (Death Clock v2): `python make_video.py restyle <name>`: styled voice,
  the existing video retimed by the same factor (every frame kept, picture not re-encoded, so mouths, captions and
  cuts stay on the words; 24 -> 27.6 fps), effects and ambience moved to t / 1.15, music stretched (pitch kept),
  remixed with ducking under the dialogue, then checked (every frame identical, every line and word in sync, no
  missing line, clipping, QC with `--timescale`) -> `bounce/clips/<name>/<name>_final.mp4`. No render, no Runpod.
- To try another style: `python audio_tools/voice_style.py preview <name> A=1.10,1 B=1.15,2 C=1.20,3` (short
  excerpts to compare); change `voice_style` only when the user approves one.

## Signature soundtrack (every video, automatic: a permanent requirement)

The user's signature background track **`assets/music/DanBloxStory_background.wav`** (2026-11-30) is the music of
EVERY video. Do not ask about music, do not generate mood music for new episodes, do not swap it for another track
unless the user asks. Code: `audio_tools/signature_music.py`; settings `"signature_music"` in `settings.py` /
`settings.json` (`db_under_voice` 18, `duck_db` 4, `fade_out` 3.0).

- **How it plays:** the track is 10 s of music, then a closing hit and silence. Only the music part is used: from
  its start, then looped seamlessly by jumping back by whole bars at beat-aligned points where the music matches
  (found once, cached in `assets/music/DanBloxStory_background.loop.json`), each jump crossfaded with the track's own
  continuation, from the first frame to the final frame, ending in a natural 3 s fade on the last frame.
- **The mix (`mix.py`, automatic in `final` / `post` / `produce` / `restyle` / voice export):** 18 dB under the
  voice, dipped only 4 dB more whenever anyone speaks (the user wants to hear the music under the
  dialogue too) (starts just before the words, holds through the gaps between
  words, comes back up gently), dialogue, narration, sound effects and ambience untouched, same master
  (-14 LUFS, true peak under -1 dB).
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
| `audio_tools/voice_style.py` | the house voice style (1.15x, +2 semitones): new voices, previews, restyle of a rendered episode |
| `audio_tools/voice_tools.py` | voice export (voices_only.wav + timing) and voice replacement (align, remix, swap audio) |
| `new_character.py`, `CHARACTERS.md` | making characters |
| `bounce/STORY_PIPELINE.md` | all staging rules, sets, verbs, props, checks |
| `bounce/tools/plan_story.py` | plan.json format (docstring) -> animated segments |
| `bounce/render/`, `bounce/render/setlib/` | sets (built-in and saved) |
| `examples/demo/` | the smallest complete example (script.txt + plan.json) |
| `assets/` | characters, set models, sounds, textures, fonts, `music/` (the signature soundtrack) |
| `audio_tools/signature_music.py` | the signature soundtrack: seamless beat-aligned loop to the video's length, fade out |
| `remote_gpu/` | drawing frames on a rented GPU server (RunPod) over SSH: client, server setup, GPU check |
