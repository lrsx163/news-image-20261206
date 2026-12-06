#!/usr/bin/env python3
"""Compose the 6 December 2026 world-news front page (1024x1024 PNG).

Hand-written for the make.fun news-image-20261206 entry. Reads the
generated lead illustration in assets/lead.webp and lays out a newspaper
front page with PIL. Output is deterministic: fixed layout, fixed fonts,
no timestamps, no randomness.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
W = H = 1024
PAPER = (247, 242, 231)
INK = (17, 17, 17)
MUTED = (92, 86, 76)
RED = (165, 28, 28)
RULE = (40, 40, 40)
BOX_BG = (255, 253, 248)
BOX_LINE = (205, 196, 178)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrap(draw, xy, text, fnt, max_w, fill=INK, leading=4, max_lines=None):
    x, y = xy
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + leading
    return y


def centered(draw, y, text, fnt, fill=INK):
    w = draw.textlength(text, font=fnt)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    margin = 30
    content_w = W - 2 * margin

    # Masthead
    d.rectangle([0, 0, W, 8], fill=RED)
    y = 18
    y = centered(d, y, "THE WORLD IN ONE DAY", font(SERIF_B, 46))
    y += 2
    y = centered(d, y, "Sunday 6 December 2026  ·  World news in one image", font(SANS_B, 19), fill=RED)
    y += 8
    d.line([margin, y, W - margin, y], fill=RULE, width=3)
    y += 6
    d.line([margin, y, W - margin, y], fill=RULE, width=1)
    y += 12

    # Lead story
    d.text((margin, y), "GAZA  ·  REUTERS, 6 DEC", font=font(SANS_B, 15), fill=RED)
    y += 22
    y = draw_wrap(d, (margin, y),
                  "Israel kills Hamas military chief in Gaza City strike",
                  font(SERIF_B, 36), content_w, leading=2, max_lines=2)
    y += 4

    lead = Image.open(ROOT / "assets" / "lead.webp").convert("RGB")
    img_h = 252
    # center-crop lead to content_w x img_h
    scale = max(content_w / lead.width, img_h / lead.height)
    nw, nh = int(lead.width * scale + 0.5), int(lead.height * scale + 0.5)
    lead = lead.resize((nw, nh), Image.LANCZOS)
    left = (nw - content_w) // 2
    top = (nh - img_h) // 2
    lead = lead.crop((left, top, left + content_w, top + img_h))
    img.paste(lead, (margin, y))
    d.rectangle([margin, y, margin + content_w - 1, y + img_h - 1], outline=RULE, width=2)
    y += img_h + 5
    y = draw_wrap(d, (margin, y),
                  "Rescue workers search rubble after an overnight strike on a Gaza City apartment building. Illustration.",
                  font(SANS, 13), content_w, fill=MUTED, leading=2, max_lines=1)
    y += 3
    y = draw_wrap(d, (margin, y),
                  "Nafez Sbeih, head of Hamas's armed wing, was killed overnight, Israel and a Hamas official said. "
                  "Medics said six people died, including two children, and 12 were injured. Prime Minister Netanyahu "
                  "said he ordered the strike. Near-daily strikes continue despite the October 2025 ceasefire.",
                  font(SERIF, 17), content_w, leading=3, max_lines=3)
    y += 10
    d.line([margin, y, W - margin, y], fill=RULE, width=2)
    y += 12

    # Six story boxes, 3 columns x 2 rows
    stories = [
        ("HORMUZ · AP/AFP 6 DEC", "Five tankers ablaze; F-16 probe",
         "Iran says five tankers caught fire in the Strait of Hormuz; UK monitors reported three vessels struck. The US probes possible friendly fire in Friday's F-16 loss. The pilot was rescued."),
        ("UKRAINE · REUTERS", "12 dead as Kaniv dam targeted",
         "Russian missiles and drones hit Kyiv and the Kaniv hydro station on the Dnipro. At least 12 people were killed; the dam's only road crossing was closed."),
        ("UNITED STATES · REUTERS/AP", "First military execution since 1961",
         "Fort Hood gunman Nidal Hasan was executed by firing squad in Texas on Saturday — the first US military execution in 65 years, and the first by firing squad since WWII."),
        ("GAMBIA · AP/REUTERS 6 DEC", "Barrow leads the marble count",
         "President Adama Barrow led with about 50% as roughly two-thirds of results were reported, seeking a third term. No official winner had been declared by Sunday."),
        ("AUSTRALIA · BBC 6 DEC", "Bondi: light over darkness",
         "Thousands gathered at Bondi Beach for Hanukkah, one year after the shooting that killed 16. PM Albanese attended; police arrested a man before the event."),
        ("LEBANON · REUTERS 6 DEC", "Aoun urges calm after protests",
         "President Joseph Aoun called for de-escalation after days of Hezbollah-supporter protests. The prime minister said 80+ soldiers and security personnel were injured."),
    ]
    gap = 12
    cols = 3
    box_w = (content_w - gap * (cols - 1)) // cols
    box_h = 178
    for i, (kicker, head, body) in enumerate(stories):
        r, c = divmod(i, cols)
        x0 = margin + c * (box_w + gap)
        y0 = y + r * (box_h + gap)
        d.rectangle([x0, y0, x0 + box_w, y0 + box_h], fill=BOX_BG, outline=BOX_LINE, width=1)
        d.rectangle([x0, y0, x0 + box_w, y0 + 4], fill=RED)
        ty = y0 + 10
        ty = draw_wrap(d, (x0 + 10, ty), kicker, font(SANS_B, 11), box_w - 20, fill=RED, leading=1, max_lines=1)
        ty += 2
        ty = draw_wrap(d, (x0 + 10, ty), head, font(SERIF_B, 17), box_w - 20, leading=2, max_lines=2)
        ty += 2
        draw_wrap(d, (x0 + 10, ty), body, font(SANS, 13), box_w - 20, leading=3, max_lines=6)
    y = y + 2 * box_h + gap + 12

    # Ticker / also today
    d.rectangle([margin, y, W - margin, y + 52], fill=(24, 24, 24))
    draw_wrap(d, (margin + 12, y + 7),
              "ALSO TODAY:  Eisenkot faces a midnight deadline to form an Israeli government  ·  "
              "Markets: S&P 500 −1.47%, Nasdaq −2.37%, Brent $91.63  ·  Sources: Reuters, AP, BBC, AFP — 6 Dec 2026",
              font(SANS_B, 13), content_w - 24, fill=(247, 242, 231), leading=3, max_lines=2)
    y += 52 + 8
    centered(d, y, "One day, many fronts — Gaza, Hormuz, Ukraine, Texas, Banjul, Sydney and Beirut.", font(SERIF, 13), fill=MUTED)

    out = ROOT / "entry.png"
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} {out.stat().st_size} bytes {img.size}")


if __name__ == "__main__":
    main()
