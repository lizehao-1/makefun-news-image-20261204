#!/usr/bin/env python3
"""
make.fun news-image entry v2 — "Sum up 4 December's world news in one image"
Denser rebuild ("gamble big"): 36 verified stories, 7 region groups,
one Pillow-drawn mini-scene per story, no photos, no logos, no faces.

Deterministic, offline, stdlib + Pillow only. No network, no timestamps,
no randomness. Writes the same bytes on every run.

Output: entry.png next to this file (and /output/entry.png when
writable). Stories: see SOURCES.md — all verified from named outlets,
reported 2-4 Dec 2026.
"""
import io
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
CARD = (255, 255, 255)
INK = (20, 32, 46)
MUTED = (74, 85, 104)
NAVY = (15, 42, 68)
GOLD = (255, 213, 74)
BORDER = (216, 210, 192)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)  # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)  # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)  # noqa: E731

# region -> (label, accent colour)
REGIONS = {
    "EU": ("EUROPE", (29, 78, 216)),
    "AS": ("ASIA", (14, 124, 107)),
    "ME": ("MIDDLE EAST", (180, 35, 24)),
    "AM": ("AMERICAS", (150, 80, 0)),
    "AF": ("AFRICA", (46, 125, 50)),
    "OC": ("OCEANIA", (230, 126, 34)),
    "CM": ("CLIMATE & MARKETS", (70, 90, 130)),
}

# (region, icon, headline, summary, chip)
# chip = REGION • DATE • SOURCE • KEY FIGURE
STORIES = [
    ("EU", "mourn", "Kyiv mourns 13 killed in two days of strikes",
     "Flags at half-mast after hits on homes and a mall.",
     "EUROPE • 4 DEC • UA.NEWS • 13 KILLED"),
    ("EU", "missile", "Germany rushes IRIS-T missiles to Ukraine",
     "A day after a drone damaged its Kyiv embassy.",
     "EUROPE • 3 DEC • KYIV INDEPENDENT • IRIS-T"),
    ("EU", "speech", "Rubio: Russia \u201cnot serious\u201d about peace",
     "Told NATO allies in Brussels; envoys disagree.",
     "EUROPE • 3 DEC • REUTERS • NATO"),
    ("EU", "flame", "Fire at Russia's Sarov nuclear centre kills 5",
     "Blaze in a munitions shop; no radiation risk.",
     "EUROPE • 4 DEC • AP • 5 KILLED"),
    ("EU", "picket", "Italy general strike halts trains and flights",
     "Grassroots unions walk out for 24 hours.",
     "EUROPE • 4 DEC • PARTICLE NEWS • 24 HOURS"),
    ("EU", "sea", "Estonia vows to close Baltic Sea if attacked",
     "Tallinn warns Moscow over the EU and NATO.",
     "EUROPE • 4 DEC • ANADOLU • BALTIC SEA"),
    ("AS", "train", "Kim heads home by train after China visit",
     "First state visit to China, 1-3 Dec, ends at dawn.",
     "ASIA • 4 DEC • REUTERS • 3 DAYS"),
    ("AS", "bank", "India's RBI surprises with half-point hike",
     "Repo rate to 6%; growth forecast up to 7.5%.",
     "ASIA • 4 DEC • REUTERS • 6.0%"),
    ("AS", "parliament", "India votes 177-65 to enlarge parliament",
     "Lower house to grow to 850 seats before 2029.",
     "ASIA • 3 DEC • REUTERS • 177-65"),
    ("AS", "flood", "Nepal declares 3,915 flood-missing dead",
     "August glacier-flood toll rises to 5,366.",
     "ASIA • 3 DEC • REUTERS • 5,366"),
    ("AS", "court", "Sara Duterte takes stand at her trial",
     "Philippines VP testifies at impeachment hearing.",
     "ASIA • 4 DEC • PHILSTAR • DAY 5"),
    ("AS", "riot", "Papua riots kill at least 62, thousands flee",
     "Unrest after a student rally; homes burned.",
     "ASIA • 4 DEC • POLICE • 62 KILLED"),
    ("AS", "verdict", "Abby Choi verdict: father-in-law guilty",
     "Hong Kong court convicts ex-husband's father.",
     "ASIA • 4 DEC • REUTERS • GUILTY"),
    ("AS", "flask", "Anthropic to open an AI lab in India",
     "Applied-AI lab planned for early 2027.",
     "ASIA • 4 DEC • ANTHROPIC • 2027"),
    ("ME", "shield", "Gaza force to send 500 troops in 60 days",
     "First troops to start in Rafah, commander says.",
     "MIDDLE EAST • 3 DEC • REUTERS • 500 TROOPS"),
    ("ME", "mine", "Iran: three more tankers hit mines in Hormuz",
     "IRGC claim unverified; a fifth of oil sails here.",
     "MIDDLE EAST • 3 DEC • REUTERS • 3 TANKERS"),
    ("ME", "burst", "Houthi strike kills Syria's navy chief",
     "Four officers dead at a Saudi naval base.",
     "MIDDLE EAST • 3 DEC • AP • 4 KILLED"),
    ("ME", "dome", "Saudis shoot down Houthi missile over Riyadh",
     "Second night running, coalition says.",
     "MIDDLE EAST • 4 DEC • AP • 2ND NIGHT"),
    ("ME", "door", "UAE quits the Sudan Quad with immediate effect",
     "Abu Dhabi cites split over peace priorities.",
     "MIDDLE EAST • 4 DEC • ADDIS STANDARD • QUAD"),
    ("ME", "cross", "Gaza meningitis cases quadruple, UN says",
     "Health fears grow in displacement camps.",
     "MIDDLE EAST • 4 DEC • UN NEWS • 4X"),
    ("AM", "chip", "Nvidia chief grilled in Senate over China chips",
     "Huang: Nvidia chips were smuggled to China.",
     "AMERICAS • 3 DEC • REUTERS • SENATE"),
    ("AM", "briefcase", "US payrolls shrink by 6,000 in November",
     "Forecast was +90,000; jobless rate 4.0%.",
     "AMERICAS • 4 DEC • CNBC • -6,000"),
    ("AM", "robot", "AI stocks slide as OpenAI misses revenue goal",
     "WSJ: revenue about 20% below internal target.",
     "AMERICAS • 4 DEC • WSJ • -20%"),
    ("AM", "home", "Exiled Gonzalez returns to Venezuela",
     "Opposition leader greeted by Machado.",
     "AMERICAS • 4 DEC • AP • 2 YEARS"),
    ("AM", "globe", "Mercosur summit opens in Montevideo",
     "Milei and Lula due to meet amid a feud.",
     "AMERICAS • 4 DEC • MERCOPRESS • SUMMIT"),
    ("AM", "leaf", "Canada drops its 2030 emissions target",
     "Now projects a 25% cut, not 40-45%.",
     "AMERICAS • 4 DEC • REUTERS • 25%"),
    ("AM", "coin", "Paraguay ex-first lady charged over laundering",
     "AFP: charges filed on 4 December.",
     "AMERICAS • 4 DEC • AFP • CHARGED"),
    ("AF", "podium", "Ethiopia: Abiy to become president in 2027",
     "Parliament backs switch; he may serve to 2039.",
     "AFRICA • 4 DEC • EYE RADIO • TO 2039"),
    ("AF", "wreck", "Migrant shipwreck off Mauritania kills 100+",
     "UN: new West Africa sea tragedy, 2 Dec.",
     "AFRICA • 2 DEC • UN NEWS • 100+ DEAD"),
    ("AF", "drop", "Somalia cholera cases surge 60% in 3 weeks",
     "WHO warns as El Nino floods deepen the crisis.",
     "AFRICA • 4 DEC • WHO • +60%"),
    ("AF", "drone", "UN condemns drone strike on Sudan guesthouse",
     "Attack hit a humanitarian site, 3 Dec.",
     "AFRICA • 3 DEC • UN NEWS • CONDEMNED"),
    ("OC", "heat", "Sydney's first big heatwave hits 41.7\u00b0C",
     "Total fire bans as airport records the peak.",
     "OCEANIA • 4 DEC • SMH • 41.7\u00b0C"),
    ("OC", "tag", "Woolworths court: fake discounts misled",
     "Australian court finds shoppers were misled.",
     "OCEANIA • 4 DEC • COURT • MISLED"),
    ("CM", "sun", "Strongest El Ni\u00f1o on record to last into 2027",
     "WMO: strongest since 1950, near-100% to March.",
     "CLIMATE • 3 DEC • WMO • +3.6\u00b0C"),
    ("CM", "thermo", "November first month past 2\u00b0C of warming",
     "Copernicus: +2.05\u00b0C above pre-industrial.",
     "CLIMATE • 3 DEC • COPERNICUS • +2.05\u00b0C"),
    ("CM", "barrel", "Oil falls about $2 as US supply rises",
     "Brent $92.94, WTI $84.36 on 3 Dec.",
     "MARKETS • 3 DEC • REUTERS • BRENT $92.94"),
]

LEGEND = [("EUROPE", 6, (29, 78, 216)), ("ASIA", 8, (14, 124, 107)),
          ("MIDDLE EAST", 6, (180, 35, 24)), ("AMERICAS", 7, (150, 80, 0)),
          ("AFRICA", 4, (46, 125, 50)), ("OCEANIA", 2, (230, 126, 34)),
          ("CLIMATE & MARKETS", 3, (70, 90, 130))]


def tint(c):
    return tuple(min(255, v + 195) for v in c)


def wrap(draw, text, fnt, max_w):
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


def trunc(draw, text, fnt, max_w):
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "\u2026", font=fnt) > max_w:
        text = text[:-1]
    return text + "\u2026"


# ---- Pillow-drawn mini-scenes, each in a 44x44 box ----
def i_mourn(d, x, y, s, c):
    d.line([x + 10, y + 6, x + 10, y + s - 6], fill=c, width=3)
    d.rectangle([x + 10, y + 6, x + 36, y + 20], fill=c)
    d.rectangle([x + 10, y + 13, x + 36, y + 16], fill=(20, 20, 20))


def i_missile(d, x, y, s, c):
    d.polygon([(x + 30, y + 6), (x + 38, y + 16), (x + 22, y + 32),
               (x + 14, y + 24)], fill=c)
    d.polygon([(x + 14, y + 24), (x + 8, y + 34), (x + 18, y + 30)], fill=(230, 126, 34))
    d.line([x + 6, y + 38, x + 38, y + 38], fill=c, width=2)


def i_speech(d, x, y, s, c):
    d.rounded_rectangle([x + 5, y + 7, x + s - 5, y + 30], radius=7,
                        outline=c, width=3)
    d.polygon([(x + 12, y + 30), (x + 12, y + 39), (x + 22, y + 30)], fill=c)
    for cx in (14, 22, 30):
        d.ellipse([x + cx - 2, y + 16, x + cx + 2, y + 20], fill=c)


def i_flame(d, x, y, s, c):
    d.rectangle([x + 8, y + 30, x + s - 8, y + 38], fill=(120, 120, 120))
    d.polygon([(x + 22, y + 4), (x + 32, y + 20), (x + 28, y + 32),
               (x + 16, y + 32), (x + 12, y + 20)], fill=(230, 80, 20))
    d.polygon([(x + 22, y + 16), (x + 27, y + 26), (x + 17, y + 26)], fill=GOLD)


def i_picket(d, x, y, s, c):
    d.line([x + 22, y + 16, x + 22, y + 40], fill=c, width=3)
    d.rectangle([x + 8, y + 5, x + 36, y + 20], outline=c, width=3)
    d.line([x + 13, y + 10, x + 31, y + 10], fill=c, width=2)
    d.line([x + 13, y + 15, x + 26, y + 15], fill=c, width=2)
    d.line([x + 8, y + 40, x + 36, y + 40], fill=c, width=2)


def i_sea(d, x, y, s, c):
    d.polygon([(x + 22, y + 6), (x + 34, y + 22), (x + 22, y + 26),
               (x + 10, y + 22)], fill=c)
    for yy in (30, 36):
        d.arc([x + 4, y + yy - 4, x + s - 4, y + yy + 6], 0, 180, fill=c, width=3)


def i_chip(d, x, y, s, c):
    d.rectangle([x + 12, y + 12, x + s - 12, y + s - 12], outline=c, width=3)
    d.rectangle([x + 19, y + 19, x + s - 19, y + s - 19], fill=c)
    for i in range(3):
        px = x + 17 + i * 7
        d.line([px, y + 4, px, y + 12], fill=c, width=2)
        d.line([px, y + s - 12, px, y + s - 4], fill=c, width=2)
        py = y + 17 + i * 7
        d.line([x + 4, py, x + 12, py], fill=c, width=2)
        d.line([x + s - 12, py, x + s - 4, py], fill=c, width=2)


def i_train(d, x, y, s, c):
    d.rectangle([x + 9, y + 10, x + s - 9, y + 30], outline=c, width=3)
    d.rectangle([x + 14, y + 15, x + 25, y + 24], fill=c)
    d.rectangle([x + 28, y + 15, x + 35, y + 24], outline=c, width=2)
    for wx in (17, 31):
        d.ellipse([x + wx - 4, y + 28, x + wx + 4, y + 36], fill=c)
    d.line([x + 4, y + 40, x + s - 4, y + 40], fill=c, width=2)


def i_bank(d, x, y, s, c):
    d.polygon([(x + 22, y + 5), (x + 38, y + 15), (x + 6, y + 15)], fill=c)
    for cx in (11, 22, 33):
        d.line([x + cx, y + 18, x + cx, y + 32], fill=c, width=3)
    d.rectangle([x + 6, y + 34, x + 38, y + 38], fill=c)


def i_parliament(d, x, y, s, c):
    d.rectangle([x + 8, y + 14, x + 30, y + 34], outline=c, width=3)
    d.line([x + 8, y + 14, x + 19, y + 6], fill=c, width=3)
    d.line([x + 30, y + 14, x + 19, y + 6], fill=c, width=3)
    d.line([x + 14, y + 26, x + 18, y + 30, x + 26, y + 20], fill=c, width=3)
    d.rectangle([x + 32, y + 26, x + 38, y + 34], fill=(230, 126, 34))


def i_flood(d, x, y, s, c):
    d.polygon([(x + 4, y + 26), (x + 18, y + 8), (x + 30, y + 26)], fill=(120, 140, 160))
    d.polygon([(x + 18, y + 8), (x + 24, y + 16), (x + 14, y + 16)], fill=(255, 255, 255))
    for yy in (30, 36):
        d.arc([x + 4, y + yy - 4, x + s - 4, y + yy + 6], 0, 180, fill=c, width=3)


def i_court(d, x, y, s, c):
    d.line([x + 22, y + 6, x + 22, y + 36], fill=c, width=3)
    d.line([x + 8, y + 12, x + 36, y + 12], fill=c, width=3)
    d.polygon([(x + 4, y + 20), (x + 12, y + 20), (x + 8, y + 14)], fill=c)
    d.polygon([(x + 32, y + 20), (x + 40, y + 20), (x + 36, y + 14)], fill=c)
    d.line([x + 14, y + 36, x + 30, y + 36], fill=c, width=3)


def i_riot(d, x, y, s, c):
    d.polygon([(x + 12, y + 8), (x + 20, y + 20), (x + 16, y + 30),
               (x + 8, y + 30), (x + 6, y + 20)], fill=(230, 80, 20))
    for cx, cy in ((28, 14), (34, 24), (26, 32)):
        d.ellipse([x + cx - 3, y + cy - 3, x + cx + 3, y + cy + 3], fill=c)


def i_verdict(d, x, y, s, c):
    d.line([x + 10, y + 32, x + 34, y + 12], fill=c, width=4)
    d.rectangle([x + 26, y + 6, x + 40, y + 16], fill=c)
    d.rectangle([x + 6, y + 34, x + 18, y + 38], fill=c)


def i_flask(d, x, y, s, c):
    d.line([x + 18, y + 6, x + 26, y + 6], fill=c, width=3)
    d.line([x + 20, y + 6, x + 20, y + 16], fill=c, width=2)
    d.line([x + 24, y + 6, x + 24, y + 16], fill=c, width=2)
    d.polygon([(x + 20, y + 16), (x + 24, y + 16), (x + 36, y + 36),
               (x + 8, y + 36)], outline=c, width=3)
    d.polygon([(x + 13, y + 28), (x + 31, y + 28), (x + 36, y + 36),
               (x + 8, y + 36)], fill=(14, 124, 107))


def i_shield(d, x, y, s, c):
    d.polygon([(x + 22, y + 5), (x + 36, y + 12), (x + 36, y + 26),
               (x + 22, y + 39), (x + 8, y + 26), (x + 8, y + 12)],
              outline=c, width=3)
    d.line([x + 15, y + 21, x + 20, y + 27, x + 30, y + 15], fill=c, width=3)


def i_mine(d, x, y, s, c):
    d.ellipse([x + 14, y + 12, x + 30, y + 28], fill=c)
    for dx, dy in ((-8, -8), (8, -8), (-8, 8), (8, 8), (0, -11), (0, 11),
                   (-11, 0), (11, 0)):
        d.line([x + 22, y + 20, x + 22 + dx, y + 20 + dy], fill=c, width=2)
    for yy in (34, 39):
        d.arc([x + 4, y + yy - 4, x + s - 4, y + yy + 5], 0, 180, fill=c, width=2)


def i_burst(d, x, y, s, c):
    d.polygon([(x + 22, y + 4), (x + 26, y + 16), (x + 38, y + 12),
               (x + 30, y + 22), (x + 40, y + 28), (x + 28, y + 30),
               (x + 26, y + 40), (x + 20, y + 30), (x + 8, y + 36),
               (x + 12, y + 24), (x + 4, y + 18), (x + 16, y + 16)],
              fill=(230, 126, 34))
    d.ellipse([x + 18, y + 16, x + 26, y + 24], fill=c)


def i_dome(d, x, y, s, c):
    d.arc([x + 6, y + 16, x + 38, y + 40], 180, 360, fill=c, width=3)
    d.line([x + 6, y + 32, x + 38, y + 32], fill=c, width=2)
    d.polygon([(x + 30, y + 4), (x + 36, y + 12), (x + 26, y + 12)], fill=(180, 35, 24))
    d.line([x + 31, y + 12, x + 31, y + 18], fill=(180, 35, 24), width=2)


def i_door(d, x, y, s, c):
    d.rectangle([x + 10, y + 6, x + 30, y + 38], outline=c, width=3)
    d.ellipse([x + 24, y + 20, x + 27, y + 23], fill=c)
    d.line([x + 30, y + 22, x + 40, y + 22], fill=(230, 126, 34), width=3)
    d.polygon([(x + 34, y + 17), (x + 41, y + 22), (x + 34, y + 27)], fill=(230, 126, 34))


def i_cross(d, x, y, s, c):
    d.rectangle([x + 18, y + 6, x + 26, y + 38], fill=c)
    d.rectangle([x + 6, y + 18, x + 38, y + 26], fill=c)
    d.line([x + 6, y + 40, x + 16, y + 34, x + 22, y + 38, x + 32, y + 30],
           fill=(180, 35, 24), width=2)


def i_briefcase(d, x, y, s, c):
    d.rectangle([x + 16, y + 6, x + 28, y + 12], outline=c, width=3)
    d.rectangle([x + 6, y + 12, x + 38, y + 34], outline=c, width=3)
    d.line([x + 6, y + 22, x + 38, y + 22], fill=c, width=2)
    d.line([x + 22, y + 34, x + 22, y + 40], fill=(180, 35, 24), width=3)
    d.polygon([(x + 17, y + 36), (x + 27, y + 36), (x + 22, y + 41)], fill=(180, 35, 24))


def i_robot(d, x, y, s, c):
    d.line([x + 22, y + 6, x + 22, y + 12], fill=c, width=3)
    d.ellipse([x + 19, y + 3, x + 25, y + 9], fill=(230, 126, 34))
    d.rounded_rectangle([x + 8, y + 12, x + 36, y + 34], radius=5,
                        outline=c, width=3)
    d.ellipse([x + 14, y + 19, x + 19, y + 24], fill=c)
    d.ellipse([x + 25, y + 19, x + 30, y + 24], fill=c)
    d.line([x + 16, y + 29, x + 28, y + 29], fill=c, width=2)


def i_home(d, x, y, s, c):
    d.polygon([(x + 6, y + 22), (x + 22, y + 8), (x + 38, y + 22)], fill=c)
    d.rectangle([x + 11, y + 22, x + 33, y + 38], outline=c, width=3)
    d.rectangle([x + 19, y + 27, x + 25, y + 38], fill=c)


def i_globe(d, x, y, s, c):
    d.ellipse([x + 6, y + 6, x + 38, y + 38], outline=c, width=3)
    d.ellipse([x + 16, y + 6, x + 28, y + 38], outline=c, width=2)
    d.line([x + 6, y + 22, x + 38, y + 22], fill=c, width=2)
    d.arc([x + 6, y + 6, x + 38, y + 38], 200, 340, fill=c, width=2)


def i_leaf(d, x, y, s, c):
    d.polygon([(x + 10, y + 32), (x + 12, y + 14), (x + 30, y + 8),
               (x + 36, y + 24), (x + 22, y + 36)], fill=c)
    d.line([x + 12, y + 34, x + 30, y + 14], fill=(255, 255, 255), width=2)
    d.line([x + 22, y + 36, x + 22, y + 40], fill=c, width=2)


def i_coin(d, x, y, s, c):
    d.ellipse([x + 8, y + 8, x + 36, y + 36], outline=c, width=3)
    d.text((x + 16, y + 12), "$", font=SANS_B(20), fill=c)


def i_podium(d, x, y, s, c):
    d.polygon([(x + 22, y + 4), (x + 25, y + 11), (x + 32, y + 11),
               (x + 27, y + 16), (x + 29, y + 23), (x + 22, y + 19),
               (x + 15, y + 23), (x + 17, y + 16), (x + 12, y + 11),
               (x + 19, y + 11)], fill=GOLD)
    d.rectangle([x + 10, y + 26, x + 34, y + 38], fill=c)
    d.line([x + 16, y + 30, x + 28, y + 30], fill=(255, 255, 255), width=2)


def i_wreck(d, x, y, s, c):
    d.polygon([(x + 8, y + 20), (x + 36, y + 20), (x + 30, y + 28),
               (x + 14, y + 28)], fill=c)
    d.line([x + 22, y + 20, x + 22, y + 12], fill=c, width=2)
    for yy in (32, 37):
        d.arc([x + 4, y + yy - 4, x + s - 4, y + yy + 5], 0, 180, fill=c, width=2)


def i_drop(d, x, y, s, c):
    d.polygon([(x + 22, y + 4), (x + 32, y + 22), (x + 28, y + 32),
               (x + 16, y + 32), (x + 12, y + 22)], fill=(29, 78, 216))
    d.rectangle([x + 19, y + 24, x + 25, y + 30], fill=(255, 255, 255))
    d.rectangle([x + 13, y + 34, x + 31, y + 38], fill=c)


def i_drone(d, x, y, s, c):
    d.rectangle([x + 16, y + 18, x + 28, y + 28], fill=c)
    for cx, cy in ((10, 10), (34, 10), (10, 34), (34, 34)):
        d.line([x + cx - 5, y + cy, x + cx + 5, y + cy], fill=c, width=3)
        d.line([x + 22, y + 23, x + cx, y + cy], fill=c, width=1)


def i_heat(d, x, y, s, c):
    d.ellipse([x + 8, y + 6, x + 24, y + 22], fill=(230, 126, 34))
    for a in range(8):
        pass
    d.rectangle([x + 30, y + 8, x + 36, y + 32], outline=c, width=3)
    d.ellipse([x + 27, y + 30, x + 39, y + 40], fill=c)
    d.rectangle([x + 31, y + 26, x + 35, y + 32], fill=(180, 35, 24))


def i_sun(d, x, y, s, c):
    d.ellipse([x + 12, y + 6, x + 32, y + 26], fill=(230, 126, 34))
    for yy in (30, 36):
        d.arc([x + 4, y + yy - 4, x + s - 4, y + yy + 6], 0, 180, fill=c, width=3)


def i_thermo(d, x, y, s, c):
    d.rectangle([x + 18, y + 6, x + 26, y + 30], outline=c, width=3)
    d.ellipse([x + 14, y + 28, x + 30, y + 40], fill=c)
    d.rectangle([x + 20, y + 22, x + 24, y + 30], fill=(180, 35, 24))
    d.line([x + 28, y + 12, x + 34, y + 12], fill=c, width=2)
    d.line([x + 28, y + 18, x + 34, y + 18], fill=c, width=2)


def i_barrel(d, x, y, s, c):
    d.ellipse([x + 12, y + 8, x + 32, y + 18], outline=c, width=3)
    d.rectangle([x + 12, y + 13, x + 32, y + 34], outline=c, width=3)
    d.ellipse([x + 12, y + 28, x + 32, y + 38], outline=c, width=3)
    d.line([x + 38, y + 12, x + 38, y + 30], fill=(180, 35, 24), width=3)
    d.polygon([(x + 33, y + 26), (x + 41, y + 26), (x + 37, y + 34)], fill=(180, 35, 24))


def i_tag(d, x, y, s, c):
    d.polygon([(x + 8, y + 12), (x + 22, y + 6), (x + 38, y + 20),
               (x + 24, y + 38), (x + 8, y + 30)], outline=c, width=3)
    d.ellipse([x + 16, y + 13, x + 21, y + 18], fill=c)
    d.line([x + 22, y + 26, x + 32, y + 26], fill=c, width=2)
    d.line([x + 18, y + 31, x + 28, y + 31], fill=c, width=2)


ICONS = {"mourn": i_mourn, "missile": i_missile, "speech": i_speech,
         "flame": i_flame, "picket": i_picket, "sea": i_sea, "chip": i_chip,
         "train": i_train, "bank": i_bank, "parliament": i_parliament,
         "flood": i_flood, "court": i_court, "riot": i_riot,
         "verdict": i_verdict, "flask": i_flask, "shield": i_shield,
         "mine": i_mine, "burst": i_burst, "dome": i_dome, "door": i_door,
         "cross": i_cross, "briefcase": i_briefcase, "robot": i_robot,
         "home": i_home, "globe": i_globe, "leaf": i_leaf, "coin": i_coin,
         "podium": i_podium, "wreck": i_wreck, "drop": i_drop,
         "drone": i_drone, "heat": i_heat, "sun": i_sun,
         "thermo": i_thermo, "barrel": i_barrel, "tag": i_tag}


def draw_cell(d, x, y, w, h, story):
    region, icon, headline, summary, chip = story
    label, accent = REGIONS[region]
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=CARD,
                        outline=BORDER, width=1)
    d.rectangle([x, y + 6, x + 5, y + h - 6], fill=accent)
    # icon box
    ix, iy, s = x + 11, y + 10, 44
    d.rounded_rectangle([ix, iy, ix + s, iy + s], radius=6, fill=tint(accent))
    ICONS[icon](d, ix, iy, s, accent)
    tx = x + 62
    tw = w - 62 - 8
    # headline, max 2 lines
    lines = wrap(d, headline, SANS_B(13), tw)[:2]
    hy = y + 5
    for ln in lines:
        d.text((tx, hy), ln, font=SANS_B(13), fill=INK)
        hy += 15
    # summary, 1 line
    sy = y + 36
    d.text((tx, sy), trunc(d, summary, SANS(10), tw), font=SANS(10),
           fill=MUTED)
    # chip: region • date • source • key figure
    cy = y + 51
    d.text((tx, cy), trunc(d, chip, SANS_B(9), tw), font=SANS_B(9), fill=accent)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # masthead
    d.rectangle([0, 0, W, 92], fill=NAVY)
    d.text((16, 8), "THE WORLD IN ONE DAY", font=SANS_B(13), fill=GOLD)
    d.text((16, 24), "4 DECEMBER 2026", font=SERIF_B(42), fill=(255, 255, 255))
    right = "FRIDAY  •  36 STORIES  •  6 CONTINENTS"
    d.text((W - 16 - d.textlength(right, font=SANS_B(14)), 12), right,
           font=SANS_B(14), fill=(255, 255, 255))
    d.text((16, 70),
           "Thirty-six verified stories, reported 3-4 December 2026 - "
           "every story dated and sourced",
           font=SANS(13), fill=(200, 214, 230))
    # legend strip
    lx, ly = 16, 100
    for label, count, color in LEGEND:
        d.ellipse([lx, ly + 2, lx + 10, ly + 12], fill=color)
        txt = "%s %d" % (label, count)
        d.text((lx + 14, ly), txt, font=SANS_B(11), fill=INK)
        lx += 14 + d.textlength(txt, font=SANS_B(11)) + 16
    # grid: 3 columns x 12 rows, column-major order
    m, g = 16, 8
    cw = (W - 2 * m - 2 * g) // 3
    rh, rg = 65, 5
    y0 = 126
    for idx, story in enumerate(STORIES):
        col, row = divmod(idx, 12)
        x = m + col * (cw + g)
        y = y0 + row * (rh + rg)
        draw_cell(d, x, y, cw, rh, story)
    # footer
    fy = 972
    d.text((16, fy),
           "Sources: Reuters, AP, AFP, WMO, Copernicus, CNBC, UN News, "
           "UA.NEWS, Philstar, MercoPress, SMH - 3-4 Dec 2026.",
           font=SANS(11), fill=MUTED)
    d.text((16, fy + 16),
           "Full list: SOURCES.md. All 36 stories date-checked 2-4 Dec 2026. "
           "No photos. No logos. No invented stories.",
           font=SANS_B(11), fill=NAVY)
    return img


def main():
    img = build()
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    data = buf.getvalue()
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "entry.png")
    paths = ["/output/entry.png", here]
    for path in paths:
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
        except OSError as exc:
            print(f"could not write {path}: {exc}")
    print(f"wrote {len(data)} bytes, {img.size[0]}x{img.size[1]}, "
          f"{len(STORIES)} stories")


if __name__ == "__main__":
    main()
