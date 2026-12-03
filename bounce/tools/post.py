"""After the Blender render: burn flashes + captions, contact sheets, MP4.

Caption look measured on the references (groceries f150, shower f60, at 540x960):
  title  white semibold (Builder Sans-like; we use Segoe UI Variable Semibold Display, tracked -3.5 %), black
         stroke 3 px, faint soft shadow; cap height 22.5 px (4.17 % of width), first baseline at 20 % of height,
         line pitch 39 px, wrapped at 72 % of width. Never animates.
  sub    speaker line "Name: two words": same style at 0.7x cap height, baseline 33.5 px under the title's last
         baseline (or at the single-line position when there is no title). Hard cuts.
  voice  spoken-word caption (slap video): bold grotesk (Arial Bold), white, pop-in 0.78 -> 1.0 in 3 frames
  scream same, red #e8303a
  big    large centre-low text (legacy)
Flash effects (S.effect(t, "flash", color="#ffffff", half=3, peak=1.0)): one full frame at t, then an exponential
fade with a half-life of `half` 30-fps frames (slap f278: 170 -> 157 -> 147 -> 131 ...).
"""
import glob
import math
import os
import json
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WINF = os.environ.get("WINDIR", r"C:\Windows") + r"\Fonts"
TITLE_FONTS = [(os.path.join(WINF, "SegUIVar.ttf"), "Semibold Display"), (os.path.join(WINF, "seguisb.ttf"), None),
               (os.path.join(ROOT, "assets", "fonts", "Montserrat-800.ttf"), None)]
VOICE_FONTS = [(os.path.join(WINF, "arialbd.ttf"), None)] + TITLE_FONTS
# sizes relative to frame width (W) / height (H), from the 540x960 measurements
STYLES = {
    "title": dict(fonts=TITLE_FONTS, cap=22.5 / 540, base=192.5 / 960, pitch=39 / 960, stroke=3 / 540,
                  track=-0.035, wrap=0.72, color=(255, 255, 255)),
    "sub": dict(fonts=TITLE_FONTS, cap=16.0 / 540, base=226.0 / 960, below=33.5 / 960, pitch=30 / 960,
                stroke=2.6 / 540, track=-0.03, wrap=0.8, color=(255, 255, 255)),
    "voice": dict(fonts=VOICE_FONTS, cap=30.0 / 540, base=228 / 960, pitch=50 / 960, stroke=2.5 / 540, track=0.0,
                  wrap=0.8, color=(255, 255, 255), pop=True),
    "scream": dict(fonts=VOICE_FONTS, cap=34.0 / 540, base=230 / 960, pitch=54 / 960, stroke=2.5 / 540,
                   track=0.0, wrap=0.8, color=(232, 48, 58), pop=True),
    "big": dict(fonts=TITLE_FONTS, cap=30.0 / 540, base=0.64, pitch=56 / 960, stroke=4 / 540, track=-0.02,
                wrap=0.85, color=(255, 255, 255)),
}
# "word": one spoken word at a time, lowercase, rounded heavy (user reference "nobody", 2026-11-18):
# Fredoka Bold, white, thick black stroke, soft drop shadow, pops in.
WORD_FONTS = [(os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf"), (700, 100))] + TITLE_FONTS
STYLES["word"] = dict(fonts=WORD_FONTS, cap=34.0 / 540, base=0.61, pitch=56 / 960, stroke=5.0 / 540, track=0.0,
                      wrap=0.9, color=(255, 255, 255), pop=True)
import threading  # noqa: E402
_fonts_local = threading.local()          # one font cache per thread: FreeType faces are not thread-safe


# key words: same pop-in word style, in caption yellow (plan "highlight")
STYLES["word_hl"] = dict(STYLES["word"], color=(255, 214, 10))
# "ref_word": the DanBloxStory reference captions (bounce/REFERENCE_BENCHMARK.md, plan "captions": "reference"):
# one lowercase word, Montserrat Black, electric yellow #E2FD07, thick black outline + soft shadow, baseline at
# 78.5 % of the height (the word sits around 75 %), pops in; key words (plan "highlight") a third bigger.
REF_FONTS = [(os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf"), None)] + WORD_FONTS
STYLES["ref_word"] = dict(fonts=REF_FONTS, cap=36.0 / 540, base=0.785, pitch=60 / 960, stroke=6.0 / 540, track=0.0,
                          wrap=0.9, color=(226, 253, 7), pop=True)
STYLES["ref_word_hl"] = dict(STYLES["ref_word"], cap=48.0 / 540)
# "ref2_word": the Episode 002 reference (a comedy Roblox story Short, measured 2026-11-30): ONE big word in its
# own case (not lowercase), rounded heavy (Fredoka Bold), golden yellow #FFEC43, very thick black outline + soft
# shadow, centred at ~61 % of the height, a bouncy pop-in (0.85 -> 1.08 -> 1.0); long words shrink to fit.
STYLES["ref2_word"] = dict(fonts=WORD_FONTS, cap=66.0 / 540, base=0.69, pitch=60 / 960, stroke=9.0 / 540,
                           track=0.0, wrap=0.9, color=(255, 236, 67), pop="bounce", fit=True)
STYLES["ref2_word_hl"] = dict(STYLES["ref2_word"], cap=76.0 / 540)
# "ref3_word": Episode 003 (wide framing): the ref2 look a size smaller so full-body shots stay visible; key words
# (plan "highlight") only a touch bigger (subtle emphasis)
STYLES["ref3_word"] = dict(STYLES["ref2_word"], cap=56.0 / 540, base=0.705, stroke=8.0 / 540)
STYLES["ref3_word_hl"] = dict(STYLES["ref3_word"], cap=62.0 / 540)
# "phrase": Episode 006 (user: "avoid showing only one word at a time"): short phrases of up to 4 words in the ref2
# look (Fredoka Bold, golden yellow, thick black outline + soft shadow) at the lower middle (~70 %), wrapping to a
# second line when needed, a bouncy pop as each phrase appears
STYLES["phrase"] = dict(fonts=WORD_FONTS, cap=42.0 / 540, base=0.695, pitch=50 / 960, stroke=7.0 / 540, track=0.0,
                        wrap=0.84, color=(255, 236, 67), pop="bounce")
STYLES["phrase_hl"] = dict(STYLES["phrase"], cap=46.0 / 540)
# "comic": on-screen words ("KNOCK KNOCK", "2:00 AM"): big white Fredoka with a thick BLACK outline, in the upper
# third, a bouncy pop (plan beat "texts": [["w3", "KNOCK KNOCK", 1.2], ...]). Clean and professional: no red outline,
# circles, arrows or scribbles (user, 2026-12-03).
STYLES["comic"] = dict(fonts=WORD_FONTS, cap=50.0 / 540, base=0.26, pitch=60 / 960, stroke=8.0 / 540, track=0.02,
                       wrap=0.86, color=(255, 255, 255), stroke_color=(0, 0, 0), pop="bounce", fit=True)


def _setvar(f, var):
    if isinstance(var, (list, tuple)):
        f.set_variation_by_axes(list(var))
    elif var:
        f.set_variation_by_name(var)


def _font(style, cap_px):
    """Font whose capital H is cap_px tall."""
    key = (style, cap_px)
    _font_cache = _fonts_local.__dict__.setdefault("cache", {})
    if key in _font_cache:
        return _font_cache[key]
    for path, var in STYLES[style]["fonts"]:
        if not os.path.exists(path):
            continue
        try:
            f = ImageFont.truetype(path, 100)
            _setvar(f, var)
            b = f.getbbox("H")
            size = max(6, int(round(100 * cap_px / (b[3] - b[1]))))
            f = ImageFont.truetype(path, size)
            _setvar(f, var)
            _font_cache[key] = f
            return f
        except Exception:
            continue
    raise RuntimeError("no caption font found")


def _advances(font, text, track_px):
    """x offset of every character (kerning from prefix lengths) plus tracking."""
    xs = []
    for i in range(len(text)):
        xs.append(font.getlength(text[:i]) + i * track_px)
    width = font.getlength(text) + max(0, len(text) - 1) * track_px
    return xs, width


def _wrap(font, text, track_px, max_w):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            t = (cur + " " + w).strip()
            if cur and _advances(font, t, track_px)[1] > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = t
        lines.append(cur)
    return lines


def _layout(img, text, style, baseline_px=None, scale=1.0):
    """-> list of (line, x, baseline_y, font, track_px, stroke) and the last baseline."""
    W, H = img.size
    st = STYLES[style]
    cap = st["cap"] * W * scale
    font = _font(style, round(cap * 4) / 4)
    track = st["track"] * font.size
    sw = max(1, int(round(st["stroke"] * W * scale)))
    if st.get("fit"):                          # one long word: shrink it to fit the width
        w0 = _advances(font, text, track)[1]
        if w0 > st["wrap"] * W:
            cap *= st["wrap"] * W / w0
            font = _font(style, round(cap * 4) / 4)
            track = st["track"] * font.size
            sw = max(1, int(round(st["stroke"] * W * scale * min(1.0, st["wrap"] * W / w0 + 0.25))))
    lines = _wrap(font, text, track, st["wrap"] * W)
    y = baseline_px if baseline_px is not None else st["base"] * H
    out = []
    for i, ln in enumerate(lines):
        w = _advances(font, ln, track)[1]
        out.append((ln, (W - w) / 2, y + i * st["pitch"] * H, font, track, sw))
    return out, out[-1][2] if out else y


def _render(img, items, color, shadow=True, stroke_color=(0, 0, 0)):
    W, H = img.size
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(sh)
        for ln, x, y, font, track, sw in items:
            xs, _ = _advances(font, ln, track)
            for ch, cx in zip(ln, xs):
                d.text((x + cx + sw * 0.5, y + sw * 1.2), ch, font=font, anchor="ls", fill=(0, 0, 0, 110),
                       stroke_width=sw, stroke_fill=(0, 0, 0, 110))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(1.0, sw * 1.1))))
    d = ImageDraw.Draw(img)
    for pass_ in ("stroke", "fill"):           # all strokes first so neighbouring letters' strokes never cover fills
        for ln, x, y, font, track, sw in items:
            xs, _ = _advances(font, ln, track)
            for ch, cx in zip(ln, xs):
                if pass_ == "stroke":
                    d.text((x + cx, y), ch, font=font, anchor="ls", fill=tuple(stroke_color) + (255,),
                           stroke_width=sw, stroke_fill=tuple(stroke_color) + (255,))
                else:
                    d.text((x + cx, y), ch, font=font, anchor="ls", fill=color + (255,))


def _draw_caps(img, live, t, fps):
    """live: [(t0, t1, text, style)] -> draws title(s) first, then subs under the last title line."""
    last_title_base = None
    order = {"title": 0, "big": 1, "voice": 2, "scream": 2, "sub": 3}
    for t0, t1, text, style in sorted(live, key=lambda c: order.get(c[3], 9)):
        style = style if style in STYLES else "title"
        st = STYLES[style]
        scale = 1.0
        if st.get("pop") == "bounce":              # 0.85 -> 1.08 -> 1.0 over 4 frames (the Episode 002 reference)
            k = (t - t0) * 30.0
            if k < 4:
                scale = [0.85, 1.08, 1.03, 1.0][max(0, min(3, int(k)))]
        elif st.get("pop"):
            k = (t - t0) * 30.0                    # 30-fps frames since the caption appeared
            if k < 3:
                u = min(1.0, max(0.0, k / 3.0))
                scale = 0.78 + 0.22 * (1 - (1 - u) ** 2)
        base = None
        if style == "sub" and last_title_base is not None:
            base = last_title_base + st["below"] * img.size[1]
        items, lb = _layout(img, text, style, base, scale)
        if style == "title":
            last_title_base = lb
        _render(img, items, st["color"], stroke_color=st.get("stroke_color", (0, 0, 0)))


def _flash_alpha(effects, t):
    a, col = 0.0, (255, 255, 255)
    for e in effects:
        if e.get("kind") != "flash":
            continue
        dt = (t - e["t"]) * 30.0
        if dt < -1e-6:
            continue
        v = e.get("peak", 1.0) * 0.5 ** (dt / max(0.1, e.get("half", 3.0)))
        if dt > e.get("frames", 30):
            v = 0.0
        if v > a:
            a, c = v, e.get("color", "#ffffff").lstrip("#")
            col = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return (a if a >= 0.02 else 0.0), col


def build_caps(plan, tm, clip=None):
    """the caption list [[t0, t1, text, style]] for a clip: one word at a time (plan "captions": "reference",
    "reference2", "reference3", default "word") or short phrases ("phrases"), plus the comic sound words (plan beat
    "texts"). Shared by story_render and splice_segments so a repaired shot gets exactly the same captions."""
    import re as _re
    words, times = tm["words"], tm["times"]
    cp = os.path.join(clip, "captions.json") if clip else None
    if cp and os.path.exists(cp):                 # a dub: show the spoken language
        c = json.load(open(cp, encoding="utf8"))
        words, times = c["words"], c["times"]
    hl = {h.lower() for h in plan.get("highlight", [])}
    caps = []
    if plan.get("captions") == "phrases":
        starts = {ln["w0"] for ln in tm.get("lines") or []}
        clauses, cur = [], []                     # clauses: split at punctuation, a new line or a pause
        for k, w in enumerate(words):
            if not w.strip('".,!?;:\u201c\u201d'):
                continue
            if cur and (k in starts or _re.search(r"[.,!?;:]$", words[cur[-1]]) or
                        times[k][0] - times[cur[-1]][1] > 0.35):
                clauses.append(cur)
                cur = []
            cur.append(k)
        if cur:
            clauses.append(cur)
        merged = []                               # a list ("Dogs, cats, birds") reads as one phrase, not word flashes
        for cl in clauses:
            if (merged and (len(merged[-1]) <= 2 and len(merged[-1]) + len(cl) <= 5 or       # a lone lead-in word
                            len(merged[-1]) == 1 and len(cl) <= 9) and cl[0] not in starts  # ("Suddenly,") too
                    and not _re.search(r"[.!?]$", words[merged[-1][-1]])
                    and times[cl[0]][0] - times[merged[-1][-1]][1] < 0.5):
                merged[-1] = merged[-1] + cl
            else:
                merged.append(cl)
        clauses = merged
        weak = {"a", "an", "the", "to", "of", "in", "at", "on", "his", "her", "your", "my", "and", "but", "or", "was",
                "were", "is", "for", "with", "every", "it", "that", "their", "our", "as", "had", "have"}
        chunks = []
        for cl in clauses:                        # a clause of up to 6 words stays whole; longer ones in balanced
            n = len(cl)                           # parts of 3-5 words that never end on a little word
            chars = sum(len(words[k]) + 1 for k in cl)
            if n <= 6 and chars <= 32:                # two caption lines at most (~16 letters a line)
                chunks.append(cl)
                continue
            parts = max(2, -(-n // 5), -(-chars // 30))
            cuts, prev = [], 0
            for j in range(1, parts):
                ideal = round(n * j / parts)
                best = ideal
                for d in (0, -1, 1, -2, 2):
                    c = ideal + d
                    if prev + 2 <= c <= n - 2 and words[cl[c - 1]].strip('".,!?;:').lower() not in weak:
                        best = c
                        break
                cuts.append(best)
                prev = best
            for a_, b_ in zip([0] + cuts, cuts + [n]):
                if b_ > a_:
                    chunks.append(cl[a_:b_])
        for i, ch in enumerate(chunks):
            t0 = times[ch[0]][0]
            end = times[ch[-1]][1] + 0.25
            nxt = times[chunks[i + 1][0]][0] if i + 1 < len(chunks) else tm["duration"]
            t1 = nxt if nxt - times[ch[-1]][1] < 0.6 else min(nxt, end)
            text = " ".join((words[k].strip('"\u201c\u201d') if k != ch[-1] else words[k].strip('".,;:\u201c\u201d'))
                            .replace("\u2019", "'") for k in ch)            # commas kept inside a merged list
            low = {words[k].strip('".,!?;:').lower() for k in ch}
            caps.append([t0, t1, text, "phrase_hl" if low & hl else "phrase"])
    else:
        st = {"reference": "ref_word", "reference2": "ref2_word", "reference3": "ref3_word"}.get(plan.get("captions"),
                                                                                                "word")
        for k, w in enumerate(words):
            t0 = times[k][0]
            t1 = times[k + 1][0] if k + 1 < len(words) else tm["duration"]
            raw = w.strip('".,!?;:\u00bf\u00a1\u201c\u201d')
            text = raw.lower()
            if text:
                shown = raw.replace("\u2019", "'") if st in ("ref2_word", "ref3_word") else text
                caps.append([t0, t1, shown, st + "_hl" if text in hl or text.strip("'") in hl else st])
    if clip:
        try:                                      # comic sound-effect words: plan beat "texts": [["w3", "KNOCK", 1.2]]
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import plan_story as _ps
            _pl = _ps.Plan(clip)
            for _b in _pl.p["beats"]:
                for _tx in _b.get("texts", []):
                    _t0 = _b["_t0"] + _ps._at(_b, _tx[0], _b["_t0"])
                    caps.append([_t0, _t0 + float(_tx[2] if len(_tx) > 2 else 1.2), _tx[1], "comic"])
        except Exception as _e:                   # never lose the captions over a comic word
            print("comic texts skipped:", _e)
    return caps


def captions(fdir, data):
    """Burn flash effects and captions into the rendered frames (in place)."""
    caps = data.get("captions") or []
    flashes = [e for e in (data.get("effects") or []) if e.get("kind") == "flash"]
    if not caps and not flashes:
        return
    fps = data["fps"]

    def one(f):
        t = (int(os.path.basename(f)[:-4]) - 1) / fps
        live = [c for c in caps if c[0] <= t + 1e-6 < c[1]]
        fa, fcol = _flash_alpha(flashes, t)
        if not live and fa <= 0:
            return
        img = Image.open(f).convert("RGBA")
        if fa > 0:
            img = Image.blend(img, Image.new("RGBA", img.size, fcol + (255,)), min(1.0, fa))
        if live:
            _draw_caps(img, live, t, fps)
        img.convert("RGB").save(f, compress_level=1)      # frames are temporary: fast PNG, same pixels

    from concurrent.futures import ThreadPoolExecutor   # PNG decode/encode release the GIL: use every core
    with ThreadPoolExecutor(max(1, min(12, (os.cpu_count() or 2)))) as ex:
        list(ex.map(one, sorted(glob.glob(os.path.join(fdir, "*.png")))))


def sheet(fdir, out, fps, per=None, cols=6, w=180):
    files = sorted(glob.glob(os.path.join(fdir, "*.png")))
    per = per or fps
    for s in range(0, len(files), per):
        chunk = files[s:s + per]
        tiles = []
        for f in chunk:
            im = cv2.imread(f)
            h = int(im.shape[0] * w / im.shape[1])
            im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
            n = int(os.path.basename(f)[:-4])
            bar = np.zeros((14, w, 3), np.uint8)
            cv2.putText(bar, "%d %.2fs" % (n, (n - 1) / fps), (2, 11), cv2.FONT_HERSHEY_PLAIN, 0.8, (80, 255, 255), 1)
            tiles.append(np.vstack([bar, im]))
        while len(tiles) % cols:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
        cv2.imwrite(os.path.join(out, "sheet_%02d.jpg" % (s // per + 1)), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])


def encode(fdir, mp4, fps):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(fdir, "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium", mp4], check=True)


def end_card(fdir, fps, n_picture, card):
    """Cut to black after frame n_picture and hold a title card (plan "end_card"). Frames past the picture are
    replaced. The text fades in after a beat of pure black, with a faint red glow. Returns the card length (s)."""
    from PIL import ImageFilter
    files = sorted(glob.glob(os.path.join(fdir, "*.png")))
    W, H = Image.open(files[0]).size
    for f in files[n_picture:]:
        os.remove(f)
    dur = float(card.get("dur", 2.0))
    delay, fade = float(card.get("delay", 0.3)), float(card.get("fade", 0.35))
    text = card.get("text", "TO BE CONTINUED...")
    font = None
    for p in (os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf"),
              os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf")):
        if os.path.exists(p):
            font = ImageFont.truetype(p, int(W * card.get("size", 0.072)))
            break
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    track = int(W * 0.006)
    widths = [d.textlength(ch, font=font) + track for ch in text]
    x = (W - sum(widths) + track) / 2
    y = H * card.get("y", 0.5)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    xx = x
    for ch, w in zip(text, widths):
        d.text((xx, y), ch, font=font, anchor="lm", fill=(255, 255, 255, 255))
        dg.text((xx, y), ch, font=font, anchor="lm", fill=(220, 30, 40, 255))
        xx += w
    glow = glow.filter(ImageFilter.GaussianBlur(W * 0.018))
    n = int(round(dur * fps))
    for k in range(n):
        t = k / fps
        a = 0.0 if t < delay else min(1.0, (t - delay) / max(1e-6, fade))
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        if a > 0:
            g = glow.copy()
            g.putalpha(g.getchannel("A").point(lambda v: int(v * 0.85 * a)))
            img.alpha_composite(g)
            tl = layer.copy()
            tl.putalpha(tl.getchannel("A").point(lambda v: int(v * a)))
            img.alpha_composite(tl)
        img.convert("RGB").save(os.path.join(fdir, "%04d.png" % (n_picture + k + 1)))
    return n / fps
