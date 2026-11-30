"""Fish Audio text-to-speech: the narrator voice of the DanBloxStory videos.

    python audio_tools/fish_tts.py say "some text" out.wav       one take in the narrator voice
    python audio_tools/fish_tts.py preview [name]                 the ~15 s narration preview (voice_previews/)

The voice: "roblox rant" (https://fish.audio/m/5355e61fa47849b4bac5a3417837eb58/), reference_id
5355e61fa47849b4bac5a3417837eb58 (settings.json "narrator"). Its own pitch, speed and speaking style are kept:
speed 1.0, no pitch shift, none of the old voice-style changes.

The key: FISH_AUDIO_API_KEY in .env or keys.env (both git-ignored; never in code, logs or commits). In a cloud
session it is a network secret that the network proxy adds to requests to api.fish.audio (no variable needed).
Runs on this computer (an HTTPS request): never on the GPU server.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
API = "https://api.fish.audio/v1/tts"
DEFAULT = {"provider": "fish", "voice_name": "roblox rant", "reference_id": "5355e61fa47849b4bac5a3417837eb58",
           "model": "s2.1-pro-free"}       # Fish's free engine (no API credit needed); paid engines need API credit
SR = 48000


def config():
    sys.path.insert(0, ROOT)
    import settings
    c = dict(DEFAULT)
    c.update(settings.load().get("narrator") or {})
    return c


def _key():
    sys.path.insert(0, ROOT)
    import settings
    k = settings.key("FISH_AUDIO_API_KEY") or settings.key("FISH_API_KEY")
    if k:
        return k
    if os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy"):
        return "proxy-injected"          # a cloud session: the network proxy puts the saved key in this header
    raise SystemExit("The Fish Audio voice needs your API key. Put this line in the file .env (next to "
                     "make_video.py):\n    FISH_AUDIO_API_KEY=your-key-here\n(get the key on fish.audio, API keys page)")


def say(text, out, reference_id=None, model=None, speed=None, retries=4):
    """text -> out (48 kHz mono 16-bit WAV) in the narrator voice. Returns dict(seconds, model)."""
    import requests
    cfg = config()
    body = {"text": text, "reference_id": reference_id or cfg["reference_id"], "format": "wav",
            "normalize": True, "latency": "normal", "chunk_length": 200, "prosody": {"speed": float(cfg.get("speed", 1.0) if speed is None else speed), "volume": 0}}
    headers = {"Authorization": "Bearer " + _key(), "Content-Type": "application/json"}
    model = model or cfg.get("model")
    if model:
        headers["model"] = model
    last = ""
    for attempt in range(retries):
        try:
            r = requests.post(API, data=json.dumps(body), headers=headers, timeout=180)
        except requests.RequestException as e:
            last = "network: %s" % type(e).__name__
            time.sleep(2 * (attempt + 1))
            continue
        ctype = r.headers.get("content-type", "")
        if r.status_code == 200 and ("audio" in ctype or r.content[:4] == b"RIFF"):
            raw = out + ".fish.wav"
            open(raw, "wb").write(r.content)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le",
                            out], check=True)
            os.remove(raw)
            d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                      "csv=p=0", out], capture_output=True, text=True).stdout.strip())
            return dict(seconds=round(d, 3), model=model or "default")
        msg = r.text[:300].replace("\n", " ")
        if r.status_code in (401, 403):
            raise SystemExit("Fish Audio refused the API key (%d). Check the key on fish.audio. %s"
                             % (r.status_code, msg))
        if r.status_code == 402:
            raise SystemExit("Fish Audio: no API credit for the engine '%s' (402). The free engine is "
                             "'s2.1-pro-free' (settings.json narrator.model); paid engines need API credit at "
                             "fish.audio/app/developers/billing (separate from the subscription)." % model)
        if r.status_code in (400, 404, 422) and model and attempt == 0 and "model" in msg.lower():
            headers.pop("model", None)              # the voice may not support this engine: use its default
            model = None
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            last = "%d %s" % (r.status_code, msg)
            time.sleep(3 * (attempt + 1))
            continue
        raise SystemExit("Fish Audio error %d: %s" % (r.status_code, msg))
    raise SystemExit("Fish Audio did not answer (%s)" % last)


PREVIEW_TEXT = ("Everyone in my town can see exactly how long they have left to live. "
                "The numbers float right above our heads. This morning, mine started counting up. "
                "Mom says clocks glitch, but nobody's clock has ever run backwards. Until mine. "
                "Then I met an old man in the alley, and his clock said zero. "
                "He smiled and told me, kid, you weren't born lucky. Someone gave you their time.")


def main(argv):
    if len(argv) >= 3 and argv[0] == "say":
        print(json.dumps(say(argv[1], argv[2])))
        return 0
    if argv and argv[0] == "preview":
        name = argv[1] if len(argv) > 1 else "death_clock_v2"
        out_dir = os.path.join(ROOT, "bounce", "clips", name, "voice_previews")
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, "fish_roblox_rant_preview.wav")
        print(json.dumps(dict(say(PREVIEW_TEXT, out), file=out)))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
