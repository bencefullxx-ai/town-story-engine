"""Qwen3-TTS worker: runs INSIDE the separate Qwen environment (.venv_qwen_tts, Python 3.12), never in the project's
own Python. audio_tools/qwen_narrator.py starts it; you do not run it by hand.

    .venv_qwen_tts/bin/python audio_tools/qwen_narrator_worker.py job.json

job.json:
    {"model_dir": "models/Qwen3-TTS-12Hz-1.7B-Base", "device": "auto", "threads": 4,
     "voice": {"wav": "<reference clip>", "text": "<its exact words>", "prompt_cache": "<file.pt>"},
     "language": "English", "seed": 1, "batch": 8,
     "gen": {"temperature": 0.9, "subtalker_temperature": 0.9, ...},     official generation settings
                                                     (max_new_tokens: set per batch from its longest line)
     "items": [{"text": "...", "out": "<line.wav>"}, ...]}

The voice is the official Qwen3-TTS voice clone (Base model): ref_audio + ref_text -> create_voice_clone_prompt
(the reference's speech codes + speaker embedding, "ICL" mode), computed once and cached in prompt_cache, then
generate_voice_clone(text, language, voice_clone_prompt) for every line, several lines per batch. Writes each line
as a 24 kHz mono float WAV. Prints one JSON line per event on stdout ({"event": ...}).
"""
import hashlib
import json
import os
import sys
import time


def say(**kw):
    print(json.dumps(kw), flush=True)


def main(job_path):
    job = json.load(open(job_path))
    import numpy as np
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel
    from qwen_tts.inference.qwen3_tts_model import VoiceClonePromptItem

    torch.set_num_threads(int(job.get("threads") or os.cpu_count() or 4))
    dev = job.get("device", "auto")
    if dev == "auto":
        dev = "cuda:0" if torch.cuda.is_available() else "cpu"
    if dev.startswith("cuda"):
        dtype = torch.bfloat16
        try:
            import flash_attn  # noqa: F401
            attn = "flash_attention_2"
        except ImportError:
            attn = "sdpa"
    else:   # CPU: bfloat16 where the processor has bf16 matrix units (AMX / AVX512-BF16), else float32
        flags = open("/proc/cpuinfo").read() if os.path.exists("/proc/cpuinfo") else ""
        dtype = torch.bfloat16 if ("amx_bf16" in flags or "avx512_bf16" in flags) else torch.float32
        attn = "sdpa"
    t = time.time()
    model = Qwen3TTSModel.from_pretrained(job["model_dir"], device_map=dev, dtype=dtype, attn_implementation=attn)
    say(event="loaded", device=dev, dtype=str(dtype).replace("torch.", ""), attn=attn, seconds=round(time.time() - t, 1))

    v = job["voice"]
    sig = hashlib.sha256(open(v["wav"], "rb").read() + v["text"].encode() +
                         os.path.basename(os.path.normpath(job["model_dir"])).encode()).hexdigest()[:16]
    cache = v.get("prompt_cache")
    prompt = None
    if cache and os.path.exists(cache):
        d = torch.load(cache, map_location="cpu", weights_only=False)
        if d.get("sig") == sig:
            prompt = [VoiceClonePromptItem(ref_code=d["ref_code"].to(model.device) if d["ref_code"] is not None else None,
                                           ref_spk_embedding=d["ref_spk_embedding"].to(model.device),
                                           x_vector_only_mode=d["x_vector_only_mode"], icl_mode=d["icl_mode"],
                                           ref_text=d["ref_text"])]
            say(event="prompt", cached=True)
    if prompt is None:
        prompt = model.create_voice_clone_prompt(ref_audio=v["wav"], ref_text=v["text"], x_vector_only_mode=False)
        p = prompt[0]
        if cache:
            os.makedirs(os.path.dirname(cache), exist_ok=True)
            torch.save(dict(sig=sig, ref_code=p.ref_code.cpu() if p.ref_code is not None else None,
                            ref_spk_embedding=p.ref_spk_embedding.cpu(), x_vector_only_mode=p.x_vector_only_mode,
                            icl_mode=p.icl_mode, ref_text=p.ref_text), cache)
        say(event="prompt", cached=False)

    items = job["items"]
    order = sorted(range(len(items)), key=lambda i: len(items[i]["text"]))   # similar lengths share a batch
    bs = max(1, int(job.get("batch", 8)))
    gen = dict(job.get("gen") or {})
    torch.manual_seed(int(job.get("seed", 1)))
    done = 0
    for b0 in range(0, len(order), bs):
        idx = order[b0:b0 + bs]
        texts = [items[i]["text"] for i in idx]
        t = time.time()
        kw = dict(gen)
        if "max_new_tokens" not in kw:      # a line can never run away: ~1 s per word + 3 s, 12.5 codec frames/s
            kw["max_new_tokens"] = int(12.5 * (3.0 + 1.0 * max(len(x.split()) for x in texts))) + 24
        wavs, sr = model.generate_voice_clone(text=texts, language=[job.get("language", "English")] * len(texts),
                                              voice_clone_prompt=prompt * len(texts), **kw)
        for i, w in zip(idx, wavs):
            w = np.asarray(w, dtype=np.float32)
            os.makedirs(os.path.dirname(os.path.abspath(items[i]["out"])), exist_ok=True)
            sf.write(items[i]["out"], w, sr, subtype="FLOAT")
        done += len(idx)
        say(event="batch", done=done, total=len(items), seconds=round(time.time() - t, 1),
            audio=round(sum(len(w) for w in wavs) / sr, 2))
    say(event="finished")


if __name__ == "__main__":
    main(sys.argv[1])
