# Where this folder comes from

- **What:** the official Qwen3-TTS source code (Alibaba Qwen team), package `qwen-tts` 0.1.1.
- **From:** the archive the user uploaded on 2026-12-03, `Qwen3-TTS-main.zip`.
  - sha256 `3fb57544ce6ba48ecf1b680a9cc92f5043704a2fc79268d77a35fcd62d9d5c1a`.
  - The archive's own comment names the commit: `022e286b98fbec7e1e916cb940cdf532cd9f488e` (github.com/QwenLM/Qwen3-TTS).
- **Changes:** none to the code. Only `.github/` and the paper PDF (`assets/Qwen3_TTS.pdf`) were left out.
- **Licence of the code:** Apache-2.0 (`LICENSE`). Commercial use is allowed. Keep the licence and its notices.
- **Licence of the model weights:** checked separately on 2026-12-03 from each model card (`license: apache-2.0`). This matches the README files saved with the weights in `models/`:

  | model | revision |
  |---|---|
  | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` | `fd4b254389` |
  | `Qwen/Qwen3-TTS-12Hz-0.6B-Base` | `5d83992436` |
  | `Qwen/Qwen3-TTS-Tokenizer-12Hz` (bundled as `speech_tokenizer/`) | `7dd38ad4e9` |

  Apache-2.0 allows commercial use. The voice you clone is a separate question: only clone a voice you have the right to use (here, the channel's own narrator).
- **Installed by:** `python audio_tools/qwen_narrator.py setup`. This puts the code into its own environment, `.venv_qwen_tts` (Python 3.12, PyTorch 2.8.0 CPU build), without touching the project's own Python.
- **Used by:** `audio_tools/qwen_narrator.py` and `audio_tools/qwen_narrator_worker.py`, through the official voice-clone API:
  - `Qwen3TTSModel.from_pretrained`;
  - `create_voice_clone_prompt(ref_audio, ref_text)`;
  - `generate_voice_clone(text, language, voice_clone_prompt)`, with the README's generation settings.
