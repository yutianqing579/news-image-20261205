#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news front page (1024x1024 PNG).

Racing-green broadsheet: ivory paper, deep-green masthead and footer bands,
gold accents. Everything is drawn with Pillow; output is deterministic.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 228)
INK = (28, 26, 21)
GREEN = (20, 83, 45)
GREEN_DARK = (13, 60, 31)
GOLD = (185, 138, 29)
CREAM = (247, 240, 220)
GREY = (90, 86, 76)
ROAD = (64, 64, 66)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, text, fnt, x, y, max_w, fill, leading):
    lines = wrap(draw, text, fnt, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def split_columns(draw, text, fnt, max_w):
    """Wrap text, then split lines evenly into two columns."""
    lines = wrap(draw, text, fnt, max_w)
    half = (len(lines) + 1) // 2
    return lines[:half], lines[half:]


def _arch(cx, cy, rx, ry, bottom):
    """Points of an arched-top portal: half-ellipse over a rectangle."""
    import math
    pts = []
    for deg in range(180, 361, 6):
        a = math.radians(deg)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    pts.append((cx + rx, bottom))
    pts.append((cx - rx, bottom))
    return pts


def draw_illustration(draw, x0, y0, x1, y1):
    """Flat-style tunnel portal in a green mountainside."""
    import math
    # sky band
    draw.rectangle([x0, y0, x1, y0 + 30], fill=(214, 226, 205))
    # mountainside: layered green slopes
    draw.polygon([(x0, y0 + 30), (x0 + 300, y0 + 18), (x0 + 620, y0 + 40),
                  (x1, y0 + 24), (x1, y1), (x0, y1)], fill=(46, 110, 66))
    draw.polygon([(x0, y0 + 58), (x0 + 260, y0 + 44), (x0 + 560, y0 + 70),
                  (x1, y0 + 54), (x1, y1), (x0, y1)], fill=(30, 96, 54))
    # trees: small dark-green triangles along the slopes
    for tx, ty, s in [(90, y0 + 54, 14), (170, y0 + 46, 11), (250, y0 + 62, 13),
                      (700, y0 + 56, 12), (790, y0 + 48, 14), (880, y0 + 60, 11),
                      (60, y0 + 92, 12), (940, y0 + 92, 12)]:
        draw.polygon([(tx, ty - s), (tx - s // 2, ty), (tx + s // 2, ty)],
                     fill=GREEN_DARK)
    # tunnel portal: concrete frame + dark arched mouth
    px0, px1 = x0 + 392, x0 + 632
    cx = (px0 + px1) // 2
    py0, py1 = y0 + 48, y0 + 100
    draw.polygon(_arch(cx, py0, 132, 40, py1), fill=(196, 190, 172))
    draw.polygon(_arch(cx, py0, 120, 32, py1), fill=(24, 22, 20))
    # road running out of the tunnel toward the viewer
    draw.polygon([(px0 + 10, py1), (px1 - 10, py1), (x1 - 24, y1), (x0 + 24, y1)],
                 fill=ROAD)
    # centre dashes, widening toward the viewer
    for dy, wdt in [(6, 4), (16, 6), (26, 8)]:
        yy = py1 + dy
        draw.rectangle([cx - wdt // 2, yy, cx + wdt // 2, yy + 8],
                       fill=(240, 238, 228))
    # red truck silhouette at the tunnel entrance, right of the portal
    tx0, ty0 = px1 + 26, py1 - 28
    draw.rectangle([tx0, ty0, tx0 + 62, ty0 + 26], fill=(178, 34, 34))
    draw.rectangle([tx0 + 62, ty0 + 8, tx0 + 84, ty0 + 26], fill=(150, 28, 28))
    draw.rectangle([tx0 + 66, ty0 + 12, tx0 + 80, ty0 + 20], fill=(200, 220, 235))
    for wx in (tx0 + 12, tx0 + 44, tx0 + 70):
        draw.ellipse([wx, ty0 + 24, wx + 12, ty0 + 36], fill=(20, 20, 20))
    # smoke curling up from the portal
    smoke = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(smoke)
    for (sx, sy, r, a) in [(cx - 44, y0 + 18, 17, 105), (cx + 8, y0 + 10, 22, 90),
                           (cx + 52, y0 + 20, 15, 105), (cx - 72, y0 + 26, 12, 90),
                           (cx + 84, y0 + 12, 11, 80)]:
        sd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 118, 110, a))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    img.paste(smoke, (0, 0), smoke)
    return img


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    M = 36                      # side margin
    CW = W - 2 * M              # content width

    # ---------- masthead ----------
    draw.rectangle([0, 0, W, 104], fill=GREEN)
    draw.rectangle([0, 104, W, 108], fill=GOLD)
    f_title = font(SERIF_B, 58)
    draw.text((W / 2, 14), "THE WORLD TODAY", font=f_title, fill=CREAM,
              anchor="ma")
    f_date = font(SANS, 15)
    draw.text((W / 2, 78), "Saturday 5 December 2026  ·  ONE PAGE  ·  ONE DAY",
              font=f_date, fill=(232, 205, 130), anchor="ma")

    # ---------- lead story ----------
    y = 120
    f_kick = font(SANS_B, 15)
    draw.text((W / 2, y), "CHINA  ·  FUJIAN", font=f_kick, fill=GREEN, anchor="ma")
    y += 24
    f_head = font(SERIF_B, 40)
    draw.text((W / 2, y), "TRUCK FIRE IN FUJIAN", font=f_head, fill=INK, anchor="ma")
    y += 48
    draw.text((W / 2, y), "TUNNEL KILLS 26", font=f_head, fill=INK, anchor="ma")
    y += 50
    f_body = font(SERIF, 14)
    lead = ("A heavy semi-trailer caught fire around midnight inside the Jikeng "
            "Tunnel on the Shenyang–Haikou Expressway in Fuding, Fujian province, "
            "filling the tunnel with thick smoke and trapping the vehicles behind "
            "it. Twenty-six people died, most of them passengers on a bus, and ten "
            "were injured. Police detained five people, including the driver, and "
            "China's State Council is overseeing the investigation into the "
            "deadliest road tunnel fire in years.")
    col_w = (CW - 24) // 2
    left, right = split_columns(draw, lead, f_body, col_w)
    ly = y
    for ln in left:
        draw.text((M, ly), ln, font=f_body, fill=INK)
        ly += 19
    ly = y
    for ln in right:
        draw.text((M + col_w + 24, ly), ln, font=f_body, fill=INK)
        ly += 19
    y = max(ly, y + 4 * 19) + 8

    # ---------- illustration strip ----------
    ix0, iy0, ix1, iy1 = M, y, W - M, y + 140
    overlay = draw_illustration(draw, ix0, iy0, ix1, iy1)
    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"),
              (0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([ix0, iy0, ix1, iy1], outline=GREEN, width=2)
    # caption plaque, lower left
    f_cap = font(SANS_B, 12)
    cap = "JIKENG TUNNEL  ·  SHENYANG–HAIKOU EXPRESSWAY"
    cw = draw.textlength(cap, font=f_cap) + 16
    draw.rectangle([ix0 + 10, iy1 - 30, ix0 + 10 + cw, iy1 - 8], fill=CREAM)
    draw.text((ix0 + 18, iy1 - 27), cap, font=f_cap, fill=GREEN)
    y = iy1 + 16

    # ---------- second story ----------
    draw.line([M, y, W - M, y], fill=GREEN, width=3)
    y += 10
    draw.text((W / 2, y), "PAKISTAN  ·  BALOCHISTAN", font=f_kick, fill=GREEN,
              anchor="ma")
    y += 22
    f_head2 = font(SERIF_B, 26)
    draw.text((W / 2, y), "MILITANTS SEIZE REKO DIQ MINE,", font=f_head2,
              fill=INK, anchor="ma")
    y += 32
    draw.text((W / 2, y), "EIGHT HOSTAGES KILLED AS SIEGE ENDS", font=f_head2,
              fill=INK, anchor="ma")
    y += 38
    second = ("Separatist militants attacked the camp of Barrick Mining's Reko Diq "
              "copper and gold project in Balochistan and took about 30 people "
              "hostage, including foreign nationals. Security forces brought more "
              "than 950 people to safety and ended the siege on Saturday: eight "
              "hostages died — one Australian, two South Africans and five "
              "Pakistanis — all seven gunmen were killed, and one soldier died. "
              "The Balochistan Liberation Front claimed responsibility.")
    left, right = split_columns(draw, second, f_body, col_w)
    ly = y
    for ln in left:
        draw.text((M, ly), ln, font=f_body, fill=INK)
        ly += 19
    ly = y
    for ln in right:
        draw.text((M + col_w + 24, ly), ln, font=f_body, fill=INK)
        ly += 19
    y = max(ly, y + 4 * 19) + 10

    # ---------- four briefs, 2x2 grid ----------
    briefs = [
        ("FIVE KILLED IN BLAST AT RUSSIAN NUCLEAR CENTRE",
         "An explosion and fire at Russia's Federal Nuclear Centre in Sarov, the "
         "country's main nuclear weapons laboratory, killed five employees. "
         "Officials said the blast was in a non-nuclear section and radiation "
         "levels stayed normal."),
        ("RUSSIAN ATTACKS KILL AT LEAST 12 ACROSS UKRAINE",
         "Russia launched 123 drones and 25 cruise missiles at Ukraine overnight, "
         "and ballistic missiles killed four people in Kyiv and Kaniv. Zelenskyy "
         "blamed Moscow for the deaths as a key Dnipro dam was damaged."),
        ("US F-16 CRASHES NEAR HORMUZ, PILOT RESCUED",
         "A US Air Force F-16 crashed near the Strait of Hormuz on Friday and its "
         "pilot was rescued off Oman in good condition. Washington is "
         "investigating whether friendly fire brought the jet down."),
        ("BOLTON SENTENCED TO SIX MONTHS OVER CLASSIFIED FILES",
         "Former US national security adviser John Bolton was sentenced to six "
         "months in prison in a case over classified documents, as Trump named UN "
         "ambassador Mike Waltz as the next White House press secretary."),
    ]
    f_bh = font(SERIF_B, 16)
    f_bt = font(SERIF, 13)
    grid_top = y
    col_x = [M, M + col_w + 24]
    row_h = 100
    for i, (bh, bt) in enumerate(briefs):
        bx = col_x[i % 2]
        by = grid_top + (i // 2) * row_h
        draw.rectangle([bx, by + 4, bx + 10, by + 14], fill=GREEN)
        hy = by
        for ln in wrap(draw, bh, f_bh, col_w - 18):
            draw.text((bx + 18, hy), ln, font=f_bh, fill=INK)
            hy += 20
        ty = hy + 2
        for ln in wrap(draw, bt, f_bt, col_w)[:3]:
            draw.text((bx, ty), ln, font=f_bt, fill=GREY)
            ty += 16
    y = grid_top + 2 * row_h + 8

    # ---------- footer ----------
    draw.rectangle([0, 934, W, H], fill=GREEN)
    draw.rectangle([0, 934, W, 938], fill=GOLD)
    f_foot_h = font(SANS_B, 15)
    draw.text((M, 946), "ALSO TODAY", font=f_foot_h, fill=(232, 205, 130))
    f_foot = font(SANS, 13)
    items = ("Gunmen kill at least 50 in Nigeria's Plateau State villages  ·  "
             "Gambians vote as polls close in presidential election  ·  China's "
             "Tianwen-2 probe collects a sample from a near-Earth asteroid  ·  "
             "Seoul court cuts Yoon Suk Yeol's sentence to 23 years  ·  Papua "
             "unrest death toll reaches 62, police say  ·  Christine Lagarde "
             "elected chair of the World Economic Forum")
    fy = 968
    for ln in wrap(draw, items, f_foot, CW):
        draw.text((M, fy), ln, font=f_foot, fill=CREAM)
        fy += 17

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    print("wrote", out)


if __name__ == "__main__":
    main()
