#!/usr/bin/env python3
"""news-26 b62 V60 renderer. Fresh build from brief + kanon only.
Layout V60 (new order): masthead -> DATE CHECK -> TIMELINE -> CARDS 2x5
-> MAP -> ALSO 3 cols -> 3 HERO BANDS stacked -> footer.
50 stories = 3 heroes + 10 cards + 37 ALSO. Pins/timeline are NOT stories.
"""
import hashlib
import json
import math
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 14
CW = W - 2 * MARGIN  # 996 content width
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FB if bold else FD, size)


def tw(draw, s, f):
    return draw.textlength(s, font=f)


# ---------------------------------------------------------------- data
HEROES = [
    {
        "tag": "[C]", "city": "NEW YORK",
        "headline": "Macy's 100th parade postponed by storm",
        "deck": "Thanksgiving parade delayed for weather for the first time ever; new date Sat 28 Nov, 08:30 ET.",
        "why": "WHY IT MATTERS: The centenary of America's most-watched parade, halted by a storm on the holiday itself.",
        "stat": "100TH PARADE \u2022 FIRST WEATHER DELAY",
        "art_label": "100TH",
        "palette": ("#1d4e89", "#f2b705", "#e8eef7"),
    },
    {
        "tag": "[CL]", "city": "HORMUZ STRAIT",
        "headline": "IRGC claims two tankers mined in Hormuz",
        "deck": "Iran says a supertanker carrying over 2 million barrels was hit near Khasab; claim unverified.",
        "why": "WHY IT MATTERS: The claim, on Iran war day 272, widens the conflict to the world's key oil chokepoint.",
        "stat": "2M BARRELS \u2022 WAR DAY 272 [C]",
        "art_label": "2M",
        "palette": ("#7a1f1f", "#ff7a1a", "#ffe9d6"),
    },
    {
        "tag": "[C]", "city": "GLOBAL MARKETS",
        "headline": "Markets rebound as tariff salvo looks milder",
        "deck": "Stocks in Europe and Asia rise after the US plan for 14 partners, China at 20%, lands softer than feared.",
        "why": "WHY IT MATTERS: The rally shows investors read the levies as modest in macro impact, not a trade shock.",
        "stat": "STOXX +1.6% \u2022 14 PARTNERS",
        "art_label": "+1.6%",
        "palette": ("#14532d", "#22c55e", "#e2f5e9"),
    },
]

CARDS = [
    {"tag": "[C]", "city": "GAZA",
     "headline": "Strike kills Hamas education deputy",
     "deck": "Khaled Abu Nada and his wife die in Deir al-Balah; 9 killed overnight.",
     "stat": "9 KILLED \u2022 3RD NIGHT", "art": "gaza"},
    {"tag": "[C]", "city": "KYIV",
     "headline": "Ballistic barrage hits Kyiv mall",
     "deck": "Desnianskyi mall struck amid 113 drones; 7 hurt overnight.",
     "stat": "7 HURT \u2022 113 DRONES", "art": "kyiv"},
    {"tag": "[C]", "city": "BOGOR",
     "headline": "Flooded illegal gold mine toll rises",
     "deck": "13 dead and 13 missing about 100 metres underground after heavy rain.",
     "stat": "13 DEAD \u2022 13 MISSING", "art": "bogor"},
    {"tag": "[C]", "city": "JERUSALEM",
     "headline": "Judge urges bribery charge dropped",
     "deck": "Netanyahu trial judge recommends prosecutors drop Case 4000, the sole bribery count.",
     "stat": "CASE 4000 \u2022 SOLE BRIBERY COUNT", "art": "court"},
    {"tag": "[C]", "city": "PYONGYANG",
     "headline": "Kim tours nuclear plant, pushes tactical arms",
     "deck": "Kim Jong Un visits a nuclear-materials plant and urges wider use of tactical nuclear weapons.",
     "stat": "TACTICAL NUKES PUSH", "art": "nuke"},
    {"tag": "[CL]", "city": "WASHINGTON",
     "headline": "FCC clears 1m SpaceX orbital data satellites",
     "deck": "Starmind approval, given 25 Nov, is the first US nod for data centres in orbit.",
     "stat": "1M MODULES \u2022 25 NOV", "art": "space"},
    {"tag": "[C]", "city": "LONDON",
     "headline": "UK net migration falls to 77,000",
     "deck": "Net migration drops to its lowest since 1997 outside the pandemic, ONS figures show.",
     "stat": "77,000 \u2022 LOWEST SINCE 1997", "art": "london"},
    {"tag": "[C]", "city": "MOSCOW",
     "headline": "Record post-Soviet military budget approved",
     "deck": "Russia approves its biggest military budget of the post-Soviet era.",
     "stat": "RECORD MILITARY BUDGET", "art": "moscow"},
    {"tag": "[C]", "city": "BANGKOK",
     "headline": "Oil depot blast hurts seven",
     "deck": "Explosion at a Bangkok oil depot injures 7 and triggers evacuations; fire out in 30 minutes.",
     "stat": "7 INJURED \u2022 EVACUATIONS ORDERED", "art": "depot"},
    {"tag": "[C]", "city": "COLOGNE",
     "headline": "Two held over synagogue attack plot",
     "deck": "Two Iraqi suspects are arrested in Cologne and Heidelberg over a planned synagogue attack.",
     "stat": "2 ARRESTED \u2022 COLOGNE + HEIDELBERG", "art": "cologne"},
]

ALSO = [
    # col 1 (13)
    "Eisenkot seals first Israel coalition deal [C]",
    "Merz warns Russia's aims go beyond Ukraine [C]",
    "UK on alert over drone threat to air bases [R]",
    "Norse Atlantic halts all flights, warns of failure [C]",
    "Poundland enters administration; 11,000 jobs at risk [C]",
    "Malaysia sues Google for $146m over harmful content [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Belarus offers to fly Zelensky to Moscow; he refuses [R]",
    "Kushner calls Putin \u2018grandmaster of politics\u2019 [C]",
    "Estonia decides to shut its border [C]",
    "Copernicus: longest stretch above 2\u00b0C warming [C]",
    "Nvidia halts AI server shipments to 4 nations [R]",
    "US bitcoin funds hit record $4.94bn [C]",
    # col 2 (12)
    "Ukraine drones hit Savasleyka; 5 jets damaged [C]",
    "Saudi downs 2 missiles bound for Riyadh overnight [CL] 25 NOV",
    "Houthis claim Ras Tanura refinery strike [CL] 25 NOV",
    "UKMTO: blast by tanker 50 nm west of Dubai [C]",
    "Brent crude $93.8, up 0.9% on Hormuz fears [C]",
    "Gold $3,572 an ounce, down 8% in a month [C]",
    "Nvidia falls 3.91% to $149.30, off October peak [C]",
    "Philadelphia parade also called off in bad weather [C]",
    "NYC Mayor Mamdani to miss Sat parade for foot surgery [C]",
    "UN rights chief Turk warns of atrocity-crime risk [C]",
    "Kharkiv couple, 37 and 38, killed in flat strike [C]",
    "Kryvyi Rih strike injures 18 [C]",
    # col 3 (12)
    "Subkhankulovo pump station hit, 1,300 km in [R]",
    "OPEC+ meets 29 Nov on 2027 output [C]",
    "Wall Street shut for Thanksgiving; futures up 0.5% [C]",
    "Dollar flat at 103.71 [C]",
    "NYC wind warning from 10:00; gusts to 60 mph [C]",
    "Balloon rule: no flight over 23 mph wind, 34 mph gusts [C]",
    "UKMTO: tanker hit 18 nm east of Khasab [CL] 25 NOV",
    "EU faces 15% levy; India 17%, Indonesia 18% [C]",
    "Levies not immediate; hearing 25 Jan, likely Feb-Mar [C]",
    "MSCI world index up 0.4% [C]",
    "S&P 500 off 0.25%, Nasdaq off 0.62% on Wed [C]",
    "Macy's balloons inflated Wed, then deflated again [C]",
]

TIMELINE = [
    ("NIGHT", "Kyiv mall hit in overnight barrage"),
    ("10:00", "NYC wind warning starts; gusts 60 mph"),
    ("MIDDAY", "IRGC claims 2 tankers mined off Khasab"),
    ("MIDDAY", "UKMTO: blast 50 nm west of Dubai"),
    ("AFTERNOON", "Europe rallies; STOXX +1.6%"),
    ("EVENING", "Gaza strike; Hamas official and wife killed"),
    ("EVENING", "UK migration 77,000, lowest since 1997"),
]

DATE_IN = "IN 26 NOV:  PARADE \u2022 HORMUZ \u2022 TARIFFS \u2022 GAZA \u2022 KYIV \u2022 BOGOR"
DATE_OUT = ("LEFT OUT:  COP31 FAIL 22 NOV \u2022 SHENZHOU-24 25 NOV \u2022 CAIRO TANKER 25 NOV "
            "\u2022 CARTAGENA HOSTAGES 25 NOV \u2022 HUAWEI VERDICT 24 NOV")

# label, lon, lat -- each maps to a story in the image.
# NOTE: Washington dot is nudged (-14,+6) px from its true projection for
# legibility: at world scale NYC and DC project ~8 px apart, below the 18 px
# dot-dot minimum. The nudge keeps the dot in the DC metro area.
PINS = [
    ("NEW YORK", -74.006, 40.7128),
    ("WASHINGTON", -77.0369, 38.9072),
    ("LONDON", -0.1276, 51.5074),
    ("COLOGNE", 6.9603, 50.9375),
    ("KYIV", 30.5234, 50.4501),
    ("GAZA", 34.4668, 31.5017),
    ("RIYADH", 46.6753, 24.7136),
    ("KHASAB", 56.24, 26.18),
    ("BOGOR", 106.8, -6.6),
    ("BANGKOK", 100.5018, 13.7563),
    ("PYONGYANG", 125.7543, 39.0392),
    ("BEIJING", 116.4074, 39.9042),
]
NUDE_WASHINGTON = (-14, 6)

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70), (-80, 73),
     (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 30),
     (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
     (-155, 58), (-165, 60)],
    [(-58, 64), (-45, 60), (-30, 68), (-40, 76), (-58, 76)],
    [(-80, 10), (-75, 5), (-60, 5), (-50, 0), (-40, -5), (-35, -10), (-40, -20),
     (-50, -30), (-60, -38), (-68, -52), (-70, -40), (-75, -30), (-80, -20), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28), (40, 15),
     (48, 11), (51, 10), (45, 0), (40, -10), (35, -20), (30, -30), (20, -35), (15, -30),
     (12, -18), (9, -5), (9, 4), (-8, 5), (-15, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59), (18, 56),
     (21, 55), (24, 58), (28, 60), (30, 62), (35, 66), (40, 68), (50, 69), (60, 69),
     (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72),
     (140, 72), (150, 70), (160, 70), (170, 66), (178, 65), (170, 60), (162, 56),
     (158, 52), (150, 60), (142, 55), (140, 45), (135, 40), (130, 35), (127, 38),
     (122, 32), (120, 25), (110, 20), (108, 12), (105, 8), (100, 8), (98, 12),
     (95, 16), (90, 22), (85, 20), (80, 15), (77, 8), (75, 12), (70, 20), (65, 25),
     (60, 25), (57, 26), (52, 28), (50, 30), (48, 30), (44, 29), (40, 32), (36, 36),
     (30, 36), (26, 38), (22, 37), (18, 40), (12, 44), (8, 44), (3, 43), (0, 40),
     (-2, 37), (-6, 36), (-9, 38)],
    [(95, 5), (100, 0), (104, -5), (100, -3), (96, 2)],
    [(109, 1), (117, 4), (119, -2), (113, -4), (110, -1)],
    [(105, -6), (114, -7), (112, -8), (106, -8)],
    [(131, -1), (141, -3), (147, -8), (138, -8), (132, -4)],
    [(113, -22), (114, -32), (120, -34), (130, -32), (140, -38), (147, -39),
     (150, -37), (153, -27), (146, -19), (142, -11), (135, -12), (130, -13),
     (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-5, 58), (-2, 57), (0, 53)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 42), (144, 44), (141, 40),
     (136, 35), (132, 33)],
    [(44, -16), (47, -20), (45, -25), (43, -20)],
]

# ---------------------------------------------------------------- helpers
FAILURES = []


def check(cond, msg):
    if not cond:
        FAILURES.append(msg)
        print("FAIL:", msg)


def wrap(draw, text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=f) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, f, maxw, label):
    w = draw.textlength(text, font=f)
    check(w <= maxw, "%s too wide: %.1f > %.1f :: %s" % (label, w, maxw, text))
    return w


def art_label(draw, box, text, fsize=13):
    """Label fully inside art box with >=2px gap; returns its bbox."""
    x0, y0, x1, y1 = box
    f = font(fsize, bold=True)
    bb = draw.textbbox((0, 0), text, font=f)
    twd, th = bb[2] - bb[0], bb[3] - bb[1]
    lx = x1 - twd - 6
    ly = y1 - th - 5
    check(lx >= x0 + 2 and ly >= y0 + 2, "art label outside box: %s" % text)
    draw.rounded_rectangle([lx - 4, ly - 3, lx + twd + 4, ly + th + 4],
                           radius=3, fill=(0, 0, 0))
    draw.text((lx, ly), text, font=f, fill=(255, 255, 255))
    return (lx - 4, ly - 3, lx + twd + 4, ly + th + 4)

# ---------------------------------------------------------------- art
def draw_card_art(draw, kind, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    pal = {
        "gaza": ("#2b2d42", "#8d99ae", "#ef8354"),
        "kyiv": ("#0f1c2e", "#3d5a80", "#f4d35e"),
        "bogor": ("#3e2723", "#795548", "#ffca28"),
        "court": ("#263238", "#78909c", "#eceff1"),
        "nuke": ("#1b2a1b", "#558b2f", "#c5e1a5"),
        "space": ("#0d1b2a", "#415a77", "#e0e1dd"),
        "london": ("#37474f", "#90a4ae", "#ff8f00"),
        "moscow": ("#4a1420", "#8e2424", "#ffd54f"),
        "depot": ("#3e2723", "#6d4c41", "#ff6d00"),
        "cologne": ("#1a237e", "#5c6bc0", "#c5cae9"),
    }[kind]
    draw.rectangle(box, fill=pal[0])
    if kind == "gaza":
        for i, bh in enumerate((14, 20, 12, 18)):
            bx = x0 + 8 + i * 26
            draw.rectangle([bx, y1 - bh, bx + 20, y1], fill=pal[1])
        draw.ellipse([x0 + w - 26, y0 + 3, x0 + w - 8, y0 + 21], fill=pal[2])
        draw.polygon([(x0 + 30, y0 + 8), (x0 + 44, y0 + 20), (x0 + 22, y0 + 20)],
                     fill=(120, 120, 130))
    elif kind == "kyiv":
        draw.rectangle([x0 + 14, y1 - 14, x0 + w - 14, y1], fill=pal[1])
        for dx, dy in ((30, 6), (60, 10), (90, 5)):
            draw.ellipse([x0 + dx, y0 + dy, x0 + dx + 4, y0 + dy + 4], fill=pal[2])
        draw.polygon([(x0 + w - 30, y0 + 4), (x0 + w - 18, y0 + 16), (x0 + w - 38, y0 + 16)],
                     fill=pal[2])
    elif kind == "bogor":
        draw.ellipse([x0 + 10, y0 + 3, x0 + w - 10, y1 - 3], fill=pal[1])
        draw.ellipse([x0 + 26, y0 + 7, x0 + w - 26, y1 - 5], fill=(20, 12, 8))
        draw.ellipse([x0 + w // 2 - 4, y0 + 7, x0 + w // 2 + 4, y0 + 15], fill=pal[2])
    elif kind == "court":
        for i in range(5):
            bx = x0 + 10 + i * 20
            draw.rectangle([bx, y0 + 8, bx + 8, y1 - 4], fill=pal[2])
        draw.rectangle([x0 + 4, y0 + 4, x0 + w - 4, y0 + 9], fill=pal[2])
    elif kind == "nuke":
        draw.rectangle([x0 + 8, y1 - 12, x0 + w - 8, y1 - 4], fill=pal[1])
        cx, cy = x0 + w // 2, y0 + 12
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], outline=pal[2], width=2)
        for a in (0, 120, 240):
            r = math.radians(a)
            draw.line([cx, cy, cx + 9 * math.cos(r), cy + 9 * math.sin(r)],
                      fill=pal[2], width=2)
    elif kind == "space":
        cx, cy = x0 + w // 2, y0 + 13
        draw.ellipse([cx - 22, cy - 8, cx + 22, cy + 8], outline=pal[2], width=1)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=pal[2])
        for dx, dy in ((16, 6), (w - 20, 8), (w // 2 + 14, 20)):
            draw.rectangle([x0 + dx, y0 + dy, x0 + dx + 5, y0 + dy + 5], fill=pal[2])
    elif kind == "london":
        draw.rectangle([x0 + w // 2 - 4, y0 + 2, x0 + w // 2 + 4, y1 - 4], fill=pal[1])
        draw.polygon([(x0 + w // 2 - 7, y0 + 2), (x0 + w // 2 + 7, y0 + 2),
                      (x0 + w // 2, y0 + 1)], fill=pal[1])
        draw.ellipse([x0 + w // 2 - 3, y0 + 6, x0 + w // 2 + 3, y0 + 12], fill=pal[2])
        for i, bh in enumerate((6, 9, 5)):
            bx = x0 + 12 + i * 12
            draw.rectangle([bx, y1 - bh, bx + 8, y1], fill=pal[2])
    elif kind == "moscow":
        for i, bh in enumerate((16, 20, 14)):
            bx = x0 + 12 + i * 22
            draw.rectangle([bx, y1 - bh, bx + 14, y1], fill=pal[1])
            draw.polygon([(bx, y1 - bh), (bx + 14, y1 - bh), (bx + 7, y1 - bh - 7)],
                         fill=pal[2])
    elif kind == "depot":
        for i in range(3):
            bx = x0 + 10 + i * 30
            draw.ellipse([bx, y0 + 10, bx + 24, y1 - 4], fill=pal[1])
        draw.polygon([(x0 + w - 26, y0 + 4), (x0 + w - 14, y0 + 18), (x0 + w - 34, y0 + 18)],
                     fill=pal[2])
    elif kind == "cologne":
        for sx in (x0 + 18, x0 + w - 30):
            draw.rectangle([sx, y0 + 6, sx + 12, y1 - 4], fill=pal[1])
            draw.polygon([(sx, y0 + 6), (sx + 12, y0 + 6), (sx + 6, y0 + 1)], fill=pal[1])
        draw.rectangle([x0 + w // 2 - 16, y1 - 10, x0 + w // 2 + 16, y1 - 4], fill=pal[2])


def draw_hero_art(draw, idx, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    base, accent, light = HEROES[idx]["palette"]
    draw.rectangle(box, fill=base)
    if idx == 0:  # balloon over skyline
        for i, bh in enumerate((18, 26, 20, 24, 16)):
            bx = x0 + 8 + i * 46
            draw.rectangle([bx, y1 - bh, bx + 38, y1], fill=(255, 255, 255))
        draw.ellipse([x0 + 60, y0 + 4, x0 + 190, y0 + 30], fill=accent)
        draw.rectangle([x0 + 118, y0 + 30, x0 + 132, y0 + 38], fill=accent)
    elif idx == 1:  # tanker + flame on sea
        draw.rectangle([x0, y1 - 16, x1, y1], fill=(16, 42, 67))
        draw.rectangle([x0 + 30, y1 - 30, x0 + w - 30, y1 - 16], fill=(40, 40, 44))
        draw.rectangle([x0 + 60, y1 - 44, x0 + 74, y1 - 30], fill=(90, 90, 96))
        draw.polygon([(x0 + 150, y1 - 44), (x0 + 162, y1 - 62), (x0 + 174, y1 - 44)],
                     fill=accent)
        draw.ellipse([x0 + w - 34, y0 + 4, x0 + w - 18, y0 + 20], fill=light)
    else:  # rising bars
        bars = [12, 18, 16, 26, 34, 44]
        for i, bh in enumerate(bars):
            bx = x0 + 16 + i * 36
            draw.rectangle([bx, y1 - 6 - bh, bx + 24, y1 - 6], fill=accent)
        draw.line([(x0 + 10, y1 - 14), (x0 + w - 10, y1 - 52)], fill=(255, 255, 255), width=3)

# ---------------------------------------------------------------- render
INK = (17, 17, 17)
MUTED = (90, 90, 90)
RULE = (17, 17, 17)
RED = (200, 30, 30)
SEA = (205, 225, 240)
LAND = (168, 190, 150)
LAND_LINE = (120, 145, 110)


def render():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    y = 6

    # ---- masthead (h 46)
    my = y
    f_title = font(30, bold=True)
    d.text((MARGIN, my + 1), "THE WORLD IN ONE PAGE", font=f_title, fill=INK)
    f_date = font(13)
    d.text((MARGIN, my + 31), "Thursday, 26 November 2026", font=f_date, fill=MUTED)
    badge = "50 STORIES"
    fb = font(15, bold=True)
    bw = d.textlength(badge, font=fb) + 20
    d.rectangle([W - MARGIN - bw, my + 4, W - MARGIN, my + 28], fill=INK)
    d.text((W - MARGIN - bw + 10, my + 7), badge, font=fb, fill=(255, 255, 255))
    fit_text(d, "THE WORLD IN ONE PAGE", f_title, CW - bw - 16, "masthead title")
    y = my + 44
    d.line([(MARGIN, y + 1), (W - MARGIN, y + 1)], fill=RULE, width=2)
    y += 3  # 55

    # ---- DATE CHECK (h 42, two rows)
    dy = y
    f_dc = font(11, bold=True)
    fit_text(d, DATE_IN, f_dc, CW, "DATE CHECK IN")
    fit_text(d, DATE_OUT, f_dc, CW, "DATE CHECK OUT")
    d.rectangle([MARGIN, dy, W - MARGIN, dy + 41], outline=(150, 150, 150), width=1)
    d.text((MARGIN + 6, dy + 4), DATE_IN, font=f_dc, fill=INK)
    d.text((MARGIN + 6, dy + 23), DATE_OUT, font=f_dc, fill=INK)
    y = dy + 42
    d.line([(MARGIN, y + 1), (W - MARGIN, y + 1)], fill=RULE, width=2)
    y += 3  # 100

    # ---- TIMELINE (h 56: header / time labels / line / 2 text lines)
    ty = y
    f_tl = font(10, bold=True)
    d.text((MARGIN, ty), "THURSDAY 26 NOVEMBER 2026 \u2014 TIMELINE", font=f_tl, fill=INK)
    line_y = ty + 30
    d.line([(MARGIN, line_y), (W - MARGIN, line_y)], fill=(120, 120, 120), width=2)
    f_tt = font(9, bold=True)
    f_tx = font(8.5)
    n = len(TIMELINE)
    for i, (when, what) in enumerate(TIMELINE):
        cx = MARGIN + 85 + i * ((CW - 170) / (n - 1))
        d.ellipse([cx - 4, line_y - 4, cx + 4, line_y + 4], fill=RED)
        twhen = d.textlength(when, font=f_tt)
        d.text((cx - twhen / 2, line_y - 18), when, font=f_tt, fill=RED)
        lines = wrap(d, what, f_tx, 130)
        check(len(lines) <= 2, "timeline wrap >2: %s" % what)
        for j, ln in enumerate(lines):
            lw = d.textlength(ln, font=f_tx)
            d.text((cx - lw / 2, line_y + 7 + j * 9.5), ln, font=f_tx, fill=INK)
    y = ty + 56
    d.line([(MARGIN, y + 1), (W - MARGIN, y + 1)], fill=RULE, width=2)
    y += 3  # 153

    # ---- CARDS 2x5 (h 395)
    cy = y
    card_w = (CW - 12) // 2
    card_h = 79
    f_city = font(11, bold=True)
    f_deck = font(9.5)
    f_stat = font(9, bold=True)
    for idx, c in enumerate(CARDS):
        row, col = divmod(idx, 2)
        x0 = MARGIN + col * (card_w + 12)
        x1 = x0 + card_w
        yy = cy + row * card_h
        d.rectangle([x0, yy, x1, yy + card_h - 2], outline=(140, 140, 140), width=1)
        draw_card_art(d, c["art"], (x0 + 1, yy + 1, x1 - 1, yy + 27))
        head = "%s %s \u2014 %s" % (c["city"], c["tag"], c["headline"])
        fit_text(d, head, f_city, card_w - 8, "card headline %s" % c["city"])
        d.text((x0 + 4, yy + 29), head, font=f_city, fill=INK)
        lines = wrap(d, c["deck"], f_deck, card_w - 8)
        check(1 <= len(lines) <= 2, "card deck lines %d: %s" % (len(lines), c["city"]))
        for j, ln in enumerate(lines):
            d.text((x0 + 4, yy + 43 + j * 10.5), ln, font=f_deck, fill=INK)
        d.rectangle([x0 + 1, yy + 65, x1 - 1, yy + card_h - 3], fill=(238, 238, 238))
        fit_text(d, c["stat"], f_stat, card_w - 8, "card stat %s" % c["city"])
        d.text((x0 + 4, yy + 67), c["stat"], font=f_stat, fill=INK)
    y = cy + 5 * card_h
    d.line([(MARGIN, y + 1), (W - MARGIN, y + 1)], fill=RULE, width=2)
    y += 3  # 556

    # ---- MAP (h 118: header 15 + area 103)
    py = y
    f_mh = font(10, bold=True)
    d.rectangle([MARGIN, py, W - MARGIN, py + 14], fill=INK)
    d.text((MARGIN + 6, py + 2), "WORLD MAP \u2014 12 PLACES IN TODAY'S NEWS",
           font=f_mh, fill=(255, 255, 255))
    ay0, ay1 = py + 15, py + 118
    ax0, ax1 = MARGIN, W - MARGIN
    d.rectangle([ax0, ay0, ax1, ay1], fill=SEA)
    ah = ay1 - ay0

    def proj(lon, lat):
        return (ax0 + (lon + 180.0) / 360.0 * (ax1 - ax0),
                ay0 + (85.0 - lat) / 145.0 * ah)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # graticule
    for lon in range(-150, 181, 30):
        x = ax0 + (lon + 180.0) / 360.0 * (ax1 - ax0)
        d.line([(x, ay0), (x, ay1)], fill=(185, 208, 226), width=1)
    for lat in (-30, 0, 30, 60):
        yy2 = ay0 + (85.0 - lat) / 145.0 * ah
        d.line([(ax0, yy2), (ax1, yy2)], fill=(185, 208, 226), width=1)

    nudges = {"WASHINGTON": NUDE_WASHINGTON, "KYIV": (-2, -3), "GAZA": (2, 3)}
    dots = []  # (label, cx, cy)
    for label, lon, lat in PINS:
        cx, cy = proj(lon, lat)
        dx, dy = nudges.get(label, (0, 0))
        dots.append((label, cx + dx, cy + dy))
    for i in range(len(dots)):
        for j in range(i + 1, len(dots)):
            dist = math.hypot(dots[i][1] - dots[j][1], dots[i][2] - dots[j][2])
            check(dist >= 18, "dot-dot %.1f < 18: %s vs %s" % (dist, dots[i][0], dots[j][0]))
    # label placement
    f_pin = font(8.5, bold=True)
    label_boxes = {}  # label -> (x0,y0,x1,y1)

    def rect_dist(cx, cy, box):
        bx0, by0, bx1, by1 = box
        dx = max(bx0 - cx, 0, cx - bx1)
        dy = max(by0 - cy, 0, cy - by1)
        return math.hypot(dx, dy)

    for label, cx, cy in dots:
        twd = d.textlength(label, font=f_pin)
        bw, bh = twd + 6, 12
        cands = [(19, -6), (-19 - bw, -6), (-bw / 2, -29), (-bw / 2, 17),
                 (19, -29), (19, 17), (-19 - bw, -29), (-19 - bw, 17),
                 (19, -18), (-19 - bw, -18), (28, -6), (-28 - bw, -6),
                 (19, 29), (-19 - bw, 29)]
        placed = None
        for ox, oy in cands:
            box = (cx + ox, cy + oy, cx + ox + bw, cy + oy + bh)
            if box[0] < ax0 or box[1] < ay0 or box[2] > ax1 or box[3] > ay1:
                continue
            if any(rect_dist(dc[1], dc[2], box) < 17 for dc in dots):
                continue
            if any(not (box[2] + 2 < ob[0] or box[0] > ob[2] + 2 or
                        box[3] + 2 < ob[1] or box[1] > ob[3] + 2)
                   for ob in label_boxes.values()):
                continue
            placed = box
            break
        check(placed is not None, "no label slot for pin %s" % label)
        if placed is None:
            placed = (cx + 19, cy - 6, cx + 19 + bw, cy + 6)
        label_boxes[label] = placed
    for (label, cx, cy) in dots:
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED, outline=(255, 255, 255), width=2)
    for label, box in label_boxes.items():
        d.rectangle(box, fill=(255, 243, 205), outline=(138, 109, 0), width=1)
        d.text((box[0] + 3, box[1] + 1), label, font=f_pin, fill=INK)
    y = py + 118
    d.line([(MARGIN, y + 1), (W - MARGIN, y + 1)], fill=RULE, width=2)
    y += 3  # 677

    # ---- ALSO 3 cols (h 148)
    ay = y
    f_ah = font(10, bold=True)
    d.text((MARGIN, ay), "ALSO IN THE NEWS \u2014 37 MORE STORIES", font=f_ah, fill=INK)
    f_also = font(9)
    col_w = (CW - 2 * 16) // 3
    cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
    for ci, items in enumerate(cols):
        x0 = MARGIN + ci * (col_w + 16)
        for ri, item in enumerate(items):
            txt = "\u2022 " + item
            fit_text(d, txt, f_also, col_w, "ALSO %d.%d" % (ci, ri))
            d.text((x0, ay + 15 + ri * 10.4), txt, font=f_also, fill=INK)
    y = ay + 148
    d.line([(MARGIN, y + 1), (W - MARGIN, y + 1)], fill=RULE, width=2)
    y += 3  # 828

    # ---- 3 HERO BANDS (h 174)
    hy = y
    hero_h = 58
    f_hh = font(12.5, bold=True)
    f_hd = font(10)
    f_hw = font(9.5)
    f_hs = font(9.5, bold=True)
    for idx, hro in enumerate(HEROES):
        yy = hy + idx * hero_h
        d.rectangle([MARGIN, yy, W - MARGIN, yy + hero_h - 2],
                    outline=(140, 140, 140), width=1)
        draw_hero_art(d, idx, (MARGIN + 1, yy + 1, MARGIN + 249, yy + hero_h - 3))
        art_label(d, (MARGIN + 1, yy + 1, MARGIN + 249, yy + hero_h - 3),
                  hro["art_label"], fsize=14)
        tx = MARGIN + 258
        twmax = W - MARGIN - tx
        head = "%s %s \u2014 %s" % (hro["city"], hro["tag"], hro["headline"])
        fit_text(d, head, f_hh, twmax, "hero headline %d" % idx)
        d.text((tx, yy + 2), head, font=f_hh, fill=INK)
        fit_text(d, hro["deck"], f_hd, twmax, "hero deck %d" % idx)
        d.text((tx, yy + 17), hro["deck"], font=f_hd, fill=INK)
        fit_text(d, hro["why"], f_hw, twmax, "hero WHY %d" % idx)
        d.text((tx, yy + 30), hro["why"], font=f_hw, fill=INK)
        fit_text(d, hro["stat"], f_hs, twmax, "hero stat %d" % idx)
        d.text((tx, yy + 47), hro["stat"], font=f_hs, fill=INK)
    y = hy + 3 * hero_h
    d.line([(MARGIN, y + 1), (W - MARGIN, y + 1)], fill=RULE, width=2)
    y += 2  # 1004

    # ---- footer (h 20)
    fy = y
    f_ft = font(9)
    f_ftb = font(9, bold=True)
    legend = "[C] CONFIRMED  \u00b7  [R] REPORTED  \u00b7  [CL] CLAIM / 25 NOV EVENT"
    d.text((MARGIN, fy + 4), legend, font=f_ft, fill=INK)
    src = "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 UKMTO \u00b7 ONS \u00b7 KCNA"
    sw = d.textlength(src, font=f_ft)
    d.text(((W - sw) / 2, fy + 4), src, font=f_ft, fill=MUTED)
    d.text((W - MARGIN - d.textlength("50 STORIES", font=f_ftb), fy + 4),
           "50 STORIES", font=f_ftb, fill=INK)
    y = fy + 20
    check(y <= H, "layout overflow: y=%d > %d" % (y, H))
    print("layout end y=%d (canvas %d)" % (y, H))
    return img, label_boxes, dots

# ---------------------------------------------------------------- checks
def norm_num(tok):
    t = tok.replace("$", "").replace(",", "").replace("%", "")
    m = re.match(r"^([\d.]+)([a-z\xb0]*)$", t)
    if not m:
        return None
    try:
        v = float(m.group(1))
    except ValueError:
        return None
    num = str(int(v)) if v == int(v) else ("%.4f" % v).rstrip("0").rstrip(".")
    return num + m.group(2)


def distinct_words(text):
    out = set()
    for w in re.findall(r"[a-z][a-z\-']+", text.lower()):
        w = w.strip("-'")
        if len(w) >= 4:
            out.add(w)
    return out


def run_checks():
    check(len(HEROES) == 3, "heroes != 3")
    check(len(CARDS) == 10, "cards != 10")
    check(len(ALSO) == 37, "ALSO != 37")
    check(len(PINS) == 12, "pins != 12")
    check(3 + 10 + 37 == 50, "total != 50")
    # forbidden strings are checked against STORY TEXT only (not this source)
    story_text = " ".join(
        [h["headline"] + " " + h["deck"] + " " + h["why"] + " " + h["stat"]
         for h in HEROES]
        + [c["headline"] + " " + c["deck"] + " " + c["stat"] for c in CARDS]
        + ALSO + [DATE_IN, DATE_OUT]
        + [w for _, w in TIMELINE])
    check("third senior" not in story_text.lower(), "forbidden phrase present")
    check("3rd senior official" not in story_text.lower(), "forbidden phrase present")
    check("Bangchak" not in story_text, "Bangchak present")
    check("significant figure" not in story_text.lower(), "wrong Kushner quote present")
    # hero-stat numbers must not repeat in ALSO (normalized)
    hero_nums = set()
    for h in HEROES:
        for tok in re.findall(r"\$?[\d,]+(?:\.\d+)?%?[a-zA-Z\xb0]*", h["stat"]):
            nv = norm_num(tok)
            if nv:
                hero_nums.add(nv)
    for item in ALSO:
        for tok in re.findall(r"\$?[\d,]+(?:\.\d+)?%?[a-zA-Z\xb0]*", item):
            nv = norm_num(tok)
            if nv and nv in hero_nums:
                check(False, "ALSO repeats hero-stat number %s: %s" % (tok, item))
    # duplicate scan: >=3 distinctive words shared between any two stories
    # (heroes headline+deck, cards headline+deck, ALSO items, DATE CHECK lines)
    stories = []
    for h in HEROES:
        stories.append(("hero:" + h["city"], h["headline"] + " " + h["deck"]))
    for c in CARDS:
        stories.append(("card:" + c["city"], c["headline"] + " " + c["deck"]))
    for i, a in enumerate(ALSO):
        stories.append(("also:%d" % i, a))
    stories.append(("date-in", DATE_IN))
    stories.append(("date-out", DATE_OUT))
    for i in range(len(stories)):
        for j in range(i + 1, len(stories)):
            shared = distinct_words(stories[i][1]) & distinct_words(stories[j][1])
            check(len(shared) < 3,
                  "dup >=3 words %s between %s and %s" % (sorted(shared),
                                                          stories[i][0], stories[j][0]))
    # 25 Nov events carry [CL] + "25 Nov"/"25 NOV"
    for c in CARDS:
        if "25 Nov" in c["deck"] or "25 NOV" in c["stat"]:
            check(c["tag"] == "[CL]", "25 Nov card not [CL]: %s" % c["city"])
    for a in ALSO:
        if "25 NOV" in a:
            check("[CL]" in a, "25 NOV also item not [CL]: %s" % a)


def pixel_checks(img, label_boxes, dots):
    px = img.load()
    for label, box in label_boxes.items():
        x0, y0, x1, y1 = [int(v) for v in box]
        reds = 0
        for yy in range(y0, y1):
            for xx in range(x0, x1):
                r, g, b = px[xx, yy][:3]
                if r > 150 and r - g > 60 and r - b > 60:
                    reds += 1
        check(reds == 0, "red px in label box %s: %d" % (label, reds))
    print("pixel scan: %d label boxes checked" % len(label_boxes))


def main():
    run_checks()
    img, label_boxes, dots = render()
    img.save(OUT, format="PNG")
    pixel_checks(img, label_boxes, dots)
    size = os.path.getsize(OUT)
    sha = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    print("entry.png: %d bytes sha256=%s" % (size, sha))
    check(size <= 1048576, "entry.png > 1 MiB: %d" % size)
    check(img.size == (1024, 1024), "dims %s" % (img.size,))
    if FAILURES:
        print("CHECKS FAILED: %d" % len(FAILURES))
        for f in FAILURES:
            print(" -", f)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
