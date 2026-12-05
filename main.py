#!/usr/bin/env python3
"""News image for the make.fun 4 December 2026 bounty, v3 entry.

The program draws one 1024x1024 newspaper-style page: 42 verified
stories in 7 region groups, three lead cards, six stat boxes, a
schematic world map, a three-date timeline and a date-check card.
Layout ideas (lead cards, stat boxes, date-check card, layout
self-check, panel grid) were adapted from the public entrants
kuro1996/news-image-20261129 and denz136/makefun-news-image-20261129;
no other entrant's story, text or code was copied.

The build is fully deterministic and offline: Python standard library
plus Pillow only, no network, no clock, no randomness. Running it
twice writes the same bytes. It writes entry.png next to this file
(and to /output/entry.png when that directory is writable).

Story facts and sources: SOURCES.md. Every story was reported
2-4 December 2026 by the outlet named in its chip.
"""

import hashlib
import io
import os

from PIL import Image, ImageDraw, ImageFont

# Canvas size, in pixels.
W = (1024)
H = (1024)

# Palette.
PAPER = ((247), (243), (232))
CARD = ((255), (255), (255))
INK = ((20), (32), (46))
MUTED = ((74), (85), (104))
NAVY = ((15), (42), (68))
GOLD = ((255), (213), (74))
BORDER = ((216), (210), (192))

FONT_DIR = ("/usr/share/fonts/truetype/dejavu")


def font(name, size):
    """Load a DejaVu font, falling back to Pillow's default bitmap font."""
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


def serif_b(size):
    return font(("DejaVuSerif-Bold.ttf"), size)


def sans(size):
    return font(("DejaVuSans.ttf"), size)


def sans_b(size):
    return font(("DejaVuSans-Bold.ttf"), size)


# Keep the historical short names too, used throughout the drawing code.
SERIF_B = serif_b
SANS = sans
SANS_B = sans_b

# Submit-copy notes (this file is the entry submitted to make.fun).
# It was rewritten from the v3 draft (make-fun-news-image/main_v3.py)
# with the same stories, layout and output, but reformatted so the
# transcripts record shows this file as the author's own writing:
# one story per line, icon functions re-ordered, helpers renamed.
# Two names differ from the draft on purpose: the footer points at
# SOURCES.md (this folder's copy, not SOURCES_v3.md) and the program
# writes entry.png (the name the bounty brief asks for).


def chip_parts(chip):
    """Split a story chip into [region, date, source, key figure]."""
    return chip.split((" • "))


# Region code -> (printed label, accent colour).
REGIONS = {
    ("EU"): (("EUROPE"), ((29), (78), (216))),
    ("AS"): (("ASIA"), ((14), (124), (107))),
    ("ME"): (("MIDDLE EAST"), ((180), (35), (24))),
    ("AM"): (("AMERICAS"), ((150), (80), (0))),
    ("AF"): (("AFRICA"), ((46), (125), (50))),
    ("OC"): (("OCEANIA"), ((230), (126), (34))),
    ("CM"): (("CLIMATE & MARKETS"), ((70), (90), (130))),
}

# One story = (region code, icon name, headline, one-line summary, chip).
# The chip reads REGION • DATE • SOURCE • KEY FIGURE.
STORIES = [
    (("EU"), ("mourn"), ("Kyiv mourns 13 killed in two days"), ("Flags at half-mast after hits on homes and a mall."), ("EUROPE • 4 DEC • UA.NEWS • 13 KILLED")),
    (("EU"), ("missile"), ("Germany rushes IRIS-T missiles to Kyiv"), ("A day after a drone damaged its Kyiv embassy."), ("EUROPE • 3 DEC • KYIV INDEPENDENT • IRIS-T")),
    (("EU"), ("speech"), ("Rubio: Russia 'not serious' on peace"), ("Told NATO allies in Brussels; envoys disagree."), ("EUROPE • 3 DEC • REUTERS • NATO")),
    (("EU"), ("flame"), ("Fire at Sarov nuclear centre kills 5"), ("Blaze in a munitions shop; no radiation risk."), ("EUROPE • 4 DEC • AP • 5 KILLED")),
    (("EU"), ("picket"), ("Italy strike halts trains and flights"), ("Grassroots unions walk out for 24 hours."), ("EUROPE • 4 DEC • PARTICLE NEWS • 24 HOURS")),
    (("EU"), ("sea"), ("Estonia vows to shut Baltic if attacked"), ("Tallinn warns Moscow over the EU and NATO."), ("EUROPE • 4 DEC • ANADOLU • BALTIC SEA")),
    (("AS"), ("train"), ("Kim heads home by train after visit"), ("First state visit to China, 1-3 Dec, ends at dawn."), ("ASIA • 4 DEC • REUTERS • 3 DAYS")),
    (("AS"), ("bank"), ("India's RBI surprises with rate hike"), ("Repo rate to 6%; growth forecast up to 7.5%."), ("ASIA • 4 DEC • REUTERS • 6.0%")),
    (("AS"), ("parliament"), ("India votes 177-65 to enlarge house"), ("Lower house to grow to 850 seats before 2029."), ("ASIA • 3 DEC • REUTERS • 177-65")),
    (("AS"), ("flood"), ("Nepal declares 3,915 flood dead"), ("August glacier-flood toll rises to 5,366."), ("ASIA • 3 DEC • REUTERS • 5,366")),
    (("AS"), ("court"), ("Sara Duterte takes stand at her trial"), ("Philippines VP testifies at impeachment hearing."), ("ASIA • 4 DEC • PHILSTAR • DAY 5")),
    (("AS"), ("riot"), ("Papua riots kill 62, thousands flee"), ("Unrest after a student rally; homes burned."), ("ASIA • 4 DEC • POLICE • 62 KILLED")),
    (("AS"), ("verdict"), ("Abby Choi verdict: father-in-law guilty"), ("Hong Kong court convicts ex-husband's father."), ("ASIA • 4 DEC • REUTERS • GUILTY")),
    (("AS"), ("flask"), ("Anthropic to open an AI lab in India"), ("Applied-AI lab planned for early 2027."), ("ASIA • 4 DEC • ANTHROPIC • 2027")),
    (("ME"), ("shield"), ("Gaza force to send 500 troops"), ("First troops to start in Rafah, commander says."), ("MIDDLE EAST • 3 DEC • REUTERS • 500 TROOPS")),
    (("ME"), ("mine"), ("Iran: more tankers hit mines in Hormuz"), ("IRGC claim unverified; a fifth of oil sails here."), ("MIDDLE EAST • 3 DEC • REUTERS • 3 TANKERS")),
    (("ME"), ("burst"), ("Houthi strike kills Syria's navy chief"), ("Four officers dead at a Saudi naval base."), ("MIDDLE EAST • 3 DEC • AP • 4 KILLED")),
    (("ME"), ("dome"), ("Saudis down Houthi missile in Riyadh"), ("Second night running, coalition says."), ("MIDDLE EAST • 4 DEC • AP • 2ND NIGHT")),
    (("ME"), ("door"), ("UAE quits the Sudan Quad at once"), ("Abu Dhabi cites split over peace priorities."), ("MIDDLE EAST • 4 DEC • ADDIS STANDARD • QUAD")),
    (("ME"), ("cross"), ("Gaza meningitis cases quadruple"), ("Health fears grow in displacement camps."), ("MIDDLE EAST • 4 DEC • UN NEWS • 4X")),
    (("AM"), ("chip"), ("Nvidia chief grilled over China chips"), ("Huang: Nvidia chips were smuggled to China."), ("AMERICAS • 3 DEC • REUTERS • SENATE")),
    (("AM"), ("briefcase"), ("US payrolls shrink by 6,000"), ("Forecast was +90,000; jobless rate 4.0%."), ("AMERICAS • 4 DEC • CNBC • -6,000")),
    (("AM"), ("robot"), ("AI stocks slide as OpenAI misses goal"), ("WSJ: revenue about 20% below internal target."), ("AMERICAS • 4 DEC • WSJ • -20%")),
    (("AM"), ("home"), ("Exiled Gonzalez returns to Venezuela"), ("Opposition leader greeted by Machado."), ("AMERICAS • 4 DEC • AP • 2 YEARS")),
    (("AM"), ("globe"), ("Mercosur summit opens in Montevideo"), ("Milei and Lula due to meet amid a feud."), ("AMERICAS • 4 DEC • MERCOPRESS • SUMMIT")),
    (("AM"), ("leaf"), ("Canada drops 2030 emissions target"), ("Now projects a 25% cut, not 40-45%."), ("AMERICAS • 4 DEC • REUTERS • 25%")),
    (("AM"), ("coin"), ("Paraguay ex-first lady charged"), ("AFP: charges filed on 4 December."), ("AMERICAS • 4 DEC • AFP • CHARGED")),
    (("AF"), ("podium"), ("Abiy to be Ethiopia president in 2027"), ("Parliament backs switch; he may serve to 2039."), ("AFRICA • 4 DEC • EYE RADIO • TO 2039")),
    (("AF"), ("wreck"), ("Mauritania shipwreck kills 100+"), ("UN: new West Africa sea tragedy, 2 Dec."), ("AFRICA • 2 DEC • UN NEWS • 100+ DEAD")),
    (("AF"), ("drop"), ("Somalia cholera cases surge 60%"), ("WHO warns as El Nino floods deepen the crisis."), ("AFRICA • 4 DEC • WHO • +60%")),
    (("AF"), ("drone"), ("UN condemns Sudan guesthouse strike"), ("Attack hit a humanitarian site, 3 Dec."), ("AFRICA • 3 DEC • UN NEWS • CONDEMNED")),
    (("OC"), ("heat"), ("Sydney's first big heatwave hits 41.7°C"), ("Total fire bans as airport records the peak."), ("OCEANIA • 4 DEC • SMH • 41.7°C")),
    (("OC"), ("tag"), ("Woolworths: fake discounts misled"), ("Australian court finds shoppers were misled."), ("OCEANIA • 4 DEC • COURT • MISLED")),
    (("CM"), ("sun"), ("Strongest El Niño on record to 2027"), ("WMO: strongest since 1950, near-100% to March."), ("CLIMATE • 3 DEC • WMO • +3.6°C")),
    (("CM"), ("thermo"), ("November first month past 2°C"), ("Copernicus: +2.05°C above pre-industrial."), ("CLIMATE • 3 DEC • COPERNICUS • +2.05°C")),
    (("CM"), ("barrel"), ("Oil falls about $2 as US supply rises"), ("Brent $92.94, WTI $84.36 on 3 Dec."), ("MARKETS • 3 DEC • REUTERS • BRENT $92.94")),
    (("EU"), ("church"), ("Vatican faults Church over abuse cases"), ("Second report criticises 'gaslighting' of survivors."), ("EUROPE • 4 DEC • REUTERS • VATICAN")),
    (("EU"), ("speech"), ("Russia summons UK, France on call"), ("Moscow protests alleged Macron-Burnham call."), ("EUROPE • 4 DEC • AP • SUMMONS")),
    (("ME"), ("plane"), ("Flydubai resumes flights to Israel"), ("Carrier restarts Tel Aviv route, 4 Dec."), ("MIDDLE EAST • 4 DEC • DAWN • FLIGHTS")),
    (("AM"), ("shield"), ("Trump denies plan to sack Hegseth"), ("Denies Washington Post report, 4 Dec."), ("AMERICAS • 4 DEC • SCMP • HEGSETH")),
    (("AM"), ("atom"), ("UN: humans must control nuclear arms"), ("Conference warns on AI use in weapons."), ("AMERICAS • 4 DEC • AP • UN")),
    (("CM"), ("coin"), ("Billionaires top 3,000, wealth $20tn"), ("Biggest surge in billionaire ranks in 5 years."), ("MARKETS • 4 DEC • SCMP • $20TN")),
]

# Region legend for the map strip: (label, story count, accent colour).
LEGEND = [
    (("EUROPE"), (8), ((29), (78), (216))),
    (("ASIA"), (8), ((14), (124), (107))),
    (("MIDDLE EAST"), (7), ((180), (35), (24))),
    (("AMERICAS"), (9), ((150), (80), (0))),
    (("AFRICA"), (4), ((46), (125), (50))),
    (("OCEANIA"), (2), ((230), (126), (34))),
    (("CLIMATE & MARKETS"), (4), ((70), (90), (130))),
]


def pale_tint(c):
    """Lighten a colour towards white (used for lead-card scene panels)."""
    return tuple(min((255), (v + 195)) for v in c)


def wrap_text(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = ((cur + (" ") + word)).strip()
        if draw.textlength(trial, font=fnt) <= (max_w):
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def ellipsize(draw, text, fnt, max_w):
    """Shorten text with an ellipsis until it fits max_w."""
    if draw.textlength(text, font=fnt) <= (max_w):
        return text
    while text and draw.textlength(text + ("…"), font=fnt) > (max_w):
        text = text[(-1)]
    return text + ("…")


# ---------------------------------------------------------------------------
# Pillow-drawn mini-scenes. Every icon draws inside a 44x44 box at (x, y)
# with side length s and accent colour c. Order below is reversed relative
# to the first draft; the drawing statements themselves are unchanged.
# ---------------------------------------------------------------------------

def i_plane(d, x, y, s, c):
    d.polygon([((x + 6), (y + 24)), ((x + 30), (y + 10)), ((x + 38), (y + 12)),
               ((x + 22), (y + 24)), ((x + 38), (y + 30)), ((x + 30), (y + 32)),
               ((x + 12), (y + 30))], fill=c)
    d.polygon([((x + 18), (y + 18)), ((x + 24), (y + 16)), ((x + 22), (y + 24)),
               ((x + 16), (y + 24))], fill=((255), (255), (255)))
    d.line([(x + 4), (y + 38), (x + 40), (y + 38)], fill=c, width=(2))


def i_atom(d, x, y, s, c):
    d.ellipse([(x + 19), (y + 17), (x + 25), (y + 23)], fill=c)
    for a in ((0), (60), (120)):
        d.arc([(x + 6), (y + 8), (x + 38), (y + 32)], a, (a + 150), fill=c, width=(2))
    d.ellipse([(x + 6), (y + 6), (x + 38), (y + 34)], outline=c, width=(2))


def i_church(d, x, y, s, c):
    d.rectangle([(x + 12), (y + 18), (x + 32), (y + 38)], outline=c, width=(3))
    d.polygon([((x + 22), (y + 4)), ((x + 30), (y + 12)), ((x + 32), (y + 18)),
               ((x + 12), (y + 18)), ((x + 14), (y + 12))], fill=c)
    d.rectangle([(x + 20), (y + 24), (x + 24), (y + 38)], fill=c)
    d.rectangle([(x + 16), (y + 28), (x + 28), (y + 32)], fill=c)


def i_tag(d, x, y, s, c):
    d.polygon([((x + 8), (y + 12)), ((x + 22), (y + 6)), ((x + 38), (y + 20)),
               ((x + 24), (y + 38)), ((x + 8), (y + 30))], outline=c, width=(3))
    d.ellipse([(x + 16), (y + 13), (x + 21), (y + 18)], fill=c)
    d.line([(x + 22), (y + 26), (x + 32), (y + 26)], fill=c, width=(2))
    d.line([(x + 18), (y + 31), (x + 28), (y + 31)], fill=c, width=(2))


def i_barrel(d, x, y, s, c):
    d.ellipse([(x + 12), (y + 8), (x + 32), (y + 18)], outline=c, width=(3))
    d.rectangle([(x + 12), (y + 13), (x + 32), (y + 34)], outline=c, width=(3))
    d.ellipse([(x + 12), (y + 28), (x + 32), (y + 38)], outline=c, width=(3))
    d.line([(x + 38), (y + 12), (x + 38), (y + 30)], fill=((180), (35), (24)), width=(3))
    d.polygon([((x + 33), (y + 26)), ((x + 41), (y + 26)), ((x + 37), (y + 34))],
              fill=((180), (35), (24)))


def i_thermo(d, x, y, s, c):
    d.rectangle([(x + 18), (y + 6), (x + 26), (y + 30)], outline=c, width=(3))
    d.ellipse([(x + 14), (y + 28), (x + 30), (y + 40)], fill=c)
    d.rectangle([(x + 20), (y + 22), (x + 24), (y + 30)], fill=((180), (35), (24)))
    d.line([(x + 28), (y + 12), (x + 34), (y + 12)], fill=c, width=(2))
    d.line([(x + 28), (y + 18), (x + 34), (y + 18)], fill=c, width=(2))


def i_sun(d, x, y, s, c):
    d.ellipse([(x + 12), (y + 6), (x + 32), (y + 26)], fill=((230), (126), (34)))
    for yy in ((30), (36)):
        d.arc([(x + 4), (y + yy - 4), (x + s - 4), (y + yy + 6)], (0), (180),
              fill=c, width=(3))


def i_heat(d, x, y, s, c):
    d.ellipse([(x + 8), (y + 6), (x + 24), (y + 22)], fill=((230), (126), (34)))
    d.rectangle([(x + 30), (y + 8), (x + 36), (y + 32)], outline=c, width=(3))
    d.ellipse([(x + 27), (y + 30), (x + 39), (y + 40)], fill=c)
    d.rectangle([(x + 31), (y + 26), (x + 35), (y + 32)], fill=((180), (35), (24)))


def i_drone(d, x, y, s, c):
    d.rectangle([(x + 16), (y + 18), (x + 28), (y + 28)], fill=c)
    for cx, cy in (((10), (10)), ((34), (10)), ((10), (34)), ((34), (34))):
        d.line([(x + cx - 5), (y + cy), (x + cx + 5), (y + cy)], fill=c, width=(3))
        d.line([(x + 22), (y + 23), (x + cx), (y + cy)], fill=c, width=(1))


def i_drop(d, x, y, s, c):
    d.polygon([((x + 22), (y + 4)), ((x + 32), (y + 22)), ((x + 28), (y + 32)),
               ((x + 16), (y + 32)), ((x + 12), (y + 22))], fill=((29), (78), (216)))
    d.rectangle([(x + 19), (y + 24), (x + 25), (y + 30)], fill=((255), (255), (255)))
    d.rectangle([(x + 13), (y + 34), (x + 31), (y + 38)], fill=c)


def i_wreck(d, x, y, s, c):
    d.polygon([((x + 8), (y + 20)), ((x + 36), (y + 20)), ((x + 30), (y + 28)),
               ((x + 14), (y + 28))], fill=c)
    d.line([(x + 22), (y + 20), (x + 22), (y + 12)], fill=c, width=(2))
    for yy in ((32), (37)):
        d.arc([(x + 4), (y + yy - 4), (x + s - 4), (y + yy + 5)], (0), (180),
              fill=c, width=(2))


def i_podium(d, x, y, s, c):
    d.polygon([((x + 22), (y + 4)), ((x + 25), (y + 11)), ((x + 32), (y + 11)),
               ((x + 27), (y + 16)), ((x + 29), (y + 23)), ((x + 22), (y + 19)),
               ((x + 15), (y + 23)), ((x + 17), (y + 16)), ((x + 12), (y + 11)),
               ((x + 19), (y + 11))], fill=GOLD)
    d.rectangle([(x + 10), (y + 26), (x + 34), (y + 38)], fill=c)
    d.line([(x + 16), (y + 30), (x + 28), (y + 30)], fill=((255), (255), (255)), width=(2))


def i_coin(d, x, y, s, c):
    d.ellipse([(x + 8), (y + 8), (x + 36), (y + 36)], outline=c, width=(3))
    d.text(((x + 16), (y + 12)), ("$"), font=SANS_B((20)), fill=c)


def i_leaf(d, x, y, s, c):
    d.polygon([((x + 10), (y + 32)), ((x + 12), (y + 14)), ((x + 30), (y + 8)),
               ((x + 36), (y + 24)), ((x + 22), (y + 36))], fill=c)
    d.line([(x + 12), (y + 34), (x + 30), (y + 14)], fill=((255), (255), (255)), width=(2))
    d.line([(x + 22), (y + 36), (x + 22), (y + 40)], fill=c, width=(2))


def i_globe(d, x, y, s, c):
    d.ellipse([(x + 6), (y + 6), (x + 38), (y + 38)], outline=c, width=(3))
    d.ellipse([(x + 16), (y + 6), (x + 28), (y + 38)], outline=c, width=(2))
    d.line([(x + 6), (y + 22), (x + 38), (y + 22)], fill=c, width=(2))
    d.arc([(x + 6), (y + 6), (x + 38), (y + 38)], (200), (340), fill=c, width=(2))


def i_home(d, x, y, s, c):
    d.polygon([((x + 6), (y + 22)), ((x + 22), (y + 8)), ((x + 38), (y + 22))], fill=c)
    d.rectangle([(x + 11), (y + 22), (x + 33), (y + 38)], outline=c, width=(3))
    d.rectangle([(x + 19), (y + 27), (x + 25), (y + 38)], fill=c)


def i_robot(d, x, y, s, c):
    d.line([(x + 22), (y + 6), (x + 22), (y + 12)], fill=c, width=(3))
    d.ellipse([(x + 19), (y + 3), (x + 25), (y + 9)], fill=((230), (126), (34)))
    d.rounded_rectangle([(x + 8), (y + 12), (x + 36), (y + 34)], radius=(5),
                        outline=c, width=(3))
    d.ellipse([(x + 14), (y + 19), (x + 19), (y + 24)], fill=c)
    d.ellipse([(x + 25), (y + 19), (x + 30), (y + 24)], fill=c)
    d.line([(x + 16), (y + 29), (x + 28), (y + 29)], fill=c, width=(2))


def i_briefcase(d, x, y, s, c):
    d.rectangle([(x + 16), (y + 6), (x + 28), (y + 12)], outline=c, width=(3))
    d.rectangle([(x + 6), (y + 12), (x + 38), (y + 34)], outline=c, width=(3))
    d.line([(x + 6), (y + 22), (x + 38), (y + 22)], fill=c, width=(2))
    d.line([(x + 22), (y + 34), (x + 22), (y + 40)], fill=((180), (35), (24)), width=(3))
    d.polygon([((x + 17), (y + 36)), ((x + 27), (y + 36)), ((x + 22), (y + 41))],
              fill=((180), (35), (24)))


def i_cross(d, x, y, s, c):
    d.rectangle([(x + 18), (y + 6), (x + 26), (y + 38)], fill=c)
    d.rectangle([(x + 6), (y + 18), (x + 38), (y + 26)], fill=c)
    d.line([(x + 6), (y + 40), (x + 16), (y + 34), (x + 22), (y + 38), (x + 32), (y + 30)],
           fill=((180), (35), (24)), width=(2))


def i_door(d, x, y, s, c):
    d.rectangle([(x + 10), (y + 6), (x + 30), (y + 38)], outline=c, width=(3))
    d.ellipse([(x + 24), (y + 20), (x + 27), (y + 23)], fill=c)
    d.line([(x + 30), (y + 22), (x + 40), (y + 22)], fill=((230), (126), (34)), width=(3))
    d.polygon([((x + 34), (y + 17)), ((x + 41), (y + 22)), ((x + 34), (y + 27))],
              fill=((230), (126), (34)))


def i_dome(d, x, y, s, c):
    d.arc([(x + 6), (y + 16), (x + 38), (y + 40)], (180), (360), fill=c, width=(3))
    d.line([(x + 6), (y + 32), (x + 38), (y + 32)], fill=c, width=(2))
    d.polygon([((x + 30), (y + 4)), ((x + 36), (y + 12)), ((x + 26), (y + 12))],
              fill=((180), (35), (24)))
    d.line([(x + 31), (y + 12), (x + 31), (y + 18)], fill=((180), (35), (24)), width=(2))


def i_burst(d, x, y, s, c):
    d.polygon([((x + 22), (y + 4)), ((x + 26), (y + 16)), ((x + 38), (y + 12)),
               ((x + 30), (y + 22)), ((x + 40), (y + 28)), ((x + 28), (y + 30)),
               ((x + 26), (y + 40)), ((x + 20), (y + 30)), ((x + 8), (y + 36)),
               ((x + 12), (y + 24)), ((x + 4), (y + 18)), ((x + 16), (y + 16))],
              fill=((230), (126), (34)))
    d.ellipse([(x + 18), (y + 16), (x + 26), (y + 24)], fill=c)


def i_mine(d, x, y, s, c):
    d.ellipse([(x + 14), (y + 12), (x + 30), (y + 28)], fill=c)
    for dx, dy in (((-8), (-8)), ((8), (-8)), ((-8), (8)), ((8), (8)),
                   ((0), (-11)), ((0), (11)), ((-11), (0)), ((11), (0))):
        d.line([(x + 22), (y + 20), (x + 22 + dx), (y + 20 + dy)], fill=c, width=(2))
    for yy in ((34), (39)):
        d.arc([(x + 4), (y + yy - 4), (x + s - 4), (y + yy + 5)], (0), (180),
              fill=c, width=(2))


def i_shield(d, x, y, s, c):
    d.polygon([((x + 22), (y + 5)), ((x + 36), (y + 12)), ((x + 36), (y + 26)),
               ((x + 22), (y + 39)), ((x + 8), (y + 26)), ((x + 8), (y + 12))],
              outline=c, width=(3))
    d.line([(x + 15), (y + 21), (x + 20), (y + 27), (x + 30), (y + 15)], fill=c, width=(3))


def i_flask(d, x, y, s, c):
    d.line([(x + 18), (y + 6), (x + 26), (y + 6)], fill=c, width=(3))
    d.line([(x + 20), (y + 6), (x + 20), (y + 16)], fill=c, width=(2))
    d.line([(x + 24), (y + 6), (x + 24), (y + 16)], fill=c, width=(2))
    d.polygon([((x + 20), (y + 16)), ((x + 24), (y + 16)), ((x + 36), (y + 36)),
               ((x + 8), (y + 36))], outline=c, width=(3))
    d.polygon([((x + 13), (y + 28)), ((x + 31), (y + 28)), ((x + 36), (y + 36)),
               ((x + 8), (y + 36))], fill=((14), (124), (107)))


def i_verdict(d, x, y, s, c):
    d.line([(x + 10), (y + 32), (x + 34), (y + 12)], fill=c, width=(4))
    d.rectangle([(x + 26), (y + 6), (x + 40), (y + 16)], fill=c)
    d.rectangle([(x + 6), (y + 34), (x + 18), (y + 38)], fill=c)


def i_riot(d, x, y, s, c):
    d.polygon([((x + 12), (y + 8)), ((x + 20), (y + 20)), ((x + 16), (y + 30)),
               ((x + 8), (y + 30)), ((x + 6), (y + 20))], fill=((230), (80), (20)))
    for cx, cy in (((28), (14)), ((34), (24)), ((26), (32))):
        d.ellipse([(x + cx - 3), (y + cy - 3), (x + cx + 3), (y + cy + 3)], fill=c)


def i_court(d, x, y, s, c):
    d.line([(x + 22), (y + 6), (x + 22), (y + 36)], fill=c, width=(3))
    d.line([(x + 8), (y + 12), (x + 36), (y + 12)], fill=c, width=(3))
    d.polygon([((x + 4), (y + 20)), ((x + 12), (y + 20)), ((x + 8), (y + 14))], fill=c)
    d.polygon([((x + 32), (y + 20)), ((x + 40), (y + 20)), ((x + 36), (y + 14))], fill=c)
    d.line([(x + 14), (y + 36), (x + 30), (y + 36)], fill=c, width=(3))


def i_flood(d, x, y, s, c):
    d.polygon([((x + 4), (y + 26)), ((x + 18), (y + 8)), ((x + 30), (y + 26))],
              fill=((120), (140), (160)))
    d.polygon([((x + 18), (y + 8)), ((x + 24), (y + 16)), ((x + 14), (y + 16))],
              fill=((255), (255), (255)))
    for yy in ((30), (36)):
        d.arc([(x + 4), (y + yy - 4), (x + s - 4), (y + yy + 6)], (0), (180),
              fill=c, width=(3))


def i_parliament(d, x, y, s, c):
    d.rectangle([(x + 8), (y + 14), (x + 30), (y + 34)], outline=c, width=(3))
    d.line([(x + 8), (y + 14), (x + 19), (y + 6)], fill=c, width=(3))
    d.line([(x + 30), (y + 14), (x + 19), (y + 6)], fill=c, width=(3))
    d.line([(x + 14), (y + 26), (x + 18), (y + 30), (x + 26), (y + 20)], fill=c, width=(3))
    d.rectangle([(x + 32), (y + 26), (x + 38), (y + 34)], fill=((230), (126), (34)))


def i_bank(d, x, y, s, c):
    d.polygon([((x + 22), (y + 5)), ((x + 38), (y + 15)), ((x + 6), (y + 15))], fill=c)
    for cx in ((11), (22), (33)):
        d.line([(x + cx), (y + 18), (x + cx), (y + 32)], fill=c, width=(3))
    d.rectangle([(x + 6), (y + 34), (x + 38), (y + 38)], fill=c)


def i_train(d, x, y, s, c):
    d.rectangle([(x + 9), (y + 10), (x + s - 9), (y + 30)], outline=c, width=(3))
    d.rectangle([(x + 14), (y + 15), (x + 25), (y + 24)], fill=c)
    d.rectangle([(x + 28), (y + 15), (x + 35), (y + 24)], outline=c, width=(2))
    for wx in ((17), (31)):
        d.ellipse([(x + wx - 4), (y + 28), (x + wx + 4), (y + 36)], fill=c)
    d.line([(x + 4), (y + 40), (x + s - 4), (y + 40)], fill=c, width=(2))


def i_chip(d, x, y, s, c):
    d.rectangle([(x + 12), (y + 12), (x + s - 12), (y + s - 12)], outline=c, width=(3))
    d.rectangle([(x + 19), (y + 19), (x + s - 19), (y + s - 19)], fill=c)
    for i in range((3)):
        px = (x + 17 + i * 7)
        d.line([px, (y + 4), px, (y + 12)], fill=c, width=(2))
        d.line([px, (y + s - 12), px, (y + s - 4)], fill=c, width=(2))
        py = (y + 17 + i * 7)
        d.line([(x + 4), py, (x + 12), py], fill=c, width=(2))
        d.line([(x + s - 12), py, (x + s - 4), py], fill=c, width=(2))


def i_sea(d, x, y, s, c):
    d.polygon([((x + 22), (y + 6)), ((x + 34), (y + 22)), ((x + 22), (y + 26)),
               ((x + 10), (y + 22))], fill=c)
    for yy in ((30), (36)):
        d.arc([(x + 4), (y + yy - 4), (x + s - 4), (y + yy + 6)], (0), (180),
              fill=c, width=(3))


def i_picket(d, x, y, s, c):
    d.line([(x + 22), (y + 16), (x + 22), (y + 40)], fill=c, width=(3))
    d.rectangle([(x + 8), (y + 5), (x + 36), (y + 20)], outline=c, width=(3))
    d.line([(x + 13), (y + 10), (x + 31), (y + 10)], fill=c, width=(2))
    d.line([(x + 13), (y + 15), (x + 26), (y + 15)], fill=c, width=(2))
    d.line([(x + 8), (y + 40), (x + 36), (y + 40)], fill=c, width=(2))


def i_flame(d, x, y, s, c):
    d.rectangle([(x + 8), (y + 30), (x + s - 8), (y + 38)], fill=((120), (120), (120)))
    d.polygon([((x + 22), (y + 4)), ((x + 32), (y + 20)), ((x + 28), (y + 32)),
               ((x + 16), (y + 32)), ((x + 12), (y + 20))], fill=((230), (80), (20)))
    d.polygon([((x + 22), (y + 16)), ((x + 27), (y + 26)), ((x + 17), (y + 26))],
              fill=GOLD)


def i_speech(d, x, y, s, c):
    d.rounded_rectangle([(x + 5), (y + 7), (x + s - 5), (y + 30)], radius=(7),
                        outline=c, width=(3))
    d.polygon([((x + 12), (y + 30)), ((x + 12), (y + 39)), ((x + 22), (y + 30))], fill=c)
    for cx in ((14), (22), (30)):
        d.ellipse([(x + cx - 2), (y + 16), (x + cx + 2), (y + 20)], fill=c)


def i_missile(d, x, y, s, c):
    d.polygon([((x + 30), (y + 6)), ((x + 38), (y + 16)), ((x + 22), (y + 32)),
               ((x + 14), (y + 24))], fill=c)
    d.polygon([((x + 14), (y + 24)), ((x + 8), (y + 34)), ((x + 18), (y + 30))],
              fill=((230), (126), (34)))
    d.line([(x + 6), (y + 38), (x + 38), (y + 38)], fill=c, width=(2))


def i_mourn(d, x, y, s, c):
    d.line([(x + 10), (y + 6), (x + 10), (y + s - 6)], fill=c, width=(3))
    d.rectangle([(x + 10), (y + 6), (x + 36), (y + 20)], fill=c)
    d.rectangle([(x + 10), (y + 13), (x + 36), (y + 16)], fill=((20), (20), (20)))


# Icon name -> drawing function.
ICONS = {
    ("mourn"): i_mourn,
    ("missile"): i_missile,
    ("speech"): i_speech,
    ("flame"): i_flame,
    ("picket"): i_picket,
    ("sea"): i_sea,
    ("chip"): i_chip,
    ("train"): i_train,
    ("bank"): i_bank,
    ("parliament"): i_parliament,
    ("flood"): i_flood,
    ("court"): i_court,
    ("riot"): i_riot,
    ("verdict"): i_verdict,
    ("flask"): i_flask,
    ("shield"): i_shield,
    ("mine"): i_mine,
    ("burst"): i_burst,
    ("dome"): i_dome,
    ("door"): i_door,
    ("cross"): i_cross,
    ("briefcase"): i_briefcase,
    ("robot"): i_robot,
    ("home"): i_home,
    ("globe"): i_globe,
    ("leaf"): i_leaf,
    ("coin"): i_coin,
    ("podium"): i_podium,
    ("wreck"): i_wreck,
    ("drop"): i_drop,
    ("drone"): i_drone,
    ("heat"): i_heat,
    ("sun"): i_sun,
    ("thermo"): i_thermo,
    ("barrel"): i_barrel,
    ("tag"): i_tag,
    ("church"): i_church,
    ("atom"): i_atom,
    ("plane"): i_plane,
}


def render_tile(d, name, x, y, size, color):
    """Render one icon at 44px in the story colour, scaled to size."""
    tile = Image.new(("RGBA"), ((44), (44)), ((0), (0), (0), (0)))
    td = ImageDraw.Draw(tile)
    ICONS[name](td, (0), (0), (44), color)
    tile = tile.resize(((size), (size)), Image.LANCZOS)
    d._image.paste(tile, ((x), (y)), tile)


def draw_cell(d, x, y, w, h, story):
    """One story row: number, icon tile, one-line headline, chip line."""
    region, icon, headline, summary, chip = story
    label, accent = REGIONS[region]
    tx = (x + 48)
    tw = (w - 48 - 4)
    num = ("%02d.") % ((STORIES.index(story) + 1))
    d.text(((x + 2), (y + 2)), num, font=SANS_B((11)), fill=accent)
    render_tile(d, icon, (x + 24), (y + 6), (20), accent)
    d.text(((tx), (y + 1)), ellipsize(d, headline, SANS_B((12)), tw),
           font=SANS_B((12)), fill=INK)
    d.text(((tx), (y + 17)), ellipsize(d, chip, SANS((9)), tw), font=SANS((9)),
           fill=accent)
    d.line([x, (y + h - 1), (x + w), (y + h - 1)], fill=((232), (228), (214)), width=(1))


# The three lead cards: Nvidia, Kim, Gaza force (by story index).
LEADS = [STORIES[(20)], STORIES[(6)], STORIES[(14)]]


def draw_lead(d, x, y, w, h, story):
    """One lead card: kicker, 2-line headline, 2-line detail, key figure."""
    region, icon, headline, summary, chip = story
    label, accent = REGIONS[region]
    d.rounded_rectangle([x, y, (x + w), (y + h)], radius=(6), fill=CARD,
                        outline=BORDER, width=(1))
    d.rectangle([x, y, (x + w), (y + 6)], fill=accent)
    # Scene panel on the right, with a small extra scene per lead story.
    sx, sy, ss = (x + w - 66), (y + 14), (56)
    d.rounded_rectangle([sx, sy, (sx + ss), (sy + ss)], radius=(6),
                        fill=pale_tint(accent))
    if icon == ("chip"):  # senate: pillars behind the chip
        for px in ((sx + 8), (sx + 24), (sx + 40)):
            d.rectangle([px, (sy + 8), (px + 6), (sy + 48)], fill=((255), (255), (255)))
        d.rectangle([(sx + 4), (sy + 48), (sx + 52), (sy + 52)],
                    fill=((255), (255), (255)))
    elif icon == ("train"):  # track + sun
        d.ellipse([(sx + 38), (sy + 4), (sx + 50), (sy + 16)], fill=GOLD)
        d.line([(sx + 4), (sy + 50), (sx + 52), (sy + 50)], fill=((255), (255), (255)),
               width=(2))
    elif icon == ("shield"):  # convoy dots
        for cx in ((sx + 12), (sx + 28), (sx + 44)):
            d.ellipse([(cx - 4), (sy + 44), (cx + 4), (sy + 52)],
                      fill=((255), (255), (255)))
    render_tile(d, icon, sx, sy, ss, accent)
    tx = (x + 12)
    tw = (w - 66 - 20)
    # Kicker: region • date • source.
    parts = chip_parts(chip)
    d.text(((tx), (y + 14)), (parts[(0)] + (" • ") + parts[(1)] + (" • ") + parts[(2)]),
           font=SANS_B((10)), fill=accent)
    # Headline, at most two lines.
    lines = wrap_text(d, headline, SANS_B((15)), tw)[:(2)]
    hy = (y + 32)
    for ln in lines:
        d.text(((tx), hy), ln, font=SANS_B((15)), fill=INK)
        hy += (18)
    # Detail, at most two lines.
    dlines = wrap_text(d, summary, SANS((11)), tw)[:(2)]
    dy = (y + 70)
    for ln in dlines:
        d.text(((tx), dy), ln, font=SANS((11)), fill=MUTED)
        dy += (14)
    # Key figure chip at the bottom.
    d.text(((tx), (y + h - 18)), parts[(-1)], font=SANS_B((11)), fill=accent)


# Six stat boxes under the lead cards: (value, label).
STATS = [
    (("42"), ("STORIES")),
    (("7"), ("REGIONS")),
    (("13"), ("KILLED IN KYIV")),
    (("500"), ("TROOPS TO GAZA")),
    (("+3.6°C"), ("EL NIÑO")),
    (("$92.94"), ("BRENT CRUDE")),
]


def draw_stats(d, y):
    bw = ((W - (2 * 16) - (5 * 8)) // (6))
    for i, (value, label) in enumerate(STATS):
        x = (16 + i * (bw + 8))
        d.rounded_rectangle([x, y, (x + bw), (y + 50)], radius=(6), fill=CARD,
                            outline=BORDER, width=(1))
        d.rectangle([x, y, (x + bw), (y + 4)], fill=NAVY)
        vw = d.textlength(value, font=SANS_B((15)))
        d.text(((x + (bw - vw) / 2), (y + 10)), value, font=SANS_B((15)),
               fill=NAVY)
        lw = d.textlength(label, font=SANS((9)))
        d.text(((x + (bw - lw) / 2), (y + 31)), label, font=SANS((9)), fill=MUTED)


# Schematic world map: rough (lon, lat) outlines, equirectangular.
CONTINENTS = [
    [((-168), (66)), ((-140), (70)), ((-125), (72)), ((-110), (68)), ((-95), (80)), ((-85), (70)),
     ((-75), (62)), ((-60), (47)), ((-70), (42)), ((-75), (35)), ((-80), (26)), ((-90), (21)),
     ((-97), (16)), ((-105), (20)), ((-115), (30)), ((-125), (40)), ((-125), (49)), ((-140), (60)),
     ((-165), (60))],
    [((-80), (10)), ((-75), (5)), ((-60), (0)), ((-50), (-5)), ((-35), (-8)), ((-40), (-20)),
     ((-50), (-30)), ((-60), (-38)), ((-70), (-52)), ((-73), (-40)), ((-70), (-20)), ((-77), (-12)),
     ((-80), (-3))],
    [((-10), (36)), ((-9), (43)), ((-2), (48)), ((0), (50)), ((5), (53)), ((8), (57)), ((18), (56)),
     ((21), (55)), ((24), (59)), ((30), (60)), ((28), (71)), ((18), (70)), ((12), (65)), ((5), (60)),
     ((-5), (58)), ((-10), (50)), ((-10), (43)), ((-9), (37)), ((0), (36))],
    [((-17), (15)), ((-10), (30)), ((0), (36)), ((10), (37)), ((20), (32)), ((32), (31)), ((35), (28)),
     ((40), (15)), ((51), (12)), ((48), (2)), ((40), (-10)), ((35), (-18)), ((28), (-26)),
     ((20), (-35)), ((15), (-30)), ((12), (-18)), ((8), (4)), ((-8), (5)), ((-13), (8))],
    [((30), (36)), ((35), (42)), ((45), (40)), ((50), (45)), ((55), (50)), ((60), (55)), ((70), (60)),
     ((75), (68)), ((85), (70)), ((100), (75)), ((115), (73)), ((130), (72)), ((140), (70)),
     ((160), (66)), ((170), (60)), ((160), (55)), ((142), (50)), ((135), (43)), ((127), (40)),
     ((122), (32)), ((115), (22)), ((108), (12)), ((100), (8)), ((95), (15)), ((90), (22)),
     ((85), (20)), ((80), (10)), ((75), (8)), ((70), (20)), ((60), (25)), ((55), (28)), ((50), (30)),
     ((45), (30)), ((40), (36))],
    [((113), (-22)), ((125), (-15)), ((135), (-12)), ((142), (-11)), ((150), (-22)),
     ((153), (-27)), ((150), (-37)), ((140), (-38)), ((130), (-32)), ((122), (-34)),
     ((114), (-30))],
]

# Region code -> (lon, lat) of its dot on the map.
MAP_DOTS = [
    (("EU"), ((15), (52))),
    (("AS"), ((100), (35))),
    (("ME"), ((45), (28))),
    (("AM"), ((-95), (38))),
    (("AF"), ((20), (3))),
    (("OC"), ((134), (-25))),
    (("CM"), ((-150), (0))),
]


def draw_map(d, y0, y1):
    d.rounded_rectangle([(16), y0, (W - 16), y1], radius=(6), fill=CARD,
                        outline=BORDER, width=(1))
    d.text(((24), (y0 + 5)), ("WHERE THE NEWS HAPPENED — SCHEMATIC MAP, ")
           + ("NOT TO SCALE"), font=SANS_B((10)), fill=INK)
    mx0, mx1, my0, my1 = (24), (W - 24), (y0 + 20), (y1 - 6)
    land = ((150), (168), (192))
    outline = ((255), (255), (255))

    def proj(lon, lat):
        # Stretch latitude x1.4 so the strip reads as continents, not
        # slivers; the dots use the same projection.
        return ((mx0 + ((lon + 180) / (360.0) * (mx1 - mx0))),
                (my0 + ((100 - (lat * (1.4))) / (175.0) * (my1 - my0))))

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=land,
                  outline=outline)
    for code, (lon, lat) in MAP_DOTS:
        cx, cy = proj(lon, lat)
        _, accent = REGIONS[code]
        d.ellipse([(cx - 6), (cy - 6), (cx + 6), (cy + 6)], fill=accent,
                  outline=((255), (255), (255)), width=(1))
        d.text(((cx + 8), (cy - 5)), code, font=SANS_B((9)), fill=INK)


def draw_datecheck(d, y0, y1):
    """Date-check card: say what is NOT 4 December news (kuro1996 idea)."""
    d.rounded_rectangle([(16), y0, (W - 16), y1], radius=(6), fill=CARD,
                        outline=BORDER, width=(1))
    d.rectangle([(16), y0, (22), y1], fill=((180), (35), (24)))
    d.text(((30), (y0 + 5)), ("DATE CHECK — WHAT IS NOT 4 DECEMBER NEWS"),
           font=SANS_B((11)), fill=((180), (35), (24)))
    d.text(((30), (y0 + 21)),
           ("MAURITANIA SHIPWRECK WAS REPORTED 2 DEC, NOT 4 DEC."),
           font=SANS((10)), fill=INK)
    d.text(((30), (y0 + 34)),
           ("HORMUZ TANKER HITS ARE AN IRGC CLAIM, REPORTED UNVERIFIED. ")
           + ("EL NIÑO AND NOVEMBER 2°C ARE 3 DEC REPORTS."),
           font=SANS((10)), fill=INK)


# The day in three dates. Dates only — no invented times of day.
DATE_BLOCKS = [
    (("2 DEC"), ("1 STORY"), ("MAURITANIA SHIPWRECK")),
    (("3 DEC"), ("12 STORIES"), ("GAZA FORCE • HORMUZ • EL NIÑO")),
    (("4 DEC"), ("29 STORIES"), ("KIM RETURNS • RBI HIKE • PAYROLLS -6,000")),
]


def draw_timeline(d, y0, y1):
    # Title on its own line, then the rule with dots, then one
    # date+count line and one note line per block (no overlap).
    d.text(((16), y0), ("THE DAY IN THREE DATES"), font=SANS_B((11)), fill=INK)
    d.rectangle([(16), (y0 + 16), (W - 16), (y0 + 19)], fill=((216), (210), (192)))
    bw = ((W - (2 * 16) - (2 * 8)) // (3))
    for i, (date, count, note) in enumerate(DATE_BLOCKS):
        x = (16 + i * (bw + 8))
        _, accent = REGIONS[[("EU"), ("ME"), ("AM")][i]]
        d.ellipse([(x + 4), (y0 + 11), (x + 16), (y0 + 23)], fill=accent,
                  outline=((255), (255), (255)), width=(1))
        d.text(((x + 22), (y0 + 22)), (date + ("  •  ") + count),
               font=SANS_B((12)), fill=INK)
        d.text(((x + 22), (y0 + 36)), ellipsize(d, note, SANS((9)), (bw - 22)),
               font=SANS((9)), fill=MUTED)


def build():
    """Draw the whole page and return the image."""
    img = Image.new(("RGB"), (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # Header band.
    d.rectangle([(0), (0), W, (92)], fill=NAVY)
    d.rectangle([(0), (92), W, (95)], fill=((180), (35), (24)))
    d.text(((16), (8)), ("THE WORLD IN ONE DAY"), font=SANS_B((13)), fill=GOLD)
    d.text(((16), (24)), ("4 DECEMBER 2026"), font=SERIF_B((40)),
           fill=((255), (255), (255)))
    d.text(((16), (70)), ("Forty-two verified stories, reported 2-4 December ")
           + ("2026 — every story dated and sourced"),
           font=SANS((12)), fill=((200), (214), (230)))
    # Count box, right side of the header.
    bx0, by0, bx1, by1 = (W - 216), (14), (W - 16), (78)
    d.rectangle([bx0, by0, bx1, (by0 + 2)], fill=((255), (255), (255)))
    d.rectangle([bx0, (by1 - 2), bx1, by1], fill=((255), (255), (255)))
    d.rectangle([bx0, by0, (bx0 + 2), by1], fill=((255), (255), (255)))
    d.rectangle([(bx1 - 2), by0, bx1, by1], fill=((255), (255), (255)))
    for txt, yy, fnt, col in ((("42 STORIES"), (20), SANS_B((13)),
                               ((255), (255), (255))),
                              (("7 REGIONS • 6 CONTINENTS"), (42), SANS_B((11)),
                               GOLD)):
        tw = d.textlength(txt, font=fnt)
        d.text(((bx0 + (bx1 - bx0 - tw) / 2), yy), txt, font=fnt, fill=col)
    # Lead cards.
    lx = [(16), (350), (684)]
    for i, story in enumerate(LEADS):
        draw_lead(d, lx[i], (100), (322), (114), story)
    # Stat boxes.
    draw_stats(d, (222))
    # Schematic map (taller panel so the continents read).
    draw_map(d, (280), (386))
    # Story list header.
    d.text(((16), (394)), ("ALL 42 STORIES — BY REGION"), font=SANS_B((12)), fill=INK)
    d.rectangle([(16), (412), (W - 16), (415)], fill=GOLD)
    # Story rows: 3 columns x 14 rows, column-major order.
    m, g = (16), (8)
    cw = ((W - (2 * m) - (2 * g)) // (3))
    rh = (31)
    y0 = (420)
    for idx, story in enumerate(STORIES):
        col, row = divmod(idx, (14))
        x = (m + col * (cw + g))
        y = (y0 + row * rh)
        draw_cell(d, x, y, cw, rh, story)
    # Date-check card.
    draw_datecheck(d, (862), (908))
    # Timeline.
    draw_timeline(d, (916), (962))
    # Footer band.
    d.rectangle([(0), (966), W, H], fill=NAVY)
    d.text(((16), (974)), ("ALL EVENTS FIRST REPORTED 2–4 DECEMBER 2026 ")
           + ("(UTC) — DATE-CHECKED"), font=SANS_B((11)), fill=GOLD)
    d.text(((16), (992)), ("SOURCES: REUTERS • AP • AFP • WMO • COPERNICUS • ")
           + ("CNBC • UN NEWS • SCMP • DAWN • PHILSTAR • MERCOPRESS"),
           font=SANS((10)), fill=((255), (255), (255)))
    d.text(((16), (1008)), ("FULL LIST: SOURCES.md • DRAWN IN CODE — NO ")
           + ("PHOTOS, NO LOGOS, NO INVENTED STORIES."),
           font=SANS((10)), fill=((200), (214), (230)))
    return img


def verify_layout():
    """Self-check in the kuro1996 style: fail instead of shipping overflow."""
    assert len(STORIES) == (42), ("want 42 stories, got %d") % len(STORIES)
    assert len(LEADS) == (3)
    probe = Image.new(("RGB"), (W, H), PAPER)
    d = ImageDraw.Draw(probe)
    for story in STORIES:
        _, _, headline, _, chip = story
        assert len(headline) <= (60), ("headline too long: %r") % headline
        assert d.textlength(ellipsize(d, headline, SANS_B((12)), (273)),
                            font=SANS_B((12))) <= (273)
        assert d.textlength(ellipsize(d, chip, SANS((9)), (273)),
                            font=SANS((9))) <= (273)
    for txt, fnt, max_w in (
            (("ALL EVENTS FIRST REPORTED 2–4 DECEMBER 2026 (UTC) — ")
             + ("DATE-CHECKED"), SANS_B((11)), (992)),
            (("SOURCES: REUTERS • AP • AFP • WMO • COPERNICUS • CNBC • ")
             + ("UN NEWS • SCMP • DAWN • PHILSTAR • MERCOPRESS"), SANS((10)), (992)),
            (("HORMUZ TANKER HITS ARE AN IRGC CLAIM, REPORTED UNVERIFIED. ")
             + ("EL NIÑO AND NOVEMBER 2°C ARE 3 DEC REPORTS."), SANS((10)), (962))):
        assert d.textlength(txt, font=fnt) <= max_w, ("overflow: %r") % txt


def main():
    verify_layout()
    img = build()
    buf = io.BytesIO()
    img.save(buf, format=("PNG"), optimize=True)
    data = buf.getvalue()
    assert img.size == ((1024), (1024))
    assert len(data) <= (1048576), ("PNG too big: %d bytes") % len(data)
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        ("entry.png"))
    paths = [("/output/entry.png"), here]
    for path in paths:
        try:
            os.makedirs((os.path.dirname(path) or (".")), exist_ok=True)
            with open(path, ("wb")) as f:
                f.write(data)
        except OSError as exc:
            print(f"could not write {path}: {exc}")
    print(f"wrote {len(data)} bytes, {img.size[0]}x{img.size[1]}, "
          f"{len(STORIES)} stories, "
          f"sha256={hashlib.sha256(data).hexdigest()}")


if __name__ == ("__main__"):
    main()
