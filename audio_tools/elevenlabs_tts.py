"""ElevenLabs text-to-speech: the DanBloxStory narrator (the user's own cloned voice "Roblox", 2026-12-01).

    python audio_tools/elevenlabs_tts.py voices          list the account's voices (name, voice id, type): free
    python audio_tools/elevenlabs_tts.py check           the narrator voice exists and the key may use it: free
    python audio_tools/elevenlabs_tts.py say "text" out.wav   ONE take in the narrator voice (uses ElevenLabs credits)

The voice: settings.json "narrator" {"provider": "elevenlabs", "voice_id": "YI8fMPPBcN5KuatqXMzv", "voice_name":
"Roblox", "model": "eleven_multilingual_v2", "speed": 0.95, ...}. Lines are made with the /with-timestamps
endpoint: ElevenLabs returns the start and end of every character, so every word's timing is exact (captions,
mouths and cuts follow the real voice; no guessing). The voice's own pitch and style are kept; speed is the
ElevenLabs setting (0.7 - 1.2), never a stretch afterwards.

The key: ELEVENLABS_API_KEY in keys.env / .env (git-ignored; never in code, logs or commits). In a cloud session
it is a network secret for api.elevenlabs.io (header xi-api-key) that the proxy adds: no variable needed. It needs
the permissions "Voices: read" (the list, the check) and "Text to speech" (the narration).
Cost: about 1 credit per character on eleven_multilingual_v2 (an episode of ~350 words is ~2,000 characters).
Runs on this computer (an HTTPS request): never on the GPU server.
"""
import base64
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
API = "https://api.elevenlabs.io"
SR = 48000
DEFAULT = {"provider": "elevenlabs", "voice_name": "Roblox", "voice_id": "YI8fMPPBcN5KuatqXMzv",
           "model": "eleven_multilingual_v2", "speed": 0.95, "stability": 0.45, "similarity_boost": 0.85,
           "style": 0.0, "use_speaker_boost": True}


def config():
    sys.path.insert(0, ROOT)
    import settings
    c = dict(DEFAULT)
    st = settings.load()
    n = st.get("narrator") or {}
    if n.get("provider") != "elevenlabs":            # another narrator is active: ElevenLabs keeps its own block
        n = st.get("narrator_elevenlabs") or {}
    c.update(n)
    return c


def _key():
    sys.path.insert(0, ROOT)
    import settings
    k = settings.key("ELEVENLABS_API_KEY")
    if k:
        return k
    if os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy"):
        return "proxy-injected"          # a cloud session: the network proxy puts the saved key in this header
    raise SystemExit("The ElevenLabs narrator needs your API key. Put this line in the file keys.env (next to "
                     "make_video.py):\n    ELEVENLABS_API_KEY=your-key-here\n(elevenlabs.io: Developers -> API keys; "
                     "permissions: Voices read, Text to speech)")


def _call(method, path, body=None, timeout=120):
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"xi-api-key": _key(), "Content-Type": "application/json",
                                          "Accept": "application/json"})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=timeout).read())
    except urllib.error.HTTPError as e:
        msg = e.read()[:400].decode("utf8", "replace")
        if e.code in (401, 403):
            raise SystemExit("ElevenLabs refused the key (HTTP %d): %s\n(check its permissions: Voices read, Text to "
                             "speech)" % (e.code, msg))
        raise RuntimeError("ElevenLabs said no (HTTP %d): %s" % (e.code, msg))


def voices():
    """[(name, voice_id, category)] of the account (free)."""
    d = _call("GET", "/v2/voices?page_size=100")
    return [(v.get("name"), v.get("voice_id"), v.get("category")) for v in d.get("voices", [])]


def check():
    """the narrator voice exists for this key (free): its name and type."""
    c = config()
    v = _call("GET", "/v1/voices/%s" % c["voice_id"])
    return dict(name=v.get("name"), voice_id=v.get("voice_id"), category=v.get("category"),
                labels=v.get("labels"), model=c["model"], speed=c["speed"])


def _decode(mp3_bytes):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       input=mp3_bytes, capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def _write_wav(path, a):
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def say(text, out, speed=None):
    """ONE take of `text` in the narrator voice -> out (48 kHz mono WAV) + out's .align.json (character times).
    Uses ElevenLabs credits. Returns dict(seconds, chars, alignment)."""
    c = config()
    body = {"text": text, "model_id": c["model"],
            "voice_settings": {"stability": c["stability"], "similarity_boost": c["similarity_boost"],
                               "style": c["style"], "use_speaker_boost": c["use_speaker_boost"],
                               "speed": float(max(0.7, min(1.2, c["speed"] if speed is None else speed)))}}
    d = _call("POST", "/v1/text-to-speech/%s/with-timestamps?output_format=mp3_44100_128" % c["voice_id"], body,
              timeout=300)
    a = _decode(base64.b64decode(d["audio_base64"]))
    _write_wav(out, a)
    al = d.get("normalized_alignment") or d.get("alignment") or {}
    json.dump(dict(text=text, alignment=al), open(os.path.splitext(out)[0] + ".align.json", "w"))
    return dict(seconds=len(a) / SR, chars=len(text), alignment=al)


def word_times(alignment, words, offset=0.0):
    """[start, end] (s) of every word in `words` (the line split on spaces) from ElevenLabs' character alignment,
    shifted by -offset (the silence trimmed off the front of the take). Words the alignment cannot place get the
    gap between their neighbours."""
    ch = alignment.get("characters") or []
    t0s = alignment.get("character_start_times_seconds") or []
    t1s = alignment.get("character_end_times_seconds") or []
    spans, cur = [], None                                  # (first char index, last char index) of each word
    for i, c in enumerate(ch):
        if c.isspace():
            if cur:
                spans.append(cur)
                cur = None
        else:
            cur = [i, i] if cur is None else [cur[0], i]
    if cur:
        spans.append(cur)
    out = []
    for k in range(len(words)):
        if k < len(spans):
            a, b = spans[k]
            out.append([max(0.0, t0s[a] - offset), max(0.0, t1s[b] - offset)])
        else:
            out.append(None)
    last = out[-1] if out and out[-1] else [0.0, 0.0]
    for k, v in enumerate(out):                            # words the alignment missed: after the previous one
        if v is None:
            p = out[k - 1][1] if k and out[k - 1] else last[1]
            out[k] = [p, p + 0.2]
    return [[round(x, 3), round(y, 3)] for x, y in out], min(len(spans), len(words))


def main(argv):
    if argv and argv[0] == "voices":
        for n, vid, cat in voices():
            print("  %-36s %-24s %s" % (n, vid, cat))
        return 0
    if argv and argv[0] == "check":
        print(json.dumps(check(), indent=1))
        return 0
    if len(argv) >= 3 and argv[0] == "say":
        r = say(argv[1], argv[2])
        print("%.2f s, %d characters -> %s" % (r["seconds"], r["chars"], argv[2]))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
