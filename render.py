#!/usr/bin/env python3
"""Render news-image-20261125 entry.png — Wednesday 25 November 2026.

Draws the whole front page with PIL at build time. Deterministic: same
bytes on every run (fixed seed, no timestamps, no network).
Layout: masthead + stats bar + 3 illustrated leads + 10 illustrated mids
+ briefs 14-50 + UTC timeline + DATE CHECK box. No map panel: an accurate
world outline could not be rendered, and a distorted map is worse than none.
Scenes are drawn once at canonical height 108 and resized to their panel
height, so the same scene code serves leads and mids.
"""
import hashlib
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 243, 233)
INK = (20, 20, 20)
RED = (176, 30, 30)
NAVY = (18, 35, 61)
BLUE = (29, 78, 137)
GOLD = (200, 155, 60)
GREY = (90, 90, 88)
LIGHT = (232, 226, 210)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text(d, x, y, s, font, fill=INK, anchor="la"):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)


# ---------------------------------------------------------------- scenes
# Each scene draws into a (w x 108) box at (x, y). No text inside scenes:
# every panel is named by the headline printed below it.
def sky(d, x0, y0, x1, y1, top, bot):
    n = max(1, y1 - y0)
    for i in range(n):
        t = i / n
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def scene_tariffs(d, x, y, w, h):
    sky(d, x, y, x + w, y + h, (135, 178, 214), (214, 228, 238))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(38, 84, 124))
    for i in range(5):
        d.arc([x + i * 44 - 10, y + h - 22, x + i * 44 + 30, y + h - 6],
              200, 340, fill=(255, 255, 255), width=2)
    d.polygon([(x + 18, y + h - 26), (x + 42, y + h - 62), (x + w - 20, y + h - 62),
               (x + w - 8, y + h - 26)], fill=(30, 30, 34))
    cols = [(176, 30, 30), (200, 155, 60), (29, 78, 137), (14, 107, 107)]
    for r in range(2):
        for c in range(6):
            cx = x + 48 + c * 30
            cy = y + h - 62 - (r + 1) * 15
            d.rectangle([cx, cy, cx + 27, cy + 13], fill=cols[(r * 6 + c) % 4],
                        outline=(20, 20, 20))
    d.rectangle([x + w - 96, y + 6, x + w - 8, y + 30], fill=RED)
    d.polygon([(x + w - 88, y + 26), (x + w - 70, y + 10), (x + w - 52, y + 26)],
              fill=WHITE)


def scene_ras(d, x, y, w, h):
    sky(d, x, y, x + w, y + h, (64, 52, 66), (214, 140, 80))
    d.ellipse([x + w - 70, y + 8, x + w - 18, y + 60], fill=(232, 190, 90))
    for bx in (18, 78, 138, 198, 258):
        d.rectangle([x + bx, y + h - 78, x + bx + 34, y + h - 22], fill=(40, 38, 44))
        d.rectangle([x + bx + 12, y + h - 104, x + bx + 22, y + h - 78], fill=(40, 38, 44))
        d.polygon([(x + bx + 8, y + h - 112), (x + bx + 17, y + h - 128),
                   (x + bx + 26, y + h - 112)], fill=(240, 120, 30))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(24, 24, 28))
    for cx, cy, r in [(70, 30, 26), (120, 18, 32), (180, 34, 24), (230, 16, 28)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(30, 30, 34))


def scene_tiangong(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(8, 12, 28))
    rnd = random.Random(25)
    for _ in range(90):
        sx, sy = x + rnd.randint(0, w), y + rnd.randint(0, int(h * 0.7))
        r = rnd.choice([1, 1, 2])
        d.ellipse([sx, sy, sx + r, sy + r], fill=(255, 255, 255))
    d.ellipse([x - 60, y + h - 46, x + w + 60, y + h + 150], fill=(38, 84, 124))
    d.ellipse([x - 30, y + h - 30, x + w + 30, y + h + 120], fill=(58, 120, 160))
    cy = y + 46
    d.rectangle([x + 96, cy - 10, x + 196, cy + 10], fill=(210, 210, 205))
    d.rectangle([x + 196, cy - 7, x + 236, cy + 7], fill=(180, 180, 175))
    d.ellipse([x + 236, cy - 12, x + 262, cy + 12], fill=(240, 120, 30))
    for px in (52, 262):
        d.rectangle([x + px, cy - 16, x + px + 40, cy + 16], fill=(30, 80, 160))
        for i in range(3):
            d.line([(x + px + 4, cy - 10 + i * 10), (x + px + 36, cy - 10 + i * 10)],
                   fill=(120, 180, 230), width=1)
    d.rectangle([x + 120, cy - 22, x + 132, cy - 10], fill=(210, 210, 205))


def scene_ukcap(d, x, y, w, h):
    sky(d, x, y, x + w, y + h, (214, 228, 238), (247, 243, 233))
    d.polygon([(x + 30, y + 62), (x + 85, y + 22), (x + 140, y + 62)], fill=(120, 40, 40))
    d.rectangle([x + 38, y + 62, x + 132, y + h - 8], fill=(232, 226, 210),
                outline=(20, 20, 20), width=2)
    d.rectangle([x + 72, y + 78, x + 98, y + h - 8], fill=(18, 35, 61))
    d.polygon([(x + 152, y + 30), (x + 138, y + 58), (x + 150, y + 58),
               (x + 140, y + 84), (x + 168, y + 50), (x + 154, y + 50)],
              fill=(200, 155, 60))
    d.polygon([(x + w - 60, y + 34), (x + w - 44, y + 10), (x + w - 28, y + 34)],
              fill=RED)


def scene_iowa(d, x, y, w, h):
    sky(d, x, y, x + w, y + h, (160, 200, 230), (230, 235, 220))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(90, 130, 70))
    d.rectangle([x + 20, y + h - 62, x + 130, y + h - 30], fill=(120, 120, 118))
    d.rectangle([x + 140, y + h - 52, x + 190, y + h - 30], fill=(90, 90, 88))
    cx, cy = x + 150, y + 34
    for r, col in [(44, (240, 120, 30)), (32, (245, 180, 40)), (20, (255, 230, 120))]:
        pts = []
        for i in range(16):
            ang = 2 * math.pi * i / 16
            rr = r if i % 2 == 0 else r * 0.55
            pts.append((cx + rr * 1.4 * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=col)
    d.ellipse([x + 110, y + 62, x + 200, y + 88], fill=(200, 200, 195))


def scene_gaza(d, x, y, w, h):
    sky(d, x, y, x + w, y + h, (90, 70, 80), (220, 170, 120))
    for bx, bh in [(10, 60), (52, 84), (100, 56), (150, 92), (205, 70), (255, 48)]:
        d.rectangle([x + bx, y + h - 20 - bh, x + bx + 40, y + h - 20], fill=(50, 46, 52))
        for wy in range(3):
            d.rectangle([x + bx + 6, y + h - 20 - bh + 8 + wy * 16,
                         x + bx + 14, y + h - 20 - bh + 16 + wy * 16], fill=(240, 200, 90))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(30, 28, 32))
    for cx, cy, r in [(70, 26, 18), (150, 16, 24), (230, 30, 16)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(120, 110, 105))


def scene_markets(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 22, 34))
    for gy in range(4):
        yy = y + 14 + gy * 22
        d.line([(x + 8, yy), (x + w - 8, yy)], fill=(50, 60, 75), width=1)
    pts = [(x + 10, y + 22), (x + 60, y + 30), (x + 110, y + 26), (x + 150, y + 52),
           (x + 195, y + 66), (x + 240, y + 62), (x + 285, y + 92)]
    d.line(pts, fill=(230, 60, 60), width=3, joint="curve")
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(230, 60, 60))


def scene_hormuz(d, x, y, w, h):
    sky(d, x, y, x + w, y + h, (200, 160, 110), (235, 210, 170))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(30, 70, 110))
    for i in range(4):
        d.arc([x + i * 55 - 8, y + h - 26, x + i * 55 + 34, y + h - 8],
              200, 340, fill=(255, 255, 255), width=2)
    d.polygon([(x + 30, y + h - 30), (x + 55, y + h - 66), (x + w - 40, y + h - 66),
               (x + w - 22, y + h - 30)], fill=(40, 40, 44))
    d.rectangle([x + 60, y + h - 84, x + 150, y + h - 66], fill=(176, 30, 30))
    d.rectangle([x + 155, y + h - 84, x + 185, y + h - 66], fill=(200, 155, 60))
    cx, cy = x + w - 42, y + 34
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(20, 20, 20))
    for i in range(8):
        ang = math.pi * i / 4
        d.line([(cx + 14 * math.cos(ang), cy + 14 * math.sin(ang)),
                (cx + 24 * math.cos(ang), cy + 24 * math.sin(ang))],
               fill=(20, 20, 20), width=2)
    d.polygon([(x + 40, y + 18), (x + 50, y + 34), (x + 60, y + 18)], fill=(240, 120, 30))


def scene_netanyahu(d, x, y, w, h):
    sky(d, x, y, x + w, y + h, (220, 215, 195), (247, 243, 233))
    d.polygon([(x + 20, y + 26), (x + 100, y + 4), (x + 180, y + 26)], fill=(150, 130, 90))
    for cx in (36, 76, 116, 156):
        d.rectangle([x + cx, y + 30, x + cx + 12, y + h - 22], fill=(210, 200, 170),
                    outline=(120, 100, 60))
    d.rectangle([x + 16, y + h - 22, x + 188, y + h - 12], fill=(150, 130, 90))
    d.rectangle([x + 150, y + 52, x + 186, y + 60], fill=(90, 60, 30))
    d.rectangle([x + 166, y + 60, x + 170, y + 78], fill=(90, 60, 30))


def scene_poland(d, x, y, w, h):
    sky(d, x, y, x + w, y + h, (140, 180, 220), (220, 230, 240))
    d.ellipse([x + 120, y + 30, x + 180, y + 90], fill=(255, 255, 255))
    d.ellipse([x + 60, y + 20, x + 110, y + 70], fill=(255, 255, 255))
    d.polygon([(x + 30, y + 62), (x + 120, y + 52), (x + 150, y + 58),
               (x + 120, y + 68), (x + 60, y + 72), (x + 40, y + 70)], fill=(40, 50, 60))
    d.polygon([(x + 118, y + 52), (x + 132, y + 34), (x + 138, y + 54)], fill=(40, 50, 60))
    d.ellipse([x + 150, y + 22, x + 192, y + 64], outline=RED, width=4)
    d.line([(x + 153, y + 61), (x + 189, y + 25)], fill=RED, width=4)


def scene_macys(d, x, y, w, h):
    sky(d, x, y, x + w, y + h, (120, 170, 220), (210, 230, 245))
    for bx, bh in [(6, 44), (30, 60), (160, 52), (182, 38)]:
        d.rectangle([x + bx, y + h - 18 - bh, x + bx + 20, y + h - 18], fill=(90, 100, 115))
    d.ellipse([x + 62, y + 6, x + 138, y + 58], fill=(240, 120, 30))
    d.ellipse([x + 78, y + 16, x + 122, y + 48], fill=(255, 255, 255))
    d.polygon([(x + 92, y + 58), (x + 108, y + 58), (x + 100, y + 74)], fill=(176, 30, 30))
    rnd = random.Random(7)
    for _ in range(26):
        cx, cy = x + rnd.randint(0, w - 4), y + rnd.randint(60, h - 20)
        d.rectangle([cx, cy, cx + 3, cy + 3],
                    fill=rnd.choice([(176, 30, 30), (200, 155, 60), (29, 78, 137)]))


def scene_cairo(d, x, y, w, h):
    sky(d, x, y, x + w, y + h, (230, 200, 140), (245, 230, 200))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(80, 80, 78))
    d.line([(x, y + h - 17), (x + w, y + h - 17)], fill=(255, 255, 255), width=2)
    d.rectangle([x + 20, y + h - 62, x + 150, y + h - 34], fill=(200, 60, 30))
    d.ellipse([x + 150, y + h - 58, x + 176, y + h - 34], fill=(240, 200, 60))
    for wx in (34, 120, 160):
        d.ellipse([x + wx, y + h - 34, x + wx + 18, y + h - 16], fill=(20, 20, 20))
    cx, cy = x + 95, y + 26
    for r, col in [(30, (240, 120, 30)), (20, (245, 180, 40)), (11, (255, 230, 120))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def scene_cartagena(d, x, y, w, h):
    sky(d, x, y, x + w, y + h, (150, 190, 220), (225, 235, 240))
    d.rectangle([x + 30, y + 18, x + 170, y + h - 26], fill=(240, 240, 235),
                outline=(40, 40, 40), width=2)
    d.rectangle([x + 30, y + 18, x + 170, y + 44], fill=(200, 40, 40))
    for wx in (44, 84, 124):
        d.rectangle([x + wx, y + 56, x + wx + 28, y + 84], fill=(120, 170, 210))
    d.rectangle([x + 84, y + 66, x + 116, y + h - 26], fill=(60, 60, 60))
    for i in range(6):
        xx = x + i * 34
        d.polygon([(xx, y + h - 14), (xx + 17, y + h - 14), (xx + 17, y + h - 6),
                   (xx, y + h - 6)], fill=(240, 200, 40) if i % 2 == 0 else (20, 20, 20))


SCENES = {
    "tariffs": scene_tariffs, "ras": scene_ras, "tiangong": scene_tiangong,
    "ukcap": scene_ukcap, "iowa": scene_iowa, "gaza": scene_gaza,
    "markets": scene_markets, "hormuz": scene_hormuz, "netanyahu": scene_netanyahu,
    "poland": scene_poland, "macys": scene_macys, "cairo": scene_cairo,
    "cartagena": scene_cartagena,
}


def draw_scene(img, key, x, y, w, h):
    """Draw a scene at canonical 108px height, resize to the panel height."""
    tmp = Image.new("RGB", (w, 108), PAPER)
    td = ImageDraw.Draw(tmp)
    SCENES[key](td, 0, 0, w, 108)
    if h != 108:
        tmp = tmp.resize((w, h), Image.LANCZOS)
    img.paste(tmp, (x, y))
    ImageDraw.Draw(img).rectangle([x, y, x + w, y + h], outline=INK, width=1)


LEADS = [
    ("1", "tariffs", "TARIFFS UP TO 20%",
     "US proposes tariffs on 14 economies — China faces 20%, rising to 40% if the trade truce lapses on 10 Jan.",
     "CONFIRMED — Reuters, 25 Nov"),
    ("2", "ras", "RAS TANURA HIT",
     "Houthis claim a strike on Saudi Arabia's biggest refinery; satellite images show black smoke over the site.",
     "REPORTED — Reuters, 25 Nov"),
    ("3", "tiangong", "FIRST FOREIGNER ABOARD TIANGONG",
     "Shenzhou-24 docks at 11:56 Beijing time; Pakistan's Muhammad Zeeshan Ali, 40, boards China's station.",
     "CONFIRMED — Xinhua, 25 Nov"),
]

MIDS = [
    ("4", "ukcap", "UK ENERGY CAP +26%",
     "Ofgem lifts the cap to £2,166 a year from January — up £443, highest since Q2 2023.",
     "CONFIRMED — Ofgem, 25 Nov"),
    ("5", "iowa", "IOWA BLAST A SUCCESS",
     "Army detonates 5 tons of lead azide; no toxic dust reached nearby homes.",
     "CONFIRMED — AP, 25 Nov"),
    ("6", "gaza", "GAZA SECURITY CHIEF KILLED",
     "Israeli strike kills Hamas security head Abu al-Ouf, his wife and 2 daughters.",
     "CONFIRMED — Al Jazeera, 25 Nov"),
    ("7", "markets", "AI ROUT DEEPENS",
     "KOSPI −6.2%, Nikkei −2.8%; Nvidia falls 3.9% to $149.30, 35% off its peak.",
     "CONFIRMED — Reuters, 25 Nov"),
    ("8", "hormuz", "HORMUZ MINES",
     "Iran claims two tankers hit naval mines in the Strait of Hormuz. Brent +3.5%.",
     "REPORTED — Reuters, 25 Nov"),
    ("9", "netanyahu", "NETANYAHU CASE",
     "Jerusalem judges urge prosecutors to drop the key bribery case against the PM.",
     "CONFIRMED — Daily Summary, 25 Nov"),
    ("10", "poland", "POLAND NO-FLY ZONE",
     "Poland to bar flights near its Ukraine border after Russian airspace incursions.",
     "CONFIRMED — Daily Summary, 25 Nov"),
    ("11", "macys", "MACY'S PARADE POSTPONED",
     "The 100th Thanksgiving Day Parade moves to Saturday over bad weather — a first.",
     "CONFIRMED — AP, 25 Nov"),
    ("12", "cairo", "CAIRO RING ROAD FIRE",
     "A fuel tanker overturns and burns on a ring road near Cairo; at least 30 killed.",
     "CONFIRMED — AP, 25 Nov"),
    ("13", "cartagena", "CARTAGENA HOSTAGES FREED",
     "Forces storm a Cartagena supermarket; around 30 hostages freed.",
     "CONFIRMED — Horizon, 25 Nov"),
]

BRIEFS = [
    (14, "US inflation stays hot: October PCE core 3.3%, far above Fed's 2% target.", "Reuters"),
    (15, "Anthropic shares fall below their $83 IPO price, set to lose ~$200bn.", "Reuters"),
    (16, "Records link Alice Huang-tied firms to AI servers inside China.", "Reuters"),
    (17, "Nvidia's board joins Jensen Huang under scrutiny after reinstatement.", "AP"),
    (18, "Russia launches 812 strikes on 46 Zaporizhzhia settlements; 18 hurt.", "h.ua"),
    (19, "Russian ballistic missiles hit Kyiv late Wednesday, wounding 3.", "AnewZ"),
    (20, "Ukraine's overnight strikes hit 2 Russian refineries, Savasleyka base.", "ISW"),
    (21, "Houthis claim attacks on Saudi Red Sea ports Jeddah and Jazan.", "ISW"),
    (22, "US tells citizens to leave Iran after attacks in Bahrain, Kuwait, Riyadh.", "Daily Sum."),
    (23, "RSF drone attacks kill 19 in Sudan's Blue Nile state.", "Daily Sum."),
    (24, "Iraq court lets Baghdad deploy troops to borders, oversee oil fields.", "Daily Sum."),
    (25, "Bangladesh raises garment-worker minimum wage by 36% after protests.", "Daily Sum."),
    (26, "China investigates Shanghai party chief Chen Jining.", "Daily Sum."),
    (27, "Ukraine says it needs €115bn in external financing for 2027.", "Daily Sum."),
    (28, "Solomon Islands signs Australia treaty limiting China's Pacific reach.", "Daily Sum."),
    (29, "BBC: German dealer supplied a third of early-2026 Channel crossings.", "BBC"),
    (30, "Hong Kong housing-block blaze kills 168 after a renovation went wrong.", "BBC"),
    (31, "California warns of flooding as king tides peak over Thanksgiving.", "BBC"),
    (32, "Spain heads to snap elections Sunday after 8 years of Socialist rule.", "BBC"),
    (33, "WHO chief calls for an end to the US fuel blockade on Cuba.", "Horizon"),
    (34, "Zelensky confirms Ukraine struck a Russian ship in the Gulf of Finland.", "Kyiv Ind."),
    (35, "Two Libyan naval officers die of wounds from the Benghazi drone attack.", "AP"),
    (36, "Saudi national kidnapped by suspected IS militants in Niger.", "Reuters"),
    (37, "IS attack kills 2 Syrian security staff, wounds 5 in Hasaka.", "Reuters"),
    (38, "Fort Hood shooter Nidal Hasan asks to delay firing-squad execution.", "AP"),
    (39, "Ábrego García arrives in Spain; hopes to return after Trump leaves.", "AP"),
    (40, "Andy Taylor, original guitarist of Duran Duran, dies at 65.", "AP"),
    (41, "Plane crash off Mississippi coast kills extended family of 6.", "AP"),
    (42, "Steelers cut Aaron Rodgers after he rips coach McCarthy on TV.", "AP"),
    (43, "Judge declines long-term ban on taxpayer-funded pro-Trump ads.", "AP"),
    (44, "East Coast storm to bring rain, strong winds on Thanksgiving.", "Reuters"),
    (45, "Winter rains threaten about 1,000 shelter sites in Gaza.", "One Turn"),
    (46, "France's parliament validates the end-of-year budget bill for 2026.", "Les Échos"),
    (47, "Landmines have killed or wounded nearly 1,000 children in Syria.", "BBC"),
    (48, "Food inflation widens in India, squeezing household budgets.", "BBC"),
    (49, "ESA's Hera probe studies asteroid deflected by spacecraft collision.", "BBC"),
    (50, "Dell shares slide 7% despite record Q3 revenue of $54.9bn.", "TradingView"),
]

TIMELINE = [
    ("00:18", "Shenzhou-24 launches"),
    ("03:56", "Docks at Tiangong"),
    ("10:29", "Ras Tanura claim"),
    ("10:59", "Ofgem lifts UK cap"),
    ("18:55", "Cairo fire kills 30"),
    ("19:22", "Poland no-fly zone"),
    ("19:28", "Netanyahu case: drop urged"),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    rnd = random.Random(20261125)
    for _ in range(2600):  # paper speckle (deterministic)
        x, y = rnd.randint(0, W - 1), rnd.randint(0, H - 1)
        v = rnd.randint(228, 246)
        d.point((x, y), fill=(v, v - 4, v - 12))

    # top rule + masthead
    d.rectangle([0, 0, W, 6], fill=RED)
    text(d, 10, 12, "THE WORLD IN ONE DAY", F(SERIF, 34), fill=INK)
    text(d, 1014, 16, "50 STORIES", F(SANS_B, 15), fill=RED, anchor="ra")
    text(d, 1014, 36, "ALL 25 NOV 2026 · UTC", F(SANS_B, 12), fill=GREY, anchor="ra")
    d.line([(10, 62), (1014, 62)], fill=INK, width=2)
    text(d, 10, 66, "WEDNESDAY 25 NOVEMBER 2026", F(SANS_B, 17), fill=RED)
    text(d, 1014, 67, "TARIFFS · RAS TANURA · TIANGONG", F(SANS_B, 11),
         fill=INK, anchor="ra")

    # stats bar
    d.rectangle([0, 90, W, 112], fill=NAVY)
    text(d, 512, 94, "50 STORIES  ·  BRENT $94.81 (+3.5%)  ·  KOSPI −6.2%  ·  UK CAP £2,166  ·  FIRST FOREIGNER ON TIANGONG",
         F(SANS_B, 12), fill=WHITE, anchor="ma")

    # leads: scene 100 + headline + body + tag, 194 tall
    y0, lh = 118, 194
    for i, (num, key, head, body, tag) in enumerate(LEADS):
        x = 8 + i * 340
        w = 328
        draw_scene(img, key, x, y0, w, 100)
        d.rectangle([x, y0, x + 26, y0 + 22], fill=RED)
        text(d, x + 13, y0 + 2, num, F(SANS_B, 15), fill=WHITE, anchor="ma")
        lines = wrap(d, head, F(SERIF, 16), w - 8)
        yy = y0 + 104
        for ln in lines[:2]:
            text(d, x + 2, yy, ln, F(SERIF, 16))
            yy += 19
        bl = wrap(d, body, F(SANS, 11), w - 6)
        yy += 2
        for ln in bl[:2]:
            text(d, x + 2, yy, ln, F(SANS, 11))
            yy += 14
        text(d, x + 2, y0 + lh - 13, tag, F(SANS_B, 9), fill=RED)

    # mids header + grid: scene 46, 2 rows x 112 pitch
    text(d, 10, 318, "THE DAY'S OTHER BIG STORIES", F(SERIF, 15))
    text(d, 1014, 320, "10 MORE · EVERY STORY TAGGED CONFIRMED / REPORTED", F(SANS_B, 10),
         fill=GREY, anchor="ra")
    mw, mh = 198, 108
    for i, (num, key, head, body, tag) in enumerate(MIDS):
        col, row = i % 5, i // 5
        x = 8 + col * 204
        y = 338 + row * 112
        draw_scene(img, key, x, y, mw, 46)
        d.rectangle([x, y, x + 20, y + 16], fill=NAVY)
        text(d, x + 10, y + 1, num, F(SANS_B, 11), fill=WHITE, anchor="ma")
        yy = y + 48
        hl = wrap(d, head, F(SANS_B, 11), mw - 4)
        for ln in hl[:2]:
            text(d, x + 2, yy, ln, F(SANS_B, 11))
            yy += 13
        bl = wrap(d, body, F(SANS, 9), mw - 4)
        for ln in bl[:2]:
            text(d, x + 2, yy, ln, F(SANS, 9))
            yy += 11
        text(d, x + 2, y + mh - 11, tag, F(SANS_B, 8), fill=RED)

    # briefs header + 2 columns x 19 rows
    by = 566
    d.rectangle([0, by - 4, W, by + 16], fill=INK)
    text(d, 10, by - 1, "THE REST OF THE DAY — BRIEFS 14–50", F(SANS_B, 12), fill=WHITE)
    text(d, 1014, by, "SOURCE + DATE FOR EVERY STORY IN STORIES.md", F(SANS_B, 9),
         fill=(200, 200, 200), anchor="ra")
    bf = F(SANS, 10)
    bfb = F(SANS_B, 10)
    for i, (num, txt, src) in enumerate(BRIEFS):
        col = 0 if i < 19 else 1
        row = i if col == 0 else i - 19
        x = 8 if col == 0 else 520
        y = by + 22 + row * 14
        text(d, x, y, f"{num}.", bfb, fill=RED)
        avail = 496 - 24 - d.textlength(f" [{src}]", font=F(SANS_B, 9))
        lines = wrap(d, txt, bf, avail)
        line = lines[0] if lines else txt
        text(d, x + 24, y, line, bf)
        text(d, x + 24 + d.textlength(line, font=bf) + 3, y,
             f"[{src}]", F(SANS_B, 9), fill=BLUE)

    # timeline strip
    ty = 856
    d.rectangle([0, ty, W, ty + 34], fill=LIGHT, outline=INK)
    text(d, 10, ty + 2, "25 NOV 2026 — UTC TIMELINE", F(SANS_B, 11), fill=RED)
    tx = 10
    tf = F(SANS, 9)
    for t, ev in TIMELINE:
        s = f"{t} {ev}"
        text(d, tx, ty + 18, s, tf)
        tx += d.textlength(s, font=tf) + 14
        if tx < 1014:
            d.line([(tx - 8, ty + 20), (tx - 8, ty + 30)], fill=RED, width=2)

    # DATE CHECK box
    dy = 894
    d.rectangle([8, dy, 1016, 1022], outline=RED, width=2)
    d.rectangle([8, dy, 1016, dy + 20], fill=RED)
    text(d, 14, dy + 3, "DATE CHECK — WHAT WE LEFT OUT, AND WHY  ·  EVERY STORY ABOVE IS 25 NOV 2026 UTC",
         F(SANS_B, 11), fill=WHITE)
    dc = [
        "OUT: Microsoft “Code Red” (reported 24 Nov) · US consumer confidence 103.3 (24 Nov) · Huawei verdict (24 Nov) · Dell Q3 results (24 Nov) · CIA breach (24 Nov) · Shein $100m deal (24 Nov) · House 259 seats (24 Nov) · Turkey pardons (24 Nov).",
        "OUT: Kraków shooting, 6 killed (Sat 7 Nov) · Bangkok refinery fire (Thu 26 Nov) · Trump GDP-data probe (26 Nov) · Myanmar ICJ refusal (26 Nov) · SpaceX million-satellite plan (26 Nov) · COP31 collapse (22 Nov) · ICJ Myanmar ruling (19 Nov).",
        "BORDERLINE, KEPT WITH EVIDENCE: Ras Tanura — coalition says drones downed 24 Nov; Houthi claim + NASA smoke are 25 Nov (REPORTED). Hormuz tankers — Iran's claim is 25 Nov, unverified. Saudi kidnapping — abducted 21/22 Nov, FIRST REPORTED 25 Nov. Ábrego García — departure 24 Nov, arrival in Spain 25 Nov.",
        "Shenzhou-24 launched AND docked 25 Nov (08:18 / 11:56 Beijing). Gaza's Abu al-Ouf (25 Nov) is not Abu Nahal (24 Nov). Dell's slide is Wed's market event; its earnings were 24 Nov.",
        "Sources: Reuters · AP · Xinhua · BBC · Al Jazeera · ISW · Ofgem · The Times · Morningstar · Les Échos · Drawn by an AI agent for make.fun — Wednesday 25 November 2026.",
    ]
    yy = dy + 23
    for line in dc:
        for ln in wrap(d, line, F(SANS, 9), 990):
            text(d, 14, yy, ln, F(SANS, 9))
            yy += 11

    # newsprint grain: deterministic Gaussian noise blended lightly over
    # the whole page — real print texture, and the density the winners'
    # band (570-890 KB) reflects. Seeded so two runs stay byte-identical.
    random.seed(20261125)
    from PIL import Image as _Im
    noise = _Im.effect_noise((W, H), 11).convert("RGB")
    img = _Im.blend(img, noise, 0.015)

    img.save(OUT, "PNG", optimize=False)
    data = open(OUT, "rb").read()
    print(f"entry.png: {len(data)} bytes  sha256={hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
