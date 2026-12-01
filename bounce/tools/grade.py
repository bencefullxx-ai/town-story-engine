"""Vivid colour grade applied to rendered frames (post, no re-render needed).

    python bounce/tools/grade.py <src_dir> <dst_dir> [--preset vivid] [--jobs N]

Target look (user references 2026-11-18): saturated, contrasty, warm-lit Roblox renders - bright colour that
reads instantly on a phone, never flat or washed. Order of operations, in display (sRGB) space:
  1. local contrast ("clarity"): luminance detail against a wide blur, so shapes separate from the background
  2. S-curve contrast pivoting on mid grey, with a slightly deeper black point
  3. vibrance: muted colours get a big chroma boost, already-strong colours a small one (no clipping skin/red)
  4. warmth on everything that is not sky-blue (warm subjects against a cool sky = complementary contrast)
"""
import argparse
import glob
import os
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

PRESETS = {
    # v2 (user 2026-11-18: "slightly brighter, slightly less contrast and saturation, don't change it a lot")
    "vivid": dict(clarity=0.35, clarity_sigma=0.022, contrast=0.30, black=0.012, gamma=0.93, vibrance=0.55,
                  sat=1.05, warm=0.04, shadow_cool=0.0, green_damp=0.3, green_warm=0.10),
    "vivid_v1": dict(clarity=0.45, clarity_sigma=0.022, contrast=0.42, black=0.025, gamma=1.0, vibrance=0.75,
                     sat=1.12, warm=0.05, shadow_cool=0.0, green_damp=0.3, green_warm=0.10),
    # suspense / horror stories (The Death Clock): cool, a little desaturated, deep blacks, soft vignette;
    # glowing things keep their colour because vibrance still lifts the strong hues a little
    "moody": dict(clarity=0.3, clarity_sigma=0.022, contrast=0.34, black=0.03, gamma=1.0, vibrance=0.25,
                  sat=0.9, warm=-0.03, shadow_cool=0.035, green_damp=0.35, green_warm=0.0, vignette=0.32),
    # whole stories whose mood changes (dark middle, warm ending): neutral, gentle contrast, soft vignette;
    # the set lighting (looks: gloom / alley / room_night / room_warm / day) carries the mood of each scene
    "cinematic": dict(clarity=0.32, clarity_sigma=0.022, contrast=0.31, black=0.018, gamma=0.96, vibrance=0.42,
                      sat=1.0, warm=0.01, shadow_cool=0.018, green_damp=0.3, green_warm=0.05, vignette=0.2),
    # DanBloxStory flashbacks ("twenty years ago"): warm, faded, softer contrast, lifted blacks, a sepia wash,
    # film grain and a heavier vignette; the story still reads (faces, signs) but it is clearly the past
    "flashback": dict(clarity=0.22, clarity_sigma=0.022, contrast=0.18, black=0.0, gamma=1.0, vibrance=0.1,
                      sat=0.62, warm=0.08, shadow_cool=0.0, green_damp=0.4, green_warm=0.1, vignette=0.42,
                      fade=0.07, tint=(1.0, 0.86, 0.66), tint_mix=0.22, grain=0.035),
    # Episode 003 "1986" (the reference's old-photo look): almost black and white, a brown sepia wash, lifted
    # blacks, strong grain and vignette: the past at a glance, faces and signs still readable
    "flashback_bw": dict(clarity=0.26, clarity_sigma=0.022, contrast=0.24, black=0.0, gamma=0.98, vibrance=0.0,
                         sat=0.12, warm=0.0, shadow_cool=0.0, green_damp=0.4, green_warm=0.0, vignette=0.5,
                         fade=0.09, tint=(1.0, 0.84, 0.6), tint_mix=0.42, grain=0.05),
}


def grade(rgb, p):
    """rgb float32 HxWx3 in 0..1 (sRGB) -> graded."""
    x = rgb
    L = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # 1. clarity
    sig = p["clarity_sigma"] * x.shape[1]
    blur = cv2.GaussianBlur(L, (0, 0), sig)
    Ln = np.clip(L + p["clarity"] * (L - blur) * (1 - np.abs(2 * L - 1)), 0, 1)
    x = x * ((Ln + 1e-4) / (L + 1e-4))[..., None]
    # 2. contrast S-curve + black point
    s = x * x * (3 - 2 * x)
    x = x + p["contrast"] * (s - x)
    x = (x - p["black"]) / (1 - p["black"])
    x = np.clip(x, 0, 1) ** p.get("gamma", 1.0)          # gamma < 1 lifts the mids (brighter, no clipping)
    # 3. vibrance + saturation
    L = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    mx, mn = x.max(2, keepdims=True), x.min(2, keepdims=True)
    sat = (mx - mn) / (mx + 1e-4)
    green = np.clip((x[..., 1:2] - np.maximum(x[..., 0:1], x[..., 2:3])) * 4, 0, 1)
    k = p["sat"] * (1 + p["vibrance"] * 4 * sat * (1 - sat)) - p["green_damp"] * green
    x = L + (x - L) * k
    x[..., 0:1] += p["green_warm"] * green * x[..., 1:2]          # grass toward yellow-green, like the refs
    # 4. warm the non-sky, cool the deep shadows a touch
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    sky = np.clip((b - np.maximum(r, g)) * 5, 0, 1)
    w = p["warm"] * (1 - sky) * np.clip(L[..., 0] * 2, 0, 1)
    x[..., 0] = r * (1 + w)
    x[..., 2] = b * (1 - w)
    sh = p["shadow_cool"] * np.clip(1 - L[..., 0] * 3, 0, 1)
    x[..., 2] += sh
    if p.get("tint"):                                             # a colour wash (sepia for the past)
        L1 = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
        x = x * (1 - p["tint_mix"]) + L1 * np.array(p["tint"], np.float32) * p["tint_mix"]
    if p.get("fade"):                                             # lifted, milky blacks
        x = p["fade"] + x * (1 - p["fade"])
    if p.get("grain"):                                            # film grain (fixed per frame size: steady)
        rng = np.random.default_rng(int(x.shape[0] * 7 + x.shape[1] + int(x.sum()) % 997))
        x = x + rng.normal(0, p["grain"], x.shape[:2]).astype(np.float32)[..., None]
    if p.get("vignette"):                                         # darker corners, centre untouched
        h, w_ = x.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w_].astype(np.float32)
        d = np.sqrt(((xx - w_ / 2) / (w_ / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.4142
        x *= (1 - p["vignette"] * np.clip((d - 0.35) / 0.65, 0, 1) ** 1.6)[..., None]
    return np.clip(x, 0, 1)


def _one(job):
    src, dst, preset = job
    im = cv2.imread(src, cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32) / 255
    out = grade(im, PRESETS[preset])
    cv2.imwrite(dst, (out[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def grade_files(pairs, preset="vivid", jobs=None):
    """pairs: (src, dst) or (src, dst, preset) (a beat with its own grade: plan beat "grade": "flashback")."""
    # threads, not processes: numpy/cv2 release the GIL, and this is safe to call from any script on Windows
    with ThreadPoolExecutor(jobs or max(1, (os.cpu_count() or 2) - 1)) as ex:
        list(ex.map(_one, [(pr[0], pr[1], pr[2] if len(pr) > 2 and pr[2] else preset) for pr in pairs]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--preset", default="vivid")
    ap.add_argument("--jobs", type=int, default=None)
    a = ap.parse_args()
    os.makedirs(a.dst, exist_ok=True)
    fs = sorted(glob.glob(os.path.join(a.src, "*.png")))
    grade_files([(f, os.path.join(a.dst, os.path.basename(f))) for f in fs], a.preset, a.jobs)
    print("graded", len(fs))
