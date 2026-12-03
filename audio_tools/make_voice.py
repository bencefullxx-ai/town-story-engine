"""Make the narration for a video: <clip>/audio/vo_raw.(mp3|wav), from the clip's script.txt.

    python audio_tools/make_voice.py <clip_dir>                 use the voice picked in settings.json
    python audio_tools/make_voice.py <clip_dir> --provider kokoro --voice am_puck
    python audio_tools/make_voice.py --list [provider]          show some voices you can pick

Three ways to make the voice (pick one in settings.json -> "voice" -> "provider"):

    edge        FREE. Microsoft's online voices (no account, no key). Needs internet.     (default)
    kokoro      FREE. Runs on your own computer, works offline. Downloads ~340 MB the first time.
    elevenlabs  The best voices. Needs an ElevenLabs key in keys.env (free plan: about 10 minutes a month).

If the picked one fails, the free ones are tried next, so you always get a voice.
"""
import argparse
import asyncio
import json
import os
import shutil
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import settings  # noqa: E402

DEFAULT_VOICE = {"edge": "en-US-AndrewNeural", "kokoro": "am_puck", "elevenlabs": "TX3LPaxmHKxFdv7VOQHJ",
                 "fish": "5355e61fa47849b4bac5a3417837eb58", "narrator_el": "Roblox", "narrator_qwen": "default"}
SOME_VOICES = {
    "edge": ["en-US-AndrewNeural (young man, default)", "en-US-BrianNeural (relaxed man)",
             "en-US-ChristopherNeural (deep man)", "en-US-EricNeural (bright man)", "en-US-AvaNeural (young woman)",
             "en-US-JennyNeural (friendly woman)", "en-US-AnaNeural (kid girl)", "en-GB-RyanNeural (British man)",
             "...all of them: python -m edge_tts --list-voices"],
    "kokoro": ["am_puck (young man, default)", "am_michael (man)", "am_adam (deep man)", "am_echo (man)",
               "af_heart (woman)", "af_bella (woman)", "af_nicole (soft woman)", "bm_george (British man)"],
    "elevenlabs": ["TX3LPaxmHKxFdv7VOQHJ (Liam, default)", "pNInz6obpgDQGcFmaJgB (Adam)",
                   "ErXwobaYiN019PkySvjV (Antoni)", "...or paste any voice id from elevenlabs.io/app/voice-library"],
}
KOKORO_DIR = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
KOKORO_FILES = {
    "kokoro-v1.0.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
    "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}


def edge(text, voice, speed, out_dir, pitch=None):
    import edge_tts
    rate = "%+d%%" % round((speed - 1.0) * 100)
    path = os.path.join(out_dir, "vo_raw.mp3")
    # Behind a proxy (school/work networks, cloud machines) edge-tts needs the proxy and its certificate passed in.
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    if ca and os.path.isfile(ca):
        import ssl
        import edge_tts.communicate
        edge_tts.communicate.SSL_CTX = ssl.create_default_context(cafile=ca)
    kw = {"pitch": pitch} if pitch else {}
    asyncio.run(edge_tts.Communicate(text, voice, rate=rate, proxy=proxy, **kw).save(path))
    if os.path.getsize(path) < 2000:
        raise RuntimeError("Microsoft sent back an empty voice file")
    return path


def kokoro_ready():
    return all(os.path.exists(os.path.join(KOKORO_DIR, f)) for f in KOKORO_FILES)


def kokoro_download():
    os.makedirs(KOKORO_DIR, exist_ok=True)
    for name, url in KOKORO_FILES.items():
        dst = os.path.join(KOKORO_DIR, name)
        if not os.path.exists(dst):
            print("downloading the free Kokoro voice model (%s, one time only)..." % name)
            urllib.request.urlretrieve(url, dst + ".part")
            os.replace(dst + ".part", dst)


def kokoro(text, voice, speed, out_dir):
    import numpy as np
    import soundfile as sf
    from kokoro_onnx import Kokoro
    kokoro_download()
    tts = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
    samples, sr = tts.create(text, voice=voice, speed=float(speed), lang="en-us")
    path = os.path.join(out_dir, "vo_raw.wav")
    sf.write(path, np.asarray(samples, dtype=np.float32), sr)
    return path


def elevenlabs(text, voice, speed, out_dir):
    key = settings.key("ELEVENLABS_API_KEY") or ("proxy-injected" if (os.environ.get("HTTPS_PROXY") or
                                                                     os.environ.get("https_proxy")) else None)
    if not key:                                       # (in a cloud session the network proxy adds the real key)
        raise RuntimeError("no ELEVENLABS_API_KEY in keys.env")
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/text-to-speech/%s" % voice,
        data=json.dumps(dict(text=text, model_id="eleven_multilingual_v2",
                             voice_settings=dict(stability=0.45, similarity_boost=0.8,
                                                 speed=max(0.7, min(1.2, speed))))).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    path = os.path.join(out_dir, "vo_raw.mp3")
    try:
        data = urllib.request.urlopen(req, timeout=300).read()
    except urllib.error.HTTPError as e:
        raise RuntimeError("ElevenLabs said no (HTTP %d): %s" % (e.code, e.read()[:300].decode("utf8", "replace")))
    open(path, "wb").write(data)
    return path


def narrator_el(text, voice, speed, out_dir):
    """the narrator voice (the user's cloned ElevenLabs voice "Roblox", settings.json "narrator")."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import elevenlabs_tts
    path = os.path.join(out_dir, "vo_raw.wav")
    elevenlabs_tts.say(text, path)
    open(os.path.join(out_dir, "voice_source.txt"), "w").write("narrator\n")    # vo_prep: keep its pace
    return path


def fish(text, voice, speed, out_dir):
    """the narrator voice (Fish Audio "roblox rant", settings.json "narrator"): its own speed setting (0.95)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import fish_tts
    path = os.path.join(out_dir, "vo_raw.wav")
    fish_tts.say_paced(text, path)
    open(os.path.join(out_dir, "voice_source.txt"), "w").write("fish\n")     # vo_prep: keep its pace
    return path


def narrator_qwen(text, voice, speed, out_dir):
    """the narrator voice, self-hosted (Qwen3-TTS clone of the ElevenLabs narrator, settings.json "narrator"): one
    line per sentence, each checked by speech recognition, joined with even gaps -> vo_raw.wav (narration only)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import qwen_narrator as qwen_tts
    work = os.path.join(out_dir, "narration_qwen")
    qwen_tts.narrate(text, work)
    path = os.path.join(out_dir, "vo_raw.wav")
    shutil.copy(os.path.join(work, "narration.wav"), path)
    open(os.path.join(out_dir, "voice_source.txt"), "w").write("narrator\n")    # vo_prep: keep its pace
    return path


PROVIDERS = dict(edge=edge, kokoro=kokoro, elevenlabs=elevenlabs, fish=fish, narrator_el=narrator_el,
                 narrator_qwen=narrator_qwen)


def make(clip, provider=None, voice=None, speed=None):
    cfg = dict(settings.load()["voice"])
    clip_cfg = os.path.join(clip, "voice.json")     # optional per-video voice: {"provider", "voice", "speed", "pitch"}
    if os.path.exists(clip_cfg):
        over = json.load(open(clip_cfg, encoding="utf8"))
        p_ = over.get("provider", cfg.get("provider", "edge"))
        cfg["provider"] = p_
        if over.get("voice"):
            cfg[p_ + "_voice"] = over["voice"]
        for k in ("speed", "pitch"):
            if k in over:
                cfg[k] = over[k]
    nar = settings.load().get("narrator") or {}
    if not provider and nar.get("provider") == "fish" and not os.path.exists(clip_cfg):
        provider = "fish"                             # the narrator of every video (settings.json "narrator")
    if not provider and nar.get("provider") == "elevenlabs" and not os.path.exists(clip_cfg):
        provider = "narrator_el"                      # the user's cloned ElevenLabs narrator (2026-12-01)
    if not provider and nar.get("provider") == "qwen3tts" and not os.path.exists(clip_cfg):
        provider = "narrator_qwen"                    # the same narrator, self-hosted with Qwen3-TTS (2026-12-03)
    provider = provider or cfg.get("provider", "edge")
    speed = float(speed or cfg.get("speed", 1.1))
    text = open(os.path.join(clip, "script.txt"), encoding="utf8").read().strip()
    out_dir = os.path.join(clip, "audio")
    os.makedirs(out_dir, exist_ok=True)
    for old in ("vo_raw.mp3", "vo_raw.wav", "voice_source.txt"):
        if os.path.exists(os.path.join(out_dir, old)):
            os.remove(os.path.join(out_dir, old))
    order = [provider] + ([] if provider in ("fish", "narrator_el", "narrator_qwen") else      # the narrator: never a silent
                          [p for p in ("edge", "kokoro") if p != provider])      # fallback to another voice
    for i, p in enumerate(order):
        v = (voice or cfg.get(p + "_voice")) if i == 0 else cfg.get(p + "_voice")
        v = (v or DEFAULT_VOICE[p]).split(" ")[0]
        try:
            kw = {"pitch": cfg["pitch"]} if (p == "edge" and cfg.get("pitch")) else {}
            path = PROVIDERS[p](text, v, speed, out_dir, **kw)
            print("voice made with %s (%s) -> %s" % (p, v, path))
            return path
        except Exception as e:  # noqa: BLE001  (try the next free one)
            print("the %s voice did not work: %s" % (p, e))
    sys.exit("No voice could be made. Check your internet, or record yourself and save it as "
             + os.path.join(out_dir, "vo_raw.mp3"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip", nargs="?")
    ap.add_argument("--provider", choices=list(PROVIDERS))
    ap.add_argument("--voice")
    ap.add_argument("--speed", type=float)
    ap.add_argument("--list", nargs="?", const="all")
    a = ap.parse_args()
    if a.list:
        for p, vs in SOME_VOICES.items():
            if a.list in ("all", p):
                print(p + ":")
                for v in vs:
                    print("   " + v)
        return
    if not a.clip:
        ap.error("give the clip folder, e.g. bounce/clips/my_video")
    make(a.clip, a.provider, a.voice, a.speed)


if __name__ == "__main__":
    main()
