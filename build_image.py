#!/usr/bin/env python3
"""Build entry.png: one image summing up Thursday 3 December 2026's world news.

Draws a 1024x1024 newspaper-style front page with PIL: a header naming
the day, one lead story and four more panels, each with a simple drawn
icon, a short headline and a one-line factual summary, plus an
"also today" strip. Every story was verified against a reputable
news source on 3 December 2026 (see SOURCES below); nothing here is
invented, hyped or speculative.

Run: python3 build_image.py   (writes entry.png next to this script)
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

W = H = 1024

PAPER = (250, 246, 238)      # warm off-white
CARD = (255, 255, 255)
INK = (22, 33, 63)           # navy ink
NAVY = (22, 33, 63)
GOLD = (201, 162, 39)
MUTED = (90, 96, 110)
BORDER = (222, 214, 196)
STRIP_BG = (233, 227, 212)

# Stories verified 3 Dec 2026 (event or first report that day, any timezone).
# SOURCES:
#  1. US Senate passes Epstein Files Transparency Act II unanimously,
#     sending it to Trump -- CNN/AP/Al Jazeera, 2-3 Dec 2026
#     https://www.cnn.com/2026/12/02/politics/senate-epstein-files-bill-trump
#  2. Kim Jong Un heads home after first state visit to China; Xi and Kim
#     agree to tighten ties -- Yonhap via Free Malaysia Today, 3 Dec 2026
#     https://www.freemalaysiatoday.com/category/highlight/2026/12/03/n-korea-s-kim-heads-home-after-major-state-visit-to-china
#  3. Trump clears Syria for US military aid (Federal Register, 2 Dec;
#     reported 3 Dec) -- Reuters, 2 Dec 2026
#     https://www.reuters.com/world/middle-east/trump-clears-syria-receive-us-military-assistance-latest-step-towards-2026-12-02/
#  4. India's Lok Sabha votes to expand parliament to 850 seats, a third
#     reserved for women; Rajya Sabha vote due 3 Dec -- Mathrubhumi/Scroll
#     https://english.mathrubhumi.com/news/india/delimitation-bill-what-happens-next-process-explained-u0mw64ou
#  5. PNG parliament rejects Bougainville independence bid, 81-25 --
#     Al Jazeera / PINA, 2-3 Dec 2026
#     https://www.aljazeera.com/amp/news/2026/12/2/papua-new-guinea-rejects-bougainvilles-bid-for-independence
#  Also: Haiti reopens main public hospital after gang closure (NBC, 2 Dec)
#     https://ground.news/article/haiti-opens-new-public-hospital-in-major-triumph-over-violent-gangs
#     California storm floods, one dead (AFP/The Sun, 2 Dec)
#     https://www.the-sun.com/news/17385831/mandatory-evacuations-flash-flood-los-angeles/

LEAD = {
    "tag": "USA · POLITICS",
    "color": (31, 78, 121),
    "headline": "Senate sends Epstein bill to Trump",
    "summary": "Unanimous vote lets victims sue for withheld files. "
               "House passed it 419-4 on Tuesday.",
    "detail": "",
    "icon": "capitol",
}

STORIES = [
    {
        "tag": "CHINA · DIPLOMACY",
        "color": (176, 58, 46),
        "headline": "Kim ends China state visit",
        "summary": "Xi and Kim agree to tighten ties in Beijing.",
        "detail": "First such visit since 1982.",
        "icon": "train",
    },
    {
        "tag": "SYRIA · DEFENSE",
        "color": (125, 90, 41),
        "headline": "Trump clears military aid for Syria",
        "summary": "Damascus now eligible for arms and training.",
        "detail": "No arms transfers specified yet.",
        "icon": "shield",
    },
    {
        "tag": "INDIA · PARLIAMENT",
        "color": (46, 125, 50),
        "headline": "India votes to expand parliament",
        "summary": "Lower house backs 850 seats; third for women.",
        "detail": "Rajya Sabha votes today.",
        "icon": "parliament",
    },
    {
        "tag": "PACIFIC · INDEPENDENCE",
        "color": (14, 124, 123),
        "headline": "Bougainville independence rejected",
        "summary": "MPs vote 81-25 against ratifying 2019 referendum.",
        "detail": "97.7% backed it in 2019.",
        "icon": "ballot",
    },
]

FOOTER = "ALSO TODAY:  Haiti reopens main hospital  ·  California storm floods, one dead"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def star_points(cx, cy, r_outer, r_inner, points=5):
    pts = []
    for i in range(points * 2):
        r = r_outer if i % 2 == 0 else r_inner
        a = -math.pi / 2 + i * math.pi / points
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_icon(d, kind, x, y, s, color):
    """Draw a simple geometric icon in the box (x, y, s, s)."""
    if kind == "capitol":
        # Dome + columns + base.
        d.pieslice([x + s * 0.28, y + s * 0.05, x + s * 0.72, y + s * 0.55],
                   180, 360, fill=color)
        d.rectangle([x + s * 0.30, y + s * 0.30, x + s * 0.70, y + s * 0.38],
                    fill=color)
        d.line([x + s * 0.50, y, x + s * 0.50, y + s * 0.06], fill=color, width=4)
        for i in range(4):
            cx = x + s * (0.20 + i * 0.20)
            d.rectangle([cx, y + s * 0.42, cx + s * 0.07, y + s * 0.78],
                        fill=color)
        d.rectangle([x + s * 0.12, y + s * 0.78, x + s * 0.88, y + s * 0.88],
                    fill=color)
        d.rectangle([x + s * 0.06, y + s * 0.88, x + s * 0.94, y + s * 0.96],
                    fill=color)
    elif kind == "train":
        # Front of a train: body, windshield, windows, stripe, wheels.
        d.rounded_rectangle([x + s * 0.08, y + s * 0.10, x + s * 0.92, y + s * 0.82],
                            radius=int(s * 0.10), fill=color)
        d.rounded_rectangle([x + s * 0.20, y + s * 0.20, x + s * 0.80, y + s * 0.42],
                            radius=int(s * 0.06), fill=PAPER)
        d.rectangle([x + s * 0.20, y + s * 0.50, x + s * 0.42, y + s * 0.64],
                    fill=PAPER)
        d.rectangle([x + s * 0.58, y + s * 0.50, x + s * 0.80, y + s * 0.64],
                    fill=PAPER)
        d.ellipse([x + s * 0.22, y + s * 0.80, x + s * 0.38, y + s * 0.96],
                  fill=INK)
        d.ellipse([x + s * 0.62, y + s * 0.80, x + s * 0.78, y + s * 0.96],
                  fill=INK)
        d.line([x + s * 0.08, y + s * 0.46, x + s * 0.92, y + s * 0.46],
               fill=GOLD, width=5)
    elif kind == "shield":
        # Shield outline with a star.
        d.polygon([(x + s * 0.50, y + s * 0.06), (x + s * 0.90, y + s * 0.18),
                   (x + s * 0.90, y + s * 0.52), (x + s * 0.50, y + s * 0.94),
                   (x + s * 0.10, y + s * 0.52), (x + s * 0.10, y + s * 0.18)],
                  fill=color)
        d.polygon(star_points(x + s * 0.50, y + s * 0.42, s * 0.22, s * 0.09),
                  fill=PAPER)
    elif kind == "parliament":
        # Pediment + columns + steps.
        d.polygon([(x + s * 0.06, y + s * 0.38), (x + s * 0.50, y + s * 0.08),
                   (x + s * 0.94, y + s * 0.38)], fill=color)
        d.ellipse([x + s * 0.44, y + s * 0.20, x + s * 0.56, y + s * 0.32],
                  fill=PAPER)
        for i in range(4):
            cx = x + s * (0.16 + i * 0.22)
            d.rectangle([cx, y + s * 0.44, cx + s * 0.08, y + s * 0.78],
                        fill=color)
        d.rectangle([x + s * 0.10, y + s * 0.78, x + s * 0.90, y + s * 0.86],
                    fill=color)
        d.rectangle([x + s * 0.04, y + s * 0.88, x + s * 0.96, y + s * 0.96],
                    fill=color)
    elif kind == "ballot":
        # Ballot box with a slip and a check mark.
        d.polygon([(x + s * 0.42, y + s * 0.06), (x + s * 0.58, y + s * 0.02),
                   (x + s * 0.66, y + s * 0.30), (x + s * 0.50, y + s * 0.34),
                   (x + s * 0.34, y + s * 0.30)], fill=(238, 232, 218),
                  outline=color)
        d.line([x + s * 0.44, y + s * 0.20, x + s * 0.50, y + s * 0.28,
                x + s * 0.60, y + s * 0.10], fill=color, width=5)
        d.rectangle([x + s * 0.14, y + s * 0.34, x + s * 0.86, y + s * 0.44],
                    fill=color)
        d.rectangle([x + s * 0.20, y + s * 0.44, x + s * 0.80, y + s * 0.92],
                    fill=color)
        d.rectangle([x + s * 0.42, y + s * 0.58, x + s * 0.58, y + s * 0.78],
                    fill=PAPER)


def draw_tag(d, x, y, text, color, fnt):
    """Coloured tag chip; returns its width."""
    tw = int(d.textlength(text, font=fnt)) + 24
    th = 30
    d.rounded_rectangle([x, y, x + tw, y + th], radius=8, fill=color)
    d.text((x + 12, y + 5), text, font=fnt, fill=(255, 255, 255))
    return tw


def draw_panel(d, box, story, headline_size, summary_size, icon_size):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=CARD,
                        outline=BORDER, width=2)
    # Accent bar on the left edge.
    d.rounded_rectangle([x0, y0, x0 + 10, y1], radius=5, fill=story["color"])
    pad = 26
    tx = x0 + pad + 8
    ty = y0 + 18
    tag_font = font(FONT_BOLD, 20)
    draw_tag(d, tx, ty, story["tag"], story["color"], tag_font)
    # Icon sits in the tag row at top right, so no text ever runs under it.
    draw_icon(d, story["icon"], x1 - icon_size - 20, y0 + 12,
              icon_size, story["color"])
    # Headline, wrapped, full width below the tag row.
    hf = font(FONT_BOLD, headline_size)
    sf = font(FONT_REG, summary_size)
    df = font(FONT_REG, 22)
    max_w = (x1 - x0) - 2 * pad - 8
    lines = wrap(d, story["headline"], hf, max_w)
    assert len(lines) <= 2, f"headline wraps to {len(lines)} lines: {story['headline']!r}"
    hy = ty + 44
    for line in lines:
        d.text((tx, hy), line, font=hf, fill=INK)
        hy += headline_size + 8
    for line in wrap(d, story["summary"], sf, max_w):
        d.text((tx, hy + 6), line, font=sf, fill=MUTED)
        hy += summary_size + 7
    # Divider + one-line detail.
    if story["detail"]:
        detail_lines = wrap(d, story["detail"], df, max_w)
        dy = hy + 16
        d.line([tx, dy, x1 - pad - 8, dy], fill=BORDER, width=2)
        dy += 12
        for line in detail_lines:
            d.text((tx, dy), line, font=df, fill=MUTED)
            dy += 29
        assert dy <= y1 - 8, f"panel content overflows: {story['tag']}"


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Header: the day, named in full. ----
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 124], fill=GOLD)
    hf = font(FONT_BOLD, 56)
    title = "THURSDAY 3 DECEMBER 2026"
    tw = d.textlength(title, font=hf)
    d.text(((W - tw) / 2, 14), title, font=hf, fill=(255, 255, 255))
    sf = font(FONT_BOLD, 23)
    sub = "T H E   W O R L D ' S   N E W S   I N   O N E   P I C T U R E"
    sw = d.textlength(sub, font=sf)
    d.text(((W - sw) / 2, 82), sub, font=sf, fill=GOLD)

    # ---- Lead story, full width. ----
    draw_panel(d, (16, 136, 1008, 336), LEAD, 40, 28, 56)

    # ---- Four more stories, 2 x 2 grid. ----
    gx, gy = 16, 348
    gw, gh, gap = 490, 286, 12
    for i, story in enumerate(STORIES):
        col, row = i % 2, i // 2
        box = (gx + col * (gw + gap), gy + row * (gh + gap),
               gx + col * (gw + gap) + gw, gy + row * (gh + gap) + gh)
        draw_panel(d, box, story, 32, 25, 48)

    # ---- "Also today" strip (font shrinks until the line fits). ----
    d.rounded_rectangle([16, 944, 1008, 984], radius=8, fill=STRIP_BG)
    fsize = 22
    while fsize > 14:
        ff = font(FONT_BOLD, fsize)
        if d.textlength(FOOTER, font=ff) <= 944:
            break
        fsize -= 1
    d.text((32, 954), FOOTER, font=ff, fill=INK)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out}: {img.size[0]}x{img.size[1]}, {size} bytes")
    assert img.size == (1024, 1024)
    assert size <= 1_048_576
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
