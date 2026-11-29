# The Death Clock, part 1

A 40-second "In this town..." Short: everyone has a glowing death timer over their head, and his starts counting
up. It uses the Death Clock kit (floating timers, alley set, scene-locked voice, suspense sound, end card), which
is described in `bounce/STORY_PIPELINE.md`.

| file | what |
|---|---|
| `script.txt` | the narration, word for word |
| `voice.json` | the narrator: Microsoft Andrew (multilingual), a little slower and lower |
| `plan.json` | the full staging (written by `make_plan.py`; edit the script, then re-run it) |
| `make_plan.py` | computes facing angles and timer numbers from the word timings, writes `plan.json` |

Rebuild it from scratch (each step is one command):

```
python make_video.py new death_clock --script examples/death_clock/script.txt
cp examples/death_clock/voice.json examples/death_clock/plan.json bounce/clips/death_clock/
python audio_tools/make_voice.py bounce/clips/death_clock
python bounce/tools/vo_prep.py bounce/clips/death_clock bounce/clips/death_clock/script.txt 60 0.7
python bounce/tools/vo_place.py bounce/clips/death_clock          # phrases onto the scene timeline
python examples/death_clock/make_plan.py                          # timer keys use the placed timings
python audio_tools/suspense_audio.py sfx                          # once: tick, tock, heartbeat, boom
python audio_tools/suspense_audio.py music bounce/clips/death_clock
python make_video.py check death_clock                            # 0 problems
python bounce/tools/story_render.py bounce/clips/death_clock --res 1080x1920 --samples 10 --quality preview --jobs 2
```

Do not run `make_video.py voice` on this clip: it re-times the narration and undoes `vo_place`.
