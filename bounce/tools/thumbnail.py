"""A vertical thumbnail (1080x1920 PNG) from a frame of the finished video plus a big title in the caption style.

    python bounce/tools/thumbnail.py <video.mp4> <seconds> <out.png> "LINE ONE" "LINE TWO" [...]
    python bounce/tools/thumbnail.py <frame.png> 0 <out.png> "LINE ONE" ...    (a clean render: no captions)

The frame is taken from the video itself (captions included if any: pick a moment between words), slightly
brightened and saturated; the title sits in the top third: Fredoka Bold in golden yellow with a very thick black
outline (the Episode 002 caption look), the last line bigger and in white with a "$" glint.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf")


def font(size):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([700])
    except Exception:
        pass
    return f


def frame(video, t, out):
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ss", "%.3f" % t, "-i", video, "-frames:v", "1",
                    out], check=True)
    return Image.open(out).convert("RGB")


def title(img, lines, top=0.06):
    W, H = img.size
    d = ImageDraw.Draw(img)
    y = top * H
    for k, ln in enumerate(lines):
        last = k == len(lines) - 1
        size = int(W * (0.17 if last else 0.13))
        f = font(size)
        while d.textlength(ln, font=f) > W * 0.92 and size > 40:
            size -= 6
            f = font(size)
        w = d.textlength(ln, font=f)
        x = (W - w) / 2
        sw = max(8, size // 7)
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x + sw * 0.6, y + sw * 1.3), ln, font=f, fill=(0, 0, 0, 140), stroke_width=sw,
                                stroke_fill=(0, 0, 0, 140))
        img.paste(sh.filter(ImageFilter.GaussianBlur(sw * 0.9)), (0, 0), sh.filter(ImageFilter.GaussianBlur(sw * 0.9)))
        d = ImageDraw.Draw(img)
        d.text((x, y), ln, font=f, fill=(255, 255, 255) if last else (255, 236, 67), stroke_width=sw,
               stroke_fill=(0, 0, 0))
        y += size * 1.08
    return img


def main():
    video, t, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    lines = sys.argv[4:] or ["EVERY STEP", "COSTS $1"]
    if video.lower().endswith(".png"):                 # a clean frame (rendered without captions)
        img = Image.open(video).convert("RGB")
    else:
        tmp = out + ".frame.png"
        img = frame(video, t, tmp)
        os.remove(tmp)
    if img.size != (1080, 1920):
        img = img.resize((1080, 1920), Image.LANCZOS)
    img = ImageEnhance.Color(img).enhance(1.15)
    img = ImageEnhance.Brightness(img).enhance(1.04)
    img = title(img, lines)
    img.save(out, optimize=True)
    print("thumbnail ->", out, img.size)


if __name__ == "__main__":
    main()
