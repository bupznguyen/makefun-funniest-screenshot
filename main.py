#!/usr/bin/env python3
"""Funniest Screenshot On Your Phone — make.fun entry.

Draws a phone screenshot of a family group chat where autocorrect
turns a mundane dinner instruction into a small domestic emergency.
Runs with no network; writes one PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png). Python stdlib + Pillow only.
"""

import os
import stat

from PIL import Image, ImageDraw, ImageFont

W, H = 540, 1024

# --- palette (iMessage look) -------------------------------------------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
INK = (28, 28, 30)
BLUE = (0, 122, 255)
BLUE_DARK = (10, 100, 230)
GRAY_BUBBLE = (233, 233, 235)
GRAY_TEXT = (142, 142, 147)
GRAY_LINE = (198, 198, 200)
GRAY_BG = (242, 242, 247)
GREEN_AVATAR = (52, 199, 89)
ORANGE_AVATAR = (255, 149, 0)
PLACEHOLDER = (142, 142, 147)

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REG
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def bubble(draw, x, y, lines, fnt, side, max_w=392):
    """Draw one chat bubble; return its bottom y."""
    line_h = int(fnt.size * 1.28)
    pad_x, pad_y = 16, 11
    text_w = max(draw.textlength(line, font=fnt) for line in lines)
    bw = int(text_w) + pad_x * 2
    bh = line_h * len(lines) + pad_y * 2
    if side == "left":
        x0, x1 = 16, 16 + bw
    else:
        x1, x0 = W - 16, W - 16 - bw
    fill = GRAY_BUBBLE if side == "left" else BLUE
    draw.rounded_rectangle([x0, y, x1, y + bh], radius=19, fill=fill)
    color = INK if side == "left" else WHITE
    ty = y + pad_y
    for line in lines:
        draw.text((x0 + pad_x, ty), line, font=fnt, fill=color)
        ty += line_h
    return y + bh


def check_marks(draw, x, y, color, size=10):
    """Two small Delivered-style check marks, spaced apart."""
    for dx in (0, size + 5):
        draw.line(
            [(x + dx, y + size * 0.55), (x + dx + size * 0.35, y + size),
             (x + dx + size, y)],
            fill=color, width=2,
        )


def status_bar(draw):
    draw.text((28, 12), "9:41", font=font(24, bold=True), fill=INK)
    # signal bars
    bx = W - 148
    for i, h in enumerate((6, 10, 14, 18)):
        draw.rectangle([bx + i * 7, 34 - h, bx + i * 7 + 4, 34], fill=INK)
    draw.text((bx + 34, 12), "5G", font=font(20, bold=True), fill=INK)
    # wifi: concentric arcs fanning upward from a dot below them
    cx, cy = bx + 82, 34
    for r in (15, 10, 5):
        draw.arc([cx - r, cy - r, cx + r, cy + r], start=200, end=340,
                 fill=INK, width=2)
    draw.ellipse([cx - 2, cy - 3, cx + 2, cy + 1], fill=INK)
    # battery
    draw.rounded_rectangle([W - 44, 16, W - 16, 32], radius=4,
                           outline=GRAY_TEXT, width=2)
    draw.rectangle([W - 14, 21, W - 11, 27], fill=GRAY_TEXT)
    draw.rectangle([W - 41, 19, W - 21, 29], fill=INK)


def header(draw):
    y0 = 44
    # back chevron
    draw.line([(30, y0 + 32), (18, y0 + 20), (30, y0 + 8)],
              fill=BLUE, width=4)
    # avatar circles: Mom (green M) and Dad (orange D), overlapping
    for cx, ch, col in ((252, "M", GREEN_AVATAR), (282, "D", ORANGE_AVATAR)):
        draw.ellipse([cx - 17, y0 + 9, cx + 17, y0 + 43], fill=col)
        tw = draw.textlength(ch, font=font(22, bold=True))
        draw.text((cx - tw / 2, y0 + 13), ch, font=font(22, bold=True),
                  fill=WHITE)
    draw.text((W // 2 - 34, y0 + 46), "Family", font=font(22, bold=True),
              fill=INK)
    sub = "Mom, Dad, You"
    tw = draw.textlength(sub, font=font(17))
    draw.text((W // 2 - tw / 2, y0 + 72), sub, font=font(17),
              fill=GRAY_TEXT)
    # video camera icon, right side
    draw.rounded_rectangle([W - 62, y0 + 20, W - 34, y0 + 40], radius=4,
                           outline=BLUE, width=2)
    draw.polygon([(W - 34, y0 + 25), (W - 22, y0 + 30), (W - 34, y0 + 35)],
                 fill=BLUE)
    draw.line([(16, y0 + 96), (W - 16, y0 + 96)], fill=GRAY_LINE, width=1)


def timestamp(draw, y, text):
    fnt = font(18)
    tw = draw.textlength(text, font=fnt)
    draw.text((W // 2 - tw / 2, y), text, font=fnt, fill=GRAY_TEXT)
    return y + 30


def name_label(draw, y, name):
    draw.text((30, y), name, font=font(17), fill=GRAY_TEXT)
    return y + 24


def input_bar(draw):
    y0 = H - 118
    draw.line([(0, y0), (W, y0)], fill=GRAY_LINE, width=1)
    # camera icon
    draw.ellipse([24, y0 + 22, 52, y0 + 50], outline=GRAY_TEXT, width=2)
    draw.ellipse([32, y0 + 30, 44, y0 + 42], outline=GRAY_TEXT, width=2)
    # text field
    draw.rounded_rectangle([64, y0 + 14, W - 64, y0 + 58], radius=22,
                           outline=GRAY_LINE, width=1)
    draw.text((82, y0 + 26), "iMessage", font=font(22), fill=PLACEHOLDER)
    # send arrow (blue circle, up arrow)
    cx, cy = W - 38, y0 + 36
    draw.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=BLUE)
    draw.line([(cx, cy + 8), (cx, cy - 8)], fill=WHITE, width=3)
    draw.line([(cx - 6, cy - 2), (cx, cy - 8), (cx + 6, cy - 2)],
              fill=WHITE, width=3)
    # home indicator
    draw.rounded_rectangle([W // 2 - 67, H - 14, W // 2 + 67, H - 9],
                           radius=3, fill=INK)


def main():
    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)

    status_bar(draw)
    header(draw)

    f_msg = font(25)
    y = 44 + 108  # below header

    y = timestamp(draw, y, "Today  9:12 AM")
    y = name_label(draw, y, "Mom")
    y = bubble(draw, 16, y,
               wrap(draw, "Put the chicken in the oven at 5, I'm stuck at work",
                    f_msg, 392 - 32), f_msg, "left") + 10
    y = name_label(draw, y, "Dad")
    y = bubble(draw, 16, y, wrap(draw, "On it", f_msg, 392 - 32),
               f_msg, "left") + 10
    y = bubble(draw, 16, y, wrap(draw, "ok", f_msg, 392 - 32),
               f_msg, "right") + 26

    y = timestamp(draw, y, "9:41 AM")
    y = bubble(draw, 16, y,
               wrap(draw, "Done. The children are in the oven.",
                    f_msg, 392 - 32), f_msg, "right") + 8
    # Delivered + ticks under the punchline bubble
    d = "Delivered"
    f_small = font(18)
    tw = draw.textlength(d, font=f_small)
    dx = W - 16 - tw - 31
    draw.text((dx, y), d, font=f_small, fill=GRAY_TEXT)
    check_marks(draw, W - 16 - 25, y + 4, GRAY_TEXT)
    y += 30

    y = name_label(draw, y, "Mom")
    y = bubble(draw, 16, y, wrap(draw, "THE WHAT", f_msg, 392 - 32),
               f_msg, "left") + 10
    y = bubble(draw, 16, y,
               wrap(draw, "CHICKEN. I meant CHICKEN.", f_msg, 392 - 32),
               f_msg, "right") + 10
    y = name_label(draw, y, "Dad")
    y = bubble(draw, 16, y,
               wrap(draw, "I'm driving home right now", f_msg, 392 - 32),
               f_msg, "left") + 10

    input_bar(draw)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    os.chmod(path, 0o644)
    print(f"wrote {path} ({W}x{H}, {os.path.getsize(path)} bytes)")


if __name__ == "__main__":
    main()
