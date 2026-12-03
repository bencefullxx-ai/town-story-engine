"""ElevenLabs narration lines (Episodes 005/006) -> list of (episode, index, text, wav path). Exact text from timings.json."""
import hashlib, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [ROOT, ROOT + "/audio_tools"]


def lines():
    import elevenlabs_tts as ET
    nar = ET.config()
    out = []
    for ep in ("ep005_oxygen", "ep006_pets"):
        tm = json.load(open("%s/bounce/clips/%s/timings.json" % (ROOT, ep)))
        for i, ln in enumerate(tm["lines"]):
            if not ln.get("voice", "").startswith("elevenlabs"):
                continue
            key = hashlib.sha1(json.dumps([ln["text"], "elevenlabs", nar["voice_id"], nar.get("model"), nar.get("speed"),
                  nar.get("stability"), nar.get("similarity_boost"), nar.get("style"),
                  nar.get("use_speaker_boost")]).encode()).hexdigest()[:16]
            out.append((ep[:5], i, ln["text"], "%s/bounce/clips/%s/audio/lines/%s.wav" % (ROOT, ep, key)))
    return out
