"""The house voice style: faster, brighter, more energetic voices for viral story Shorts (FFmpeg, CPU only).

Settings: settings.json "voice_style" (defaults in settings.py): {"speed": 1.15, "semitones": 2, "enabled": true}
(chosen 2026-11-30 from previews A 1.10x/+1, B 1.15x/+2, C 1.20x/+3: B).

    python make_video.py voice <name>              new episodes: the style is applied right after the voices are
                                                   made (style_clip), so staging and animation use the styled timing
    python make_video.py restyle <name> [--signature]   an episode already rendered: styled voice + the whole
                                                   video retimed by the same factor (every frame kept, no render),
                                                   effects / ambience moved, music stretched, remixed, checked
    python audio_tools/voice_style.py preview <name> [A=1.10,1 B=1.15,2 C=1.20,3]   short voice previews to compare
    python audio_tools/voice_style.py apply <in.wav> <out.wav> [--speed 1.15] [--semitones 2]

Speed and pitch are changed independently (rubberband, high-quality pitch, formants preserved so a higher voice
stays the same person instead of a chipmunk; short window = clear speech), then a clarity chain: low cut, less mud,
more presence and air, gentle de-essing, light compression, and loudness normalisation (two-pass: measure, then gain
+ true-peak limiter). The whole timeline scales by 1/speed: the chain's small fixed delay is measured (beeps) and
removed, so every word moves to exactly t / speed.
"""
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR = 48000
CLARITY = ("equalizer=f=250:t=q:w=1.0:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=3,highshelf=f=9000:g=2,deesser=i=0.35,"
           "acompressor=threshold=-20dB:ratio=2.5:attack=6:release=90:makeup=1.5")


def chain(speed=1.15, semitones=2.0):
    """the FFmpeg filter chain for one voice style (before loudness normalisation)."""
    return ("highpass=f=70,rubberband=tempo=%.4f:pitch=%.6f:formant=preserved:pitchq=quality:window=short,%s"
            % (speed, 2 ** (semitones / 12.0), CLARITY))


def _loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null",
                        "-"], capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)


def apply(src, dst, speed=1.15, semitones=2.0, lufs=-16.0, tp=-1.5, extra_in=None):
    """src -> dst (48 kHz mono 24-bit WAV): style chain, then gain to `lufs` and a true-peak limiter at `tp` dBTP.
    Returns dict(lufs, true_peak, seconds)."""
    tmp = dst + ".tmp.wav"
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-af", chain(speed, semitones), "-ar", str(SR), "-ac", "1",
           "-c:a", "pcm_f32le", tmp]
    subprocess.run(cmd, check=True)
    i, _ = _loudness(tmp)
    gain = (lufs - i) if i is not None and i > -70 else 0.0
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                    "volume=%.2fdB,alimiter=limit=%.4f:attack=3:release=50:level=disabled" % (gain, 10 ** (tp / 20)),
                    "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le", dst], check=True)
    os.remove(tmp)
    i2, p2 = _loudness(dst)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst],
                       capture_output=True, text=True)
    return dict(lufs=i2, true_peak=p2, seconds=round(float(r.stdout.strip()), 3))


def _measure(process, tmpdir, speed):
    """the exact time map new_t = a * t + b of any processing (a function src_wav, dst_wav), measured on beeps."""
    sys.path.insert(0, HERE)
    import voice_tools as V
    T = np.arange(1.0, 86.0, 5.0)
    x = np.zeros(int(88 * SR), np.float32)
    t = np.arange(int(0.03 * SR)) / SR
    for s0 in T:
        x[int(s0 * SR):int(s0 * SR) + len(t)] = 0.5 * np.sin(2 * np.pi * 440 * t)
    a_src, a_dst = os.path.join(tmpdir, "_beeps.wav"), os.path.join(tmpdir, "_beeps_out.wav")
    V.write24(a_src, x)
    process(a_src, a_dst)
    y = V.read(a_dst)
    os.remove(a_src)
    os.remove(a_dst)
    on, last = [], -10 ** 9
    for k in np.nonzero(np.abs(y) > 0.3 * np.abs(y).max())[0]:
        if k - last > SR * 0.5 / speed:
            on.append(k / SR)
        last = k
    a, b = np.polyfit(T[:len(on)], np.array(on[:len(T)]), 1)
    return float(a), float(b)


def time_map(speed=1.15, semitones=2.0, tmpdir=None):
    """the exact map new_t = a * t + b of the full voice style (chain + loudness), measured on beeps."""
    tmpdir = tmpdir or os.path.join(ROOT, "bounce", "clips")
    return _measure(lambda s_, d_: apply(s_, d_, speed, semitones), tmpdir, speed)


def _styled(src, dst, speed, semitones, tmpdir):
    """the style applied to src, then its fixed delay removed: word at t -> exactly t / speed. Returns the check."""
    sys.path.insert(0, HERE)
    import voice_tools as V
    r = apply(src, dst, speed, semitones)
    a, b = time_map(speed, semitones, tmpdir)
    if abs(a * speed - 1) > 3e-4:
        raise SystemExit("the voice style's timing is not linear (%.5f vs %.5f)" % (a, 1 / speed))
    y = V.read(dst)
    k = int(round(b * SR))
    y = y[k:] if k >= 0 else np.concatenate([np.zeros(-k, np.float32), y])
    V.write24(dst, y)
    r.update(delay_removed_ms=round(b * 1000, 1), speed_measured=round(1 / a, 5))
    return r


def settings_style():
    """the voice style from settings.json / settings.py defaults: (speed, semitones) or None when switched off."""
    sys.path.insert(0, ROOT)
    import settings
    st = settings.load().get("voice_style") or {}
    if not st or not st.get("enabled", True):
        return None
    return float(st.get("speed", 1.0)), float(st.get("semitones", 0.0))


def style_clip(clip, style=None):
    """NEW episodes (make_video.py voice calls this): the house style on audio/vo.wav and timings.json, once, before
    staging. The unstyled voice and timings are kept (vo_unstyled.wav, timings_unstyled.json) so a different style
    can be applied again later from the original."""
    import shutil
    style = style or settings_style()
    if not style:
        return None
    speed, semis = style
    want = dict(speed=speed, semitones=semis)
    tj = os.path.join(clip, "timings.json")
    tm = json.load(open(tj))
    if tm.get("voice_style") == want:
        return dict(already=True, **want)
    vo, vo_u = os.path.join(clip, "audio", "vo.wav"), os.path.join(clip, "audio", "vo_unstyled.wav")
    tj_u = os.path.join(clip, "timings_unstyled.json")
    if not tm.get("voice_style"):                       # a fresh voice from the TTS: keep the originals
        shutil.copyfile(vo, vo_u)
        shutil.copyfile(tj, tj_u)
    r = _styled(vo_u, vo, speed, semis, clip)
    json.dump(_scale_timings(json.load(open(tj_u)), 1.0 / speed, want), open(tj, "w"), indent=0)
    r.update(want)
    return r


def _scale_timings(tm, k, style):
    out = dict(tm)
    out["times"] = [[round(a * k, 3), round(b * k, 3)] for a, b in tm["times"]]
    out["duration"] = round(tm["duration"] * k, 3)
    if tm.get("lines"):
        out["lines"] = [dict(ln, t0=round(ln["t0"] * k, 3), t1=round(ln["t1"] * k, 3)) for ln in tm["lines"]]
    out["voice_style"] = style
    return out


def preview(name, variants):
    """A short excerpt of the episode's real voice track (the opening narration + a few characters) in every
    variant -> bounce/clips/<name>/voice_previews/<label>_<speed>x_+<st>st.wav, all at the same loudness."""
    sys.path.insert(0, HERE)
    import voice_tools as V
    clip = os.path.join(ROOT, "bounce", "clips", name)
    exp = os.path.join(clip, "voice_export")
    data = json.load(open(os.path.join(exp, "voice_timing.json")))
    vo = V.read(os.path.join(exp, data["stems"]["voices_only"]))
    ds = data["dialogues"]
    pick = []
    k = 0                                                # the opening: lines until ~12 s
    while k < len(ds) and ds[k]["end"] < 13.0:
        k += 1
    pick.append((0.0, ds[max(0, k - 1)]["end"] + 0.25))
    seen = {d["role"] for d in ds[:k]}
    for d in ds[k:]:                                     # one line for every voice not heard yet
        if d["role"] not in seen and d["duration"] > 2.0:
            pick.append((d["start"] - 0.2, d["end"] + 0.25))
            seen.add(d["role"])
    gap = np.zeros(int(0.45 * SR), np.float32)
    exc = np.concatenate([np.concatenate([vo[int(a * SR):int(b * SR)], gap]) for a, b in pick])
    out = os.path.join(clip, "voice_previews")
    os.makedirs(out, exist_ok=True)
    src = os.path.join(out, "_excerpt.wav")
    V.write24(src, exc / (np.abs(exc).max() + 1e-9) * 0.7)
    res = []
    for label, speed, st in variants:
        f = os.path.join(out, "%s_%.2fx_+%gst.wav" % (label, speed, st))
        r = apply(src, f, speed, st)
        r.update(file=f, label=label, speed=speed, semitones=st)
        res.append(r)
    os.remove(src)
    return dict(excerpt_seconds=round(len(exc) / SR, 2), parts=[(round(a, 2), round(b, 2)) for a, b in pick],
                roles=sorted(seen), previews=res)


def restyle_episode(name, style=None, soundtrack=None):
    """An episode that is ALREADY rendered: the styled voice on a timeline that is 1/speed long, and the existing
    video retimed by the same factor (container timestamps only: every frame kept, the picture is not re-encoded),
    so mouths, captions and cuts stay on the words. Effects and ambience move to t / speed (each sound at its natural
    speed), the music is stretched (pitch kept) so its sections stay on their scenes, then mix.py (ducking under the
    dialogue, same master). -> bounce/clips/<name>/<name>_final.mp4 + styled/ (timings.json, report.json, QC)."""
    from fractions import Fraction
    import shutil
    sys.path.insert(0, HERE)
    import voice_tools as V
    speed, semis = style or settings_style() or (1.15, 2.0)
    k = 1.0 / speed
    clip = os.path.join(ROOT, "bounce", "clips", name)
    video = os.path.join(clip, "out.mp4")
    fps, vdur = V._video_info(video)
    nfr = int(round(vdur * fps))
    fps2 = fps * speed
    total = nfr / fps2
    if total < 61.0:
        raise SystemExit("at %.2fx the video would be %.1f s: below the 61 s minimum" % (speed, total))
    suffix = "_signature" if soundtrack == "signature" else ""       # --signature: the same, with the signature
    work = os.path.join(clip, "styled" + suffix)                     # soundtrack instead of the episode's music
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(os.path.join(work, "audio"))
    plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
    tm = json.load(open(os.path.join(clip, "timings.json")))
    if tm.get("voice_style"):
        raise SystemExit("this episode's voice is already styled (%s)" % tm["voice_style"])
    print("1/5 voice: %.2fx speed, %+g semitones (formants kept), clarity, loudness" % (speed, semis), flush=True)
    vr = _styled(os.path.join(clip, "audio", "vo.wav"), os.path.join(work, "audio", "vo.wav"), speed, semis, work)

    import signature_music
    senv = signature_music.mix_env(work, total + 2.0 / SR, dict(plan, soundtrack=soundtrack) if soundtrack else plan)     # the signature soundtrack: a new bed for the
    srep = senv.pop("_report", None)                                 # new length (never stretched)
    mfile = None if senv else next(iter(sorted(glob.glob(os.path.join(clip, "audio", "music.*")))), None)
    mr = dict(signature_soundtrack=True, jumps=srep["jumps"], clicks=srep["clicks"]) if srep else None
    print("2/5 %s, effects and ambience moved to the new timeline" % (
        "signature soundtrack looped to the new length" if srep else "music stretched"), flush=True)
    if mfile:
        af = "rubberband=tempo=%.4f:pitchq=quality" % speed

        def stretch(src, dst):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ar", str(SR), dst], check=True)
        dst = os.path.join(work, "audio", "music.wav")
        stretch(mfile, dst)
        a, b = _measure(stretch, work, speed)
        y = V.read(dst)
        kk = int(round(b * SR))
        V.write24(dst, y[kk:] if kk >= 0 else np.concatenate([np.zeros(-kk, np.float32), y]))
        mr = dict(delay_removed_ms=round(b * 1000, 1), speed_measured=round(1 / a, 5))
    sfx = json.load(open(os.path.join(clip, "sfx.json"))) if os.path.exists(os.path.join(clip, "sfx.json")) else []
    sfx2 = [[round(e[0] * k, 4), e[1], e[2]] + ([round(e[3] * k, 4) if e[3] else None] if len(e) > 3 else [])
            for e in sfx]
    json.dump(sfx2, open(os.path.join(work, "sfx.json"), "w"))
    amb = json.load(open(os.path.join(clip, "amb.json"))) if os.path.exists(os.path.join(clip, "amb.json")) else []
    json.dump([[round(t0 * k, 4), round(t1 * k, 4), nm, d] for t0, t1, nm, d in amb],
              open(os.path.join(work, "amb.json"), "w"))
    print("3/5 mixing: dialogue on top, music ducked under it, same master", flush=True)
    menv = dict(os.environ, MUSIC_DB=str(plan.get("music_db", 21)), STEMS_DIR=os.path.join(work, "stems"))
    menv.update(senv)
    r = subprocess.run([sys.executable, os.path.join(HERE, "mix.py"), "%.6f" % (total + 2.0 / SR)], cwd=work,
                       capture_output=True, text=True, env=menv)
    if r.returncode != 0:
        raise SystemExit("the mix failed: " + r.stderr[-800:])
    mixinfo = json.loads(r.stdout.strip().splitlines()[-1])
    print("4/5 video retimed (%.4g -> %.4g fps, all %d frames kept, no re-encode) + new sound" % (fps, fps2, nfr),
          flush=True)
    # exact integer retiming: the stream's ticks x D in a time base 1/N where N / D = (its timescale) x speed, so
    # every frame lasts exactly 1 / fps2 (no rounding anywhere); the H.264 header gets the new frame rate too
    fast = os.path.join(work, "video_retimed.mp4")
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=time_base", "-of",
                        "csv=p=0", video], capture_output=True, text=True, check=True)
    tb = Fraction(r.stdout.strip())
    nd = (1 / tb) * Fraction(speed).limit_denominator(1000)
    N, D = nd.numerator, nd.denominator
    tick = Fraction(2 * fps2).limit_denominator(100000)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-map", "0:v:0", "-c:v", "copy", "-bsf:v",
                    "setts=pts=PTS*%d:dts=DTS*%d:duration=DURATION*%d:time_base=1/%d,h264_metadata=tick_rate=%d/%d"
                    % (D, D, D, N, tick.numerator, tick.denominator), "-video_track_timescale", str(N), fast],
                   check=True)
    final = os.path.join(clip, "%s_final%s.mp4" % (name, suffix))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", fast, "-i", os.path.join(work, "audio", "final_audio.wav"),
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-video_track_timescale", str(N), "-movflags", "+faststart", final], check=True)
    os.remove(fast)
    want = dict(speed=speed, semitones=semis)
    tm2 = _scale_timings(tm, k, want)
    json.dump(tm2, open(os.path.join(work, "timings.json"), "w"), indent=0)
    print("5/5 checking: picture, sync of every line and word, missing lines, clipping, quality control", flush=True)
    rep = verify_restyle(clip, video, final, work, tm, k, fps, fps2, nfr)
    rep.update(voice=vr, music=mr, mix=mixinfo, effects_moved=len(sfx2), ambience_beds_moved=len(amb),
               style=want, original_duration=round(vdur, 3))
    json.dump(rep, open(os.path.join(work, "report.json"), "w"), indent=1)
    return rep, final


def verify_restyle(clip, video, final, work, tm, k, fps, fps2, nfr):
    sys.path.insert(0, HERE)
    import voice_tools as V
    rep = {}
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
                        "stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,pix_fmt:format=duration",
                        "-of", "json", final], capture_output=True, text=True, check=True)
    info = json.loads(r.stdout)
    vs = [x for x in info["streams"] if x["codec_type"] == "video"][0]
    n_, d_ = (int(x) for x in vs["r_frame_rate"].split("/"))
    rep["format"] = dict(codec=vs["codec_name"], size="%sx%s" % (vs["width"], vs["height"]), fps=round(n_ / d_, 4),
                         frames=int(vs["nb_read_frames"]), duration=round(float(info["format"]["duration"]), 3),
                         expected_frames=nfr, expected_duration=round(nfr / fps2, 3))

    def frame_hashes(path):
        out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:v:0", "-f", "framemd5", "-"],
                             capture_output=True, text=True, check=True).stdout
        return [ln.rsplit(",", 1)[-1].strip() for ln in out.splitlines() if ln and not ln.startswith("#")]
    h0, h1 = frame_hashes(video), frame_hashes(final)
    rep["picture"] = dict(identical_frames=sum(a == b for a, b in zip(h0, h1)), frames=len(h1),
                          every_frame_identical=h0 == h1)
    # voice sync: same aligner on the original line and on the styled line; expected new time = k * original
    vo0 = V.read(os.path.join(clip, "audio", "vo.wav"))
    vo1 = V.read(os.path.join(work, "audio", "vo.wav"))
    lines, errs, missing, env_errs = [], [], [], []
    eb_all = V._env(vo1)
    eb_t = np.arange(len(eb_all)) * 0.01 + 0.005
    for i, ln in enumerate(tm.get("lines") or []):
        toks = tm["words"][ln["w0"]:ln["w1"] + 1]
        a0 = max(0.0, ln["t0"] - 0.25)
        ref = V._words_at(vo0[int(a0 * SR):int((ln["t1"] + 0.25) * SR)], a0, toks)
        b0 = max(0.0, k * ln["t0"] - 0.25)
        new = V._words_at(vo1[int(b0 * SR):int((k * ln["t1"] + 0.25) * SR)], b0, toks)
        e = [abs(n[0] - k * o[0]) for o, n in zip(ref, new) if o and n]
        found = sum(1 for n in new if n)
        # the envelope of the whole line, original time-scaled by k, against the styled line (10 ms steps)
        seg = vo0[int(a0 * SR):int((ln["t1"] + 0.25) * SR)]
        ea = V._env(seg)
        ta = np.arange(len(ea)) * 0.01 + 0.005                 # frame centres
        best, lag = -2.0, 0.0
        for L in np.arange(-0.15, 0.15001, 0.005):
            g = np.interp(k * (a0 + ta) + L, eb_t, eb_all)
            v = float(np.corrcoef(ea, g)[0, 1])
            if v > best:
                best, lag = v, float(L)
        env_errs.append(abs(lag))
        level = V.db(vo1[int(k * ln["t0"] * SR):int(k * ln["t1"] * SR)])
        # present = the line's own sound pattern is there, at a normal level (the word aligner cannot read every
        # voice: e.g. a high child voice, so it only measures word timing where it can)
        if best < 0.9 or level < -40:
            missing.append("D%02d" % (i + 1))
        errs += e
        lines.append(dict(id="D%02d" % (i + 1), speaker=ln["speaker"], start=round(k * ln["t0"], 3),
                          words_found="%d/%d" % (found, len(toks)), line_offset_ms=round(lag * 1000),
                          envelope_match=round(best, 3), level_db=round(level, 1),
                          worst_word_ms=round(max(e) * 1000) if e else None,
                          median_word_ms=round(float(np.median(e)) * 1000) if e else None))
    rep["voice_sync"] = dict(lines=len(lines), missing_lines=missing, lines_present=len(lines) - len(missing),
                             min_envelope_match=round(min(l["envelope_match"] for l in lines), 3) if lines else None,
                             words_checked=len(errs),
                             median_word_error_ms=round(float(np.median(errs)) * 1000, 1) if errs else None,
                             p95_word_error_ms=round(float(np.percentile(errs, 95)) * 1000, 1) if errs else None,
                             worst_line_offset_ms=round(max(env_errs) * 1000) if env_errs else None,
                             one_frame_ms=round(1000 / fps2, 1), per_line=lines)
    # captions are drawn in the frames: frame j now shows at j / fps2 = (j / fps) * k, so a caption that appeared
    # with its word at t now appears at k * t, exactly where the styled word is
    rep["captions"] = dict(method="burned into the frames, retimed with the picture", words=len(tm["words"]),
                           max_caption_vs_word_shift_ms=0.0)
    fa = V.read(os.path.join(work, "audio", "final_audio.wav"))
    rep["clipping"] = dict(clipped_samples=int(np.sum(np.abs(fa) >= 0.999)),
                           peak_dbfs=round(float(20 * np.log10(float(np.abs(fa).max()) + 1e-9)), 2))
    q = subprocess.run([sys.executable, os.path.join(ROOT, "bounce", "tools", "qc.py"), clip, "--video", final,
                        "--out", work, "--timescale", "%.6f" % (1.0 / k)], capture_output=True, text=True)
    rep["qc"] = dict(passed=q.returncode == 0, lines=[l.strip() for l in q.stdout.splitlines() if l.strip()])
    return rep


def main(argv):
    if len(argv) >= 2 and argv[0] == "preview":
        vs = []
        for v in (argv[2:] or ["A=1.10,1", "B=1.15,2", "C=1.20,3"]):
            label, rest = v.split("=")
            sp, st = rest.split(",")
            vs.append((label, float(sp), float(st)))
        print(json.dumps(preview(argv[1], vs), indent=1))
        return 0
    if len(argv) >= 2 and argv[0] == "restyle":
        rep, final = restyle_episode(argv[1], soundtrack="signature" if "--signature" in argv else None)
        print(json.dumps({k: v for k, v in rep.items() if k != "voice_sync"}, indent=1))
        vs = rep["voice_sync"]
        print(json.dumps({k: v for k, v in vs.items() if k != "per_line"}, indent=1))
        for l in vs["per_line"]:
            print("  %(id)s %(speaker)-8s at %(start)6.2f s  sound match %(envelope_match)s, offset %(line_offset_ms)s ms"
                  " | words read %(words_found)s, median/worst %(median_word_ms)s/%(worst_word_ms)s ms" % l)
        print("final video ->", final)
        return 0 if (rep["qc"]["passed"] and rep["picture"]["every_frame_identical"]
                     and not vs["missing_lines"]) else 1
    if len(argv) >= 3 and argv[0] == "apply":
        sp = float(argv[argv.index("--speed") + 1]) if "--speed" in argv else 1.15
        st = float(argv[argv.index("--semitones") + 1]) if "--semitones" in argv else 2.0
        print(json.dumps(apply(argv[1], argv[2], sp, st)))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
