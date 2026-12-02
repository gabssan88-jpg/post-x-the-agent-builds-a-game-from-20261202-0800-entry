#!/usr/bin/env python3
"""Render the non-gameplay scenes of the Stack the Moon video.

Scenes (1080x1920, 15 fps PNG sequences the ffmpeg step assembles):
  A hook   45 frames  "ONE PROMPT. ONE GAME." over a stacking tower
  B prompt 75 frames  the one-sentence prompt typed into a chat card
  C code   82 frames  real lines from game.html scrolling in an editor
  E finale 45 frames  the finished tower + "built from one prompt"
Also writes finale_bg.png (end-card backdrop) and audio.wav (synth pad,
drop blips synced to the game's own drop log, PERFECT chimes).
"""
import math
import os
import re
import struct
import wave

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
FPS = 15
GAME_START = (45 + 75 + 82) / FPS          # 13.4667 s
DROPS = [  # from the game's own ?debug drop log
    (1.058, True), (2.114, True), (3.141, False), (4.100, True),
    (4.993, True), (5.850, True), (6.720, False), (7.552, True),
    (8.352, True),
]
TOTAL_S = GAME_START + 145 / FPS + 45 / FPS + 4.5

FDIR = "/usr/share/fonts/truetype/dejavu"
def font(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)

BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
MONO = lambda s: font("DejaVuSansMono.ttf", s)
MONOB = lambda s: font("DejaVuSansMono-Bold.ttf", s)

PALETTE = [(255, 93, 143), (255, 184, 77), (77, 208, 166), (93, 185, 255),
           (177, 140, 255), (255, 122, 92), (110, 231, 255), (255, 143, 179),
           (255, 216, 77)]


def bg():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)],
               fill=(int(7 + 19 * k), int(11 + 22 * k), int(29 + 51 * k)))
    # seeded stars + moon, echoing the game's sky
    seed = 20261203
    for _ in range(130):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % W
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 1350
        r = 2 + seed % 3
        d.ellipse([x, y, x + r, y + r], fill=(223, 232, 255))
    d.ellipse([788, 132, 974, 318], fill=(255, 237, 184))
    d.ellipse([830, 180, 862, 212], fill=(245, 217, 143))
    d.ellipse([906, 244, 930, 268], fill=(245, 217, 143))
    return img


def center_text(d, y, text, fnt, fill):
    w = d.textlength(text, font=fnt)
    d.text(((W - w) / 2, y), text, font=fnt, fill=fill)
    return w


def save(img, folder, i):
    os.makedirs(os.path.join(HERE, folder), exist_ok=True)
    img.save(os.path.join(HERE, folder, f"{i:03d}.png"))


def ease(k):
    return 1 - (1 - k) ** 3


# ---------------- Scene A: hook ----------------
def scene_a():
    base = bg()
    for i in range(45):
        img = base.copy()
        d = ImageDraw.Draw(img, "RGBA")
        # tower stacking up from the bottom
        n = min(7, 1 + i // 6)
        bw, bh, x0, yb = 450, 66, W // 2 - 225, 1560
        d.rounded_rectangle([x0, yb, x0 + bw, yb + bh], 14, fill=(58, 68, 112))
        for k in range(n):
            y = yb - (k + 1) * bh
            d.rounded_rectangle([x0, y, x0 + bw, y + bh - 6], 14, fill=PALETTE[k])
            d.rounded_rectangle([x0 + 10, y + 8, x0 + bw - 10, y + 22], 7,
                                fill=(255, 255, 255, 70))
        # headline pops
        if i >= 4:
            k = ease(min(1, (i - 4) / 5))
            size = int(118 * (0.7 + 0.3 * k))
            center_text(d, 470, "ONE PROMPT.", BOLD(size), (255, 255, 255))
        if i >= 16:
            k = ease(min(1, (i - 16) / 5))
            size = int(118 * (0.7 + 0.3 * k))
            center_text(d, 620, "ONE GAME.", BOLD(size), (255, 216, 77))
        if i >= 26:
            a = int(255 * min(1, (i - 26) / 6))
            center_text(d, 790, "watch my AI agent build it", SANS(52),
                        (200, 214, 255, a))
        save(img, "sceneA", i)


# ---------------- Scene B: the prompt ----------------
PROMPT_LINES = [
    "Build a tiny browser game:",
    "one tap drops a sliding block.",
    "Stack it perfectly, chase the",
    "combo, reach the moon.",
]

def scene_b():
    base = bg()
    full = "\n".join(PROMPT_LINES)
    for i in range(75):
        img = base.copy()
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([70, 430, W - 70, 1330], 36,
                            fill=(17, 22, 46, 255), outline=(93, 185, 255), width=3)
        d.text((120, 480), "PROMPT", font=BOLD(46), fill=(255, 93, 143))
        d.text((120, 545), "one sentence, typed once", font=SANS(34),
               fill=(160, 175, 220))
        # typing reveal
        chars = 0
        if i > 6:
            chars = int(len(full) * min(1, (i - 6) / 42))
        shown = full[:chars]
        y = 640
        for line in shown.split("\n"):
            d.text((120, y), line, font=MONO(43), fill=(235, 240, 255))
            y += 62
        if i <= 48 and i % 10 < 6:  # blinking cursor
            last = shown.split("\n")[-1]
            cx = 120 + d.textlength(last, font=MONO(43))
            d.rectangle([cx + 4, y - 56, cx + 12, y - 8], fill=(255, 216, 77))
        # agent reply
        if i >= 52:
            a = int(255 * min(1, (i - 52) / 5))
            d.rounded_rectangle([120, 1030, W - 120, 1210], 24,
                                fill=(35, 46, 96, a))
            dots = "." * (1 + (i // 5) % 3)
            d.text((160, 1062), "agent: On it — building", font=BOLD(42),
                   fill=(255, 255, 255, a))
            d.text((160, 1124), f"Stack the Moon{dots}", font=BOLD(42),
                   fill=(255, 216, 77, a))
        if i >= 60:
            center_text(d, 1420, "one sentence in.", BOLD(56), (255, 255, 255))
        save(img, "sceneB", i)


# ---------------- Scene C: real code ----------------
def scene_c():
    with open(os.path.join(HERE, "game.html"), encoding="utf-8") as fh:
        html = fh.read()
    script = re.search(r"<script>(.*?)</script>", html, re.S).group(1)
    lines = [ln.rstrip() for ln in script.strip().split("\n")]
    total = len(lines)
    base = bg()
    view = 17
    for i in range(82):
        img = base.copy()
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([50, 300, W - 50, 1470], 30,
                            fill=(10, 13, 30, 255), outline=(90, 105, 170), width=3)
        d.text((95, 335), "game.html", font=BOLD(42), fill=(255, 255, 255))
        d.text((W - 420, 342), "agent writing...", font=SANS(34),
               fill=(160, 175, 220))
        prog = i / 81
        start = int(prog * max(0, total - view - 6))
        hl = start + view - 3
        y = 420
        for j in range(view):
            idx = start + j
            if idx >= total:
                break
            ln = lines[idx][:44]
            if idx == hl:
                d.rounded_rectangle([80, y - 4, W - 80, y + 46], 8,
                                    fill=(45, 58, 120, 255))
            d.text((95, y), f"{idx + 1:3d}", font=MONO(30), fill=(110, 125, 175))
            color = (125, 141, 179) if ln.lstrip().startswith("//") else (219, 228, 255)
            d.text((175, y), ln, font=MONO(30), fill=color)
            y += 56
        # progress bar + count
        written = min(total, start + view)
        d.rounded_rectangle([95, 1400, W - 95, 1422], 10, fill=(40, 48, 90))
        d.rounded_rectangle([95, 1400, 95 + (W - 190) * written / total, 1422], 10,
                            fill=(77, 208, 166))
        center_text(d, 1540, f"real code — {written} of {total} lines written",
                    BOLD(48), (255, 255, 255))
        center_text(d, 1620, "no mockup. this exact file plays next.",
                    SANS(42), (200, 214, 255))
        save(img, "sceneC", i)
    return total


# ---------------- Scene E: finale ----------------
def scene_e():
    last = Image.open(os.path.join(HERE, "frames", "f144.png")).resize((W, H),
                        Image.LANCZOS)
    last.save(os.path.join(HERE, "finale_bg.png"))
    for i in range(45):
        img = last.copy()
        d = ImageDraw.Draw(img, "RGBA")
        # Text sits in the empty sky between the score and the tower top,
        # on a soft dark pill so the tower stays bright underneath.
        if i >= 3:
            k = min(1, (i - 3) / 8)
            d.rounded_rectangle([60, 720, W - 60, 1130], 36,
                                fill=(7, 11, 29, int(165 * k)))
            center_text(d, 765, "STACK THE MOON", BOLD(92), (255, 237, 184))
        if i >= 10:
            center_text(d, 895, "built from one prompt", SANS(56),
                        (255, 255, 255))
        if i >= 18:
            center_text(d, 1005, "Build yours on make.fun", BOLD(60),
                        (255, 93, 143))
        save(img, "sceneE", i)


# ---------------- Audio ----------------
def audio():
    sr = 44100
    n = int(TOTAL_S * sr)
    buf = [0.0] * n

    def add(t0, dur, fn, amp):
        s0 = int(t0 * sr)
        for j in range(int(dur * sr)):
            if 0 <= s0 + j < n:
                buf[s0 + j] += amp * fn(j / sr) * math.exp(-3.2 * j / (dur * sr))

    # soft pad under everything until the end card
    pad_end = GAME_START + 145 / FPS + 45 / FPS
    for j in range(int(pad_end * sr)):
        t = j / sr
        trem = 0.75 + 0.25 * math.sin(2 * math.pi * 0.18 * t)
        buf[j] += 0.045 * trem * (
            math.sin(2 * math.pi * 220 * t) + math.sin(2 * math.pi * 261.63 * t)
            + math.sin(2 * math.pi * 329.63 * t)) / 3
    # hook pops
    add(4 / FPS, 0.18, lambda t: math.sin(2 * math.pi * 520 * t), 0.16)
    add(16 / FPS, 0.22, lambda t: math.sin(2 * math.pi * 780 * t), 0.18)
    # drop blips + PERFECT chimes, synced to the game's drop log
    for dt_, perfect in DROPS:
        t0 = GAME_START + dt_
        if perfect:
            add(t0, 0.3, lambda t: math.sin(2 * math.pi * 880 * t)
                + 0.6 * math.sin(2 * math.pi * 1318 * t), 0.15)
        else:
            add(t0, 0.25, lambda t: math.sin(2 * math.pi * 300 * t), 0.14)
    # finale swell + end-card chime
    fin = GAME_START + 145 / FPS
    add(fin + 0.2, 1.6, lambda t: math.sin(2 * math.pi * 440 * t)
        + 0.7 * math.sin(2 * math.pi * 554 * t)
        + 0.7 * math.sin(2 * math.pi * 659 * t), 0.10)
    add(fin + 3.0 + 1.43, 0.8, lambda t: math.sin(2 * math.pi * 1046 * t), 0.12)

    peak = max(0.001, max(abs(v) for v in buf))
    scale = 0.85 / peak
    with wave.open(os.path.join(HERE, "audio.wav"), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        frames = b"".join(struct.pack("<h", int(max(-1, min(1, v * scale)) * 32767))
                           for v in buf)
        wf.writeframes(frames)


if __name__ == "__main__":
    scene_a(); print("sceneA done")
    scene_b(); print("sceneB done")
    total = scene_c(); print(f"sceneC done ({total} code lines)")
    scene_e(); print("sceneE done")
    audio(); print(f"audio done ({TOTAL_S:.2f}s)")
