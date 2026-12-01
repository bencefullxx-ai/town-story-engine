"""Story check: is this script a complete, long-enough, standalone story? Run it BEFORE making the voice.

    python bounce/tools/story_check.py <clip_dir>          (make_video.py produce runs it)

Checks (FAIL stops the production, WARN is printed):
  FAIL  no "to be continued" / "part 2" / "stay tuned" / "find out next" ... anywhere (every video stands alone)
  FAIL  estimated length under 61 s (the real length is checked again from the audio after the voice)
  FAIL  the last line is a question or trails off ("...", "-")  -> the story must end, not stop (plan.json
        "ending_waiver": "why" turns it into a printed warning: only for a deliberate twist line the user asked for,
        after a story that is resolved)
  FAIL  plan.json has an "end_card" with cliffhanger text
  WARN  over 120 s; fewer than 2 speaking characters (dialogue scripts); the first line is long (> 16 words: a
        hook should land in about 3 s); no "structure" in plan.json (hook / twist / resolution / ending beats)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))

CLIFF = re.compile(r"to be continued|\bpart\s*(2|ii|two)\b|stay tuned|find out (next|in)|next time on|"
                   r"\bcomment\b.*\bpart\b|\bsubscribe\b|follow for part", re.I)
MIN_S, MAX_S = 61.0, 120.0


def lines_of(script):
    import dialogue_voice as DV
    if DV.is_dialogue(script):
        items = DV.parse(script)
        lines = [(it["speaker"], it["text"]) for it in items if "speaker" in it]
        pause = sum(it.get("pause", 0.0) for it in items) + 0.62 * sum(1 for it in items if it.get("scene"))
        return lines, pause, True
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", " ".join(
        l for l in script.splitlines() if l.strip() and not l.strip().startswith("#"))) if s.strip()]
    return [("narrator", s) for s in sents], 0.0, False


def check(clip):
    script = open(os.path.join(clip, "script.txt"), encoding="utf8").read()
    lines, pause, dialogue = lines_of(script)
    fails, warns = [], []
    words = sum(len(t.split()) for _, t in lines)
    est = words / 2.75 + pause + 0.33 * len(lines)
    if CLIFF.search(script):
        fails.append("cliffhanger text in the script: %r" % CLIFF.search(script).group(0))
    pp = os.path.join(clip, "plan.json")
    plan = json.load(open(pp, encoding="utf8")) if os.path.exists(pp) else {}
    card = (plan.get("end_card") or {}).get("text", "")
    if card and CLIFF.search(card):
        fails.append("end card says %r: every video must be a complete story" % card)
    if est < MIN_S:
        fails.append("too short: about %.0f s of story (need at least %.0f s): add story, not filler" % (est, MIN_S))
    if est > MAX_S:
        warns.append("long: about %.0f s" % est)
    if lines:
        last = lines[-1][1].strip()
        if last.endswith("?") or last.endswith("...") or last.endswith("…") or last.endswith("-"):
            why = (plan.get("ending_waiver") or "").strip()
            if why:       # a deliberate final twist line (the user's own script), the story itself resolved
                warns.append("the last line is a question %r: waived (%s)" % (last, why))
            else:
                fails.append("the last line does not end the story: %r" % last)
        if len(lines[0][1].split()) > 16:
            warns.append("the first line has %d words: a hook should land in about 3 s" % len(lines[0][1].split()))
    if dialogue and len({s for s, _ in lines if s != "narrator"}) < 2:
        warns.append("a dialogue script with fewer than 2 speaking characters")
    if plan and not plan.get("structure"):
        warns.append('no "structure" in plan.json (hook / conflict / revelation / twist / resolution / ending)')
    return dict(words=words, lines=len(lines), estimate_s=round(est, 1), dialogue=dialogue, fails=fails, warns=warns)


def main(clip):
    r = check(clip)
    print("story: %d lines, %d words, about %.0f s (%s)" % (r["lines"], r["words"], r["estimate_s"],
                                                           "dialogue" if r["dialogue"] else "narration"))
    for w in r["warns"]:
        print("  WARN  " + w)
    for f in r["fails"]:
        print("  FAIL  " + f)
    print("story check: %s" % ("PASSED" if not r["fails"] else "FAILED"))
    return 0 if not r["fails"] else 1


if __name__ == "__main__":
    sys.exit(main(os.path.abspath(sys.argv[1])))
