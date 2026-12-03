# Narrator voices (PRIVATE: nothing in here except this README is ever committed)

This repository is public. The voice recordings, their transcripts and the computed voice prompts stay on this computer: `.gitignore` covers `assets/voices/*`.

## `danbloxstory_narrator/`: the channel narrator for Qwen3-TTS (`audio_tools/qwen_narrator.py`)

| file | what |
|---|---|
| `voice.json` | the voice config: styles, each one a reference clip + its exact words + where it came from |
| `ref_default.wav` | 11.1 s: the ElevenLabs "Roblox" narrator's own lines from Episode 005 (lines 0-2, the "In this city..." hook). The style used for episodes, and the winner of the 2026-12-03 voice test. |
| `ref_story.wav` | 9.2 s: Episode 006 lines 4-6 |
| `ref_calm.wav` | 9.9 s: Episode 006 lines 7-10 |
| `ref_action.wav` | 12.2 s: Episode 005 lines 3-8 (short, urgent lines) |
| `prompt_<style>_<model>.pt` | the computed voice prompt (speech codes + speaker embedding), made on first use |
| `original_sample.mp3` | the user's upload: the source recording of the ElevenLabs clone (62 s). There is **background music under the voice**, so it is kept but not used as a reference. |

- **Rebuild** the reference clips from the saved ElevenLabs lines: `python audio_tools/qwen_narrator.py build-voice`.
- **Add or replace a style** from any clean recording (voice only, no music), with its exact words:
  `python audio_tools/qwen_narrator.py build-voice --style NAME --wav file.wav --text "..."`
- **Keep a copy** of this folder somewhere private (it is not in git). A fresh computer needs it back here, or the ElevenLabs line caches of Episodes 005 and 006 so `build-voice` can rebuild it.
