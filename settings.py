"""Shared settings: settings.json (your choices), keys.env (your private keys), and where Blender is.

settings.json and keys.env live next to this file. Both are optional: anything missing uses the defaults below.
keys.env is never uploaded anywhere by these tools and is listed in .gitignore.
"""
import glob
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SETTINGS = os.path.join(ROOT, "settings.json")
KEYS = os.path.join(ROOT, "keys.env")

DEFAULTS = {
    "voice": {"provider": "edge", "speed": 1.1,
              "edge_voice": "en-US-AndrewNeural", "kokoro_voice": "am_puck", "elevenlabs_voice": "TX3LPaxmHKxFdv7VOQHJ"},
    "blender": "",
    "render_jobs": 3,
    # the narrator of every video: the user's cloned ElevenLabs voice "Roblox" (from 2026-12-01; the user chose it
    # again on 2026-12-03 after the A/B test against the Qwen3-TTS copy). Its own pitch and style, ElevenLabs speed
    # 0.95, model eleven_multilingual_v2, exact word times from /with-timestamps. Key: ELEVENLABS_API_KEY in keys.env /
    # .env (never in files) or the cloud network secret (api.elevenlabs.io, xi-api-key). audio_tools/elevenlabs_tts.py;
    # never on the GPU server. Needs an ElevenLabs plan with instant voice cloning (pay-as-you-go answers 401
    # ivc_not_permitted): then the voice step stops and says so, never a silent fallback.
    "narrator": {"provider": "elevenlabs", "voice_name": "Roblox", "voice_id": "YI8fMPPBcN5KuatqXMzv",
                 "model": "eleven_multilingual_v2", "speed": 0.95, "stability": 0.45, "similarity_boost": 0.85,
                 "style": 0.0, "use_speaker_boost": True},
    # the same block, kept for when another narrator is active (elevenlabs_tts.config reads it then)
    "narrator_elevenlabs": {"provider": "elevenlabs", "voice_name": "Roblox", "voice_id": "YI8fMPPBcN5KuatqXMzv",
                 "model": "eleven_multilingual_v2", "speed": 0.95, "stability": 0.45, "similarity_boost": 0.85,
                 "style": 0.0, "use_speaker_boost": True},
    # the free self-hosted copy of that narrator (Qwen3-TTS voice clone, audio_tools/qwen_narrator.py, voice files in
    # assets/voices/danbloxstory_narrator, private). Installed 2026-12-03; used only when the user asks for it:
    # "narrator": {"provider": "qwen3tts"} in settings.json. Runs on this computer; no key, no cost.
    "narrator_qwen": {"provider": "qwen3tts", "voice_name": "DanBloxStory narrator (Qwen3-TTS clone of the ElevenLabs "
                 "'Roblox' voice)", "voice_dir": "assets/voices/danbloxstory_narrator", "style": "default",
                 "model": "Qwen3-TTS-12Hz-1.7B-Base", "language": "English", "temperature": 0.9, "seed": 1},
    # the narrator of Episodes 001-004 (Fish Audio "roblox rant"): kept for re-making their voices only
    "narrator_fish": {"provider": "fish", "voice_name": "roblox rant", "reference_id": "5355e61fa47849b4bac5a3417837eb58",
                 "model": "s2.1-pro-free", "speed": 0.95,
                 # even pace (syllables per second): the 0.95 preview's pace is the target; a faster take is made again
                 "pace": {"target": 5.1, "max": 5.5, "min_speed": 0.7}},
    # the old house voice style (1.15x, +2 semitones): OFF since the Fish narrator (the user: no voice modification).
    "voice_style": {"enabled": False, "speed": 1.15, "semitones": 2.0},
    # the signature background soundtrack under EVERY video: v2 (the user's, 2026-12-01; v1 was 2026-11-30, 18 dB)
    # 5 dB louder than v1 (15 dB, then 12 dB: user 2026-12-01 "a little bit louder" + Episode 005 brief "about 3 dB higher"), looped seamlessly on the beat (a long track: straight through, one jump back near its end),
    # db_under_voice below the voice, dipped duck_db more whenever someone speaks (4: the user wants to hear
    # the music under the dialogue too, 2026-11-30), natural fade at the end
    # (audio_tools/signature_music.py). A plan.json "soundtrack": "generated" keeps an older episode's own music.
    "signature_music": {"enabled": True, "file": "assets/music/DanBloxStory_background_v2.mp3", "db_under_voice": 12,
                        "duck_db": 4, "fade_out": 3.0},
}


def load():
    cfg = json.loads(json.dumps(DEFAULTS))
    if os.path.exists(SETTINGS):
        mine = json.load(open(SETTINGS, encoding="utf8"))
        for k, v in mine.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    return cfg


def key(name):
    """A key from the environment, keys.env or .env (lines like NAME=value; both files are git-ignored). Never
    printed."""
    if os.environ.get(name):
        return os.environ[name].strip()
    for f in (KEYS, os.path.join(ROOT, ".env")):
        if not os.path.exists(f):
            continue
        for line in open(f, encoding="utf8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                if k.strip() == name and v.strip().strip('"'):
                    return v.strip().strip('"')
    return None


def blender_exe(required=True):
    """Find Blender: settings.json "blender", the BLENDER env var, PATH, then the usual install folders."""
    cands = [load().get("blender") or "", os.environ.get("BLENDER", ""), shutil.which("blender") or ""]
    if sys.platform == "win32":
        for base in (os.environ.get("ProgramFiles", r"C:\Program Files"), os.environ.get("LOCALAPPDATA", "")):
            cands += sorted(glob.glob(os.path.join(base, "Blender Foundation", "Blender*", "blender.exe")),
                            key=_ver, reverse=True)
        cands += sorted(glob.glob(os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "WindowsApps",
                                               "BlenderFoundation.Blender*", "Blender", "blender.exe")), reverse=True)
        cands += sorted(glob.glob(r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"))
    elif sys.platform == "darwin":
        cands += ["/Applications/Blender.app/Contents/MacOS/Blender",
                  os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender")]
    else:
        cands += ["/usr/bin/blender", "/snap/bin/blender"]
    for c in cands:
        if c and os.path.isfile(c):
            return c
    if required:
        sys.exit("Blender was not found. Install it free from https://www.blender.org/download/ "
                 "(or run: python setup_check.py) and try again.")
    return None


def _ver(path):
    import re
    m = re.search(r"Blender\s*([\d.]+)", path)
    return tuple(int(x) for x in m.group(1).split(".") if x) if m else (0,)
