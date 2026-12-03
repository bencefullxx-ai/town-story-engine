# DanBloxStory narrator: Qwen3-TTS install and voice migration

Date: 2026-12-03. Goal: keep the familiar DanBloxStory narrator (the ElevenLabs clone "Roblox") without paying ElevenLabs every month.

**Short answer.**
- Qwen3-TTS is installed from your uploaded zip, in its own separate environment, and it runs on this computer for free.
- It clones the narrator from the narrator's own clean ElevenLabs lines.
- Every new episode now uses it automatically.
- In the tests it said every word correctly. It scores close to the original voice on two voice-matching models, but not identical. **Your ears decide.**
- I cannot hear audio. Please listen to `AB_ElevenLabs_vs_Qwen.mp3` and the test takes.

---

## 1. Installed environment

| what | where / version |
|---|---|
| Qwen3-TTS source | `third_party/Qwen3-TTS`: your uploaded `Qwen3-TTS-main.zip` (sha256 `3fb57544…5c1a`, commit `022e286b`), unchanged. See `SOURCE.md`. |
| separate Python | `.venv_qwen_tts/`: Python 3.12.3. The project's own Python 3.13 is untouched. |
| packages | `qwen-tts` 0.1.1 (from the zip), `torch` / `torchaudio` 2.8.0 (CPU build), `transformers` 4.57.3 and `accelerate` 1.12.0 (pinned by Qwen), `librosa`, `soundfile`, `onnxruntime`. `speechbrain` is only used for the voice comparison. |
| size on disk | environment 1.6 GB, models 6.7 GB (1.7B + 0.6B), comparison model 0.4 GB. All git-ignored. |
| this computer | 4 CPU cores (Intel Xeon with AMX bf16), 15 GB RAM, **no GPU**. CUDA is not available, so FlashAttention 2 does not apply (it needs a GPU). The model runs in bfloat16 on the CPU. |
| install again | `python audio_tools/qwen_narrator.py setup` (on a computer with an NVIDIA GPU it installs the CUDA build instead). Then `... check`. |
| websites allowed (with your approval) | `download.pytorch.org`, `download-r2.pytorch.org` (the small CPU build of PyTorch), `us.aws.cdn.hf.co` (the model files). Hugging Face was already allowed. |

## 2. Model information

- **Used:** `Qwen/Qwen3-TTS-12Hz-1.7B-Base`, revision `fd4b254389`.
  - The Base model is the one for voice cloning (`ref_audio` + `ref_text`).
  - Its speech tokenizer (`Qwen3-TTS-Tokenizer-12Hz`) is bundled with it.
  - Output: 24 kHz. The tool converts it to 48 kHz.
- **Also tested:** `Qwen/Qwen3-TTS-12Hz-0.6B-Base`, revision `5d83992436`.
  - It was no faster on this CPU (8.2-8.7 s of work per second of voice, versus 7.3 for 1.7B).
  - It made 2 word slips in 214 words (1.7B: 0).
  - So 1.7B is the one used. The 0.6B model stays on disk; delete `models/Qwen3-TTS-12Hz-0.6B-Base` to free 2.4 GB.
- **Licences:** the code is Apache-2.0. The weights are Apache-2.0, checked separately on each model card. Commercial use is allowed.
- **Rights in the voice itself:** that is a separate question. Cloning is fine for a voice you have the right to use (the channel's own narrator).
  - The reference clips are ElevenLabs output from your account.
  - Please check that ElevenLabs' terms allow reusing that output as a reference for another voice tool. I can't confirm that for you.
  - The cleanest base would be a clean recording of the original voice (see "What I'd still like from you").

## 3. The voice-cloning script

`audio_tools/qwen_narrator.py` (you never need to run it by hand: `make_video.py voice` uses it). It uses the official API only:

1. `Qwen3TTSModel.from_pretrained` loads the model.
2. `create_voice_clone_prompt(ref_audio, ref_text)` makes the voice prompt. It is cached, so it is made only once.
3. `generate_voice_clone(text, language, voice_clone_prompt)` speaks each line, with the README's own generation settings (sampling on, temperature 0.9, top-k 50, repetition penalty 1.05).

The model runs in `audio_tools/qwen_narrator_worker.py` inside the separate environment. Commands:

```
python audio_tools/qwen_narrator.py check          free self-test (environment, model, voice, word checker)
python audio_tools/qwen_narrator.py narrate script.txt --out <folder> --mp3 [--style S] [--language English]
python audio_tools/qwen_narrator.py say "one line" out.wav
python audio_tools/qwen_narrator.py test --out <folder>      the Alex test text, 3 takes
python audio_tools/qwen_narrator.py build-voice [--style NAME --wav clean.wav --text "its exact words"]
```

**What happens to every line:**
- **Made:** one sentence at a time, 8 per batch.
- **Checked:**
  - speech recognition (faster-whisper medium.en) must hear every word (1 slip in 15 words tolerated, for the recogniser's own mistakes);
  - pace must be 3.6-6.9 syllables/s (your ElevenLabs narrator: 4.1-6.4, average 5.2);
  - no pause inside a line may be longer than 0.9 s.
- **Retaken** up to 2 times if it fails. The best take is kept, and anything still off is reported as "CHECK THIS LINE".
- **Finished:**
  - trimmed to the speech, with stray end blips cut;
  - faded in and out, so there are no clicks;
  - levelled so every line has the same loudness;
  - cached, so a line is never made twice.

**Output:** `narration.wav` (48 kHz, 24-bit, mono) and, optionally, `narration.mp3`, plus `narration_timing.json` (every sentence and word) and `narration_report.json`. It never contains music or sound effects.

## 4. The reference voice (config)

`assets/voices/danbloxstory_narrator/` is **private**: git-ignored, never committed, because this repository is public. `assets/voices/README.md` explains each file.

- **What I found:**
  - Your ElevenLabs narration from Episodes 005 and 006 is still saved here: 106 clean lines, with their exact script words.
  - Your 62 s `DanBloxStory_voice_sample.mp3` is the recording the ElevenLabs clone was made from. It has **background music under the voice** (steady musical notes between the words; checked on a spectrogram), so a clone from it would carry the music.
  - So the reference is made from the clean ElevenLabs lines. The sample is kept, unchanged and unused.
- **`voice.json`:** four styles. Each is a reference clip, its exact words and where it came from. Same voice, different delivery:

  | style | reference | used for |
  |---|---|---|
  | **default** | Episode 005 lines 0-2, 11.1 s: "In this city, if the oxygen machine ever stops, everyone has exactly ten minutes to live. That's why nobody is ever allowed to turn it off. But last night, at two thirteen in the morning, the entire city went dark." | every episode (it won the comparison below) |
  | story | Episode 006 lines 4-6 | |
  | calm | Episode 006 lines 7-10 | |
  | action | Episode 005 lines 3-8 | |

- **To change it:** set `"narrator": {"style": "story"}` in `settings.json`, or pass `--style` to `narrate`.

## 5 & 6. Test files (WAV + MP3)

All in `Voice_Test/`. The audio is git-ignored and sent to you in the chat.

| file | what |
|---|---|
| `Qwen_test_take1/2/3.wav` + `.mp3` | your test text, 3 separate takes |
| `AB_ElevenLabs_vs_Qwen.wav` + `.mp3` | 8 pairs: A = the original ElevenLabs line, then B = the same line in the Qwen voice. The order is listed in `AB_ElevenLabs_vs_Qwen.txt`. |
| `narration_demo/narration.wav` + `.mp3` | the test text through the full narration system: 3 sentences made separately, checked and joined (0.30 s gaps, -15.9 LUFS) |
| `elevenlabs_original/`, `qwen_same_lines/` | the 8 compared lines as separate files |

## 7. DanBloxStory integration

- **Settings:** `settings.json` / `settings.py` now have `"narrator": {"provider": "qwen3tts"}`.
  - The ElevenLabs settings are kept as `"narrator_elevenlabs"`, and the old ElevenLabs line caches still match, so switching back is one setting.
- **Dialogue scripts** (every episode since 005): `make_video.py voice <name>` / `produce`. Lines marked `NARRATOR:` or `(voiceover)` get this voice, all made in one batch. The characters keep their own Microsoft voices.
  - Tested on a small clip: 3 narrator lines plus Brad. All passed, and 44/44 words were timed.
- **Plain narration scripts:** they go through the same tool, then into the existing `vo_prep` timing step. Tested: 38/38 words timed.
- **Layers stay separate:**
  - narration = `audio/vo.wav` (voices only);
  - the signature soundtrack `DanBloxStory_background_v2.mp3`, the sound effects and the ambience stay their own stems, mixed later by `mix.py`, unchanged.
  - The narration tool never mixes in music.

## 8. Instructions for future episodes

Give Claude a new story script. Claude stages it, then runs `python make_video.py voice <episode>` (or `produce`), and the narrator is made automatically in the familiar voice. Nothing to pay, no key.

- Listen to any line the report lists under "CHECK THIS LINE".
- To change one line, edit the script and run `voice` again. Only the changed lines are made again.
- A narration file on its own: `python audio_tools/qwen_narrator.py narrate examples/<episode>/script.txt --out examples/<episode>/narration --mp3`
- **On a new computer:**
  1. Run `python audio_tools/qwen_narrator.py setup`.
  2. Put the `assets/voices/danbloxstory_narrator/` folder back. Keep a private copy of it, because it is not in git.
  3. Run `python audio_tools/qwen_narrator.py check`.

## 9. GPU and cost report

| item | cost |
|---|---|
| RunPod GPU | **$0.00**: not used. The voice runs on this computer's CPU. Renting a pod just for the voice is not worth it: model download + setup is ~5 min of paid time for a ~6-minute CPU job. |
| ElevenLabs | **0 credits**: no ElevenLabs calls in this task |
| Hugging Face / PyTorch downloads | free |
| subscriptions / purchases | none |
| **total** | **$0.00** |

**Speed on this CPU:**
- about 7 s of work per second of voice for one line;
- about 3.3 s per second when 8 lines are made together (the tool batches).
- A typical 110 s narration takes about 6-8 minutes, plus about a minute for the word check.
- A computer with an NVIDIA GPU is used automatically and is much faster. That path is untested here (there is no GPU on this computer).

## 10. Voice comparison report

**How it was measured.**
- The test lines are 8 ElevenLabs lines that were **not** used as the reference. Qwen spoke the same 8 lines, plus your test text 3 times.
- Voice match was measured with two independent speaker-recognition models that run locally: WavLM-base-plus-sv and SpeechBrain ECAPA-TDNN. ECAPA is the stricter one.
- Score = cosine similarity (1.0 = identical).
- Scripts: `Voice_Test/tools/`. Raw numbers: `voice_compare_results.json`.

| compared with the ElevenLabs narrator | ECAPA | WavLM |
|---|---|---|
| ElevenLabs vs itself (other lines): the ceiling | 0.913 | 0.986 |
| your 62 s source sample (with music) | 0.847 | 0.986 |
| **Qwen3-TTS, 8 held-out lines** (lowest line) | **0.872** (0.844) | **0.979** (0.965) |
| Qwen3-TTS vs the *same* line by ElevenLabs | 0.840 (0.822) | 0.976 |
| Qwen3-TTS, your test text, 3 takes | 0.799 / 0.894 / 0.895 | 0.967 / 0.985 / 0.981 |
| Fish Audio "roblox rant" (the Episode 007 narrator) | 0.558 | 0.882 |
| Microsoft voices (Brad, the dealer) | 0.035 | 0.245 |

**What that means.**
- The Qwen voice is far closer to your ElevenLabs narrator than the Fish voice is.
- It scores about as close as your own source recording does.
- It is still a little below ElevenLabs compared with itself. So: very close, not identical.

| check | result |
|---|---|
| Pronunciation | Speech recognition heard every word. 0 errors in your 3 test takes. On the held-out set: 0 in 214 words (seed 1) and 1 in 214 (seed 2: "costs" heard as "cost"). |
| Speed | Qwen averages 6.1 syllables/s on the 8 lines, against ElevenLabs' 5.6. About 8% quicker: livelier, still inside the range your narrator used (4.1-6.4). Lines faster than 6.9 are made again automatically. The test takes: 5.2-6.3. |
| Pauses | The longest pause inside a line was 0.48 s in the test takes and 0.70 s on the held-out set. Gaps between sentences are an even 0.30 s. |
| Joins | No clicks: the line edges fade to silence. No level jumps: all 3 sentences measured -14.8 dB in the demo. |
| Pitch / emotion | The automatic pitch tracker jumped octaves on this bright voice (per-line medians from 141 to 378 Hz for *both* voices), so I don't use pitch numbers as evidence. Emotion and naturalness need your ears. |

**Which reference won.**

| tested | result |
|---|---|
| 5 reference clips, 2 seeds each for the best ones | the Episode 005 opening was the closest and steadiest (ECAPA 0.881 and 0.862 over 2 seeds; no line below 0.81) |
| a longer 20 s reference | not better |
| temperature 0.7 | not better than the official 0.9 |
| the 0.6B model | not faster here |

No fine-tuning was needed or done.

**What to listen for in the A/B file:** is B the same person as A? Is anything odd (words, emphasis, robotic tone)? Tell me what you hear and I can try another style or reference.

## What I'd still like from you (optional)

- **Your verdict** after listening: keep it, or try another style.
- **A clean recording of the original voice** would give the cleanest base, legally and technically. That means 10-20 s of the narrator alone (no music), plus its exact words. Then I run `build-voice --wav ... --text "..."` and redo this comparison.
- **Keep a private copy** of `assets/voices/danbloxstory_narrator/`. It is not in git, and a new cloud computer won't have it.
