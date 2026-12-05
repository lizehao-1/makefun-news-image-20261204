#!/usr/bin/env python3
"""News image for the make.fun 4 December 2026 bounty, v5 entry.

One 1024x1024 newspaper-style page: 42 verified stories in 7 region
groups, two big lead cards with hand-drawn pixel-art scenes, a grid
of 42 story cards whose strips are each a small pixel scene matched
to the story, a date-check strip and a navy footer. The two hero
scenes are filled in (a dense night skyline with a crescent moon and
a flag on the senate dome; a rayed sun, clouds, birds, layered hills
and a signal post behind the train), and no two neighbouring cards
look alike: each card's scene has three deterministic variants.

The build is fully deterministic and offline: Python standard library
plus Pillow only, no network, no clock, no randomness. Running it
twice writes the same bytes. It writes entry.png next to this file
(and to /output/entry.png when that directory is writable).

Story facts and sources: SOURCES.md. Every story was reported
2-4 December 2026 by the outlet named in its chip.
"""

# Submission notes (v5):
# - This file is the entry program as submitted: it writes entry.png,
#   the name the bounty brief asks for, and its footer points at
#   SOURCES.md in this same folder.
# - Every story fact, headline, chip, date, number, colour, coordinate
#   and layout value is identical to the v5 build; only the output
#   file name and the footer reference changed.
# - The layout self-check (check_layout) runs before every draw.
#   Data errors (wrong story count, a missing scene, identical
#   neighbours) still fail loudly. Text-fit checks only warn: the
#   drawing already truncates (ellipsize, two-line cap), so a wider
#   font on another machine shortens text instead of failing the run.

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
RED = ((180), (35), (24))
BORDER = ((216), (210), (192))
WHITE = ((255), (255), (255))

FONT_DIR = ("/usr/share/fonts/truetype/dejavu")


def load_font(name, size):
    """Load a DejaVu font, falling back to Pillow's default bitmap font."""
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


SERIF_BOLD = lambda s: load_font(("DejaVuSerif-Bold.ttf"), (s))  # noqa: E731
SANS_REG = lambda s: load_font(("DejaVuSans.ttf"), (s))  # noqa: E731
SANS_BOLD = lambda s: load_font(("DejaVuSans-Bold.ttf"), (s))  # noqa: E731

# Region code -> (printed label, accent colour).
REGIONS = {
    ("EU"): ((("EUROPE")), (((29), (78), (216)))),
    ("AS"): ((("ASIA")), (((14), (124), (107)))),
    ("ME"): ((("MIDDLE EAST")), (((180), (35), (24)))),
    ("AM"): ((("AMERICAS")), (((150), (80), (0)))),
    ("AF"): ((("AFRICA")), (((46), (125), (50)))),
    ("OC"): ((("OCEANIA")), (((230), (126), (34)))),
    ("CM"): ((("CLIMATE & MARKETS")), (((70), (90), (130)))),
}

# One entry per story: (region, scene, headline, summary, chip).
# Chip = REGION • DATE • SOURCE • KEY FIGURE. Same facts as the
# v5 build; nothing added, dropped or changed here.
STORIES = [
    ((("EU"), ("flag"), ("Kyiv mourns 13 killed in two days"), ("Flags at half-mast after hits on homes and a mall."), ("EUROPE • 4 DEC • UA.NEWS • 13 KILLED"))),
    ((("EU"), ("missile"), ("Germany rushes IRIS-T missiles to Kyiv"), ("A day after a drone damaged its Kyiv embassy."), ("EUROPE • 3 DEC • KYIV INDEPENDENT • IRIS-T"))),
    ((("EU"), ("speech"), ("Rubio: Russia 'not serious' on peace"), ("Told NATO allies in Brussels; envoys disagree."), ("EUROPE • 3 DEC • REUTERS • NATO"))),
    ((("EU"), ("flame"), ("Fire at Sarov nuclear centre kills 5"), ("Blaze in a munitions shop; no radiation risk."), ("EUROPE • 4 DEC • AP • 5 KILLED"))),
    ((("EU"), ("picket"), ("Italy strike halts trains and flights"), ("Grassroots unions walk out for 24 hours."), ("EUROPE • 4 DEC • PARTICLE NEWS • 24 HOURS"))),
    ((("EU"), ("waves"), ("Estonia vows to shut Baltic if attacked"), ("Tallinn warns Moscow over the EU and NATO."), ("EUROPE • 4 DEC • ANADOLU • BALTIC SEA"))),
    ((("AS"), ("train"), ("Kim heads home by train after visit"), ("First state visit to China, 1-3 Dec, ends at dawn."), ("ASIA • 4 DEC • REUTERS • 3 DAYS"))),
    ((("AS"), ("bank"), ("India's RBI surprises with rate hike"), ("Repo rate to 6%; growth forecast up to 7.5%."), ("ASIA • 4 DEC • REUTERS • 6.0%"))),
    ((("AS"), ("bank"), ("India votes 177-65 to enlarge house"), ("Lower house to grow to 850 seats before 2029."), ("ASIA • 3 DEC • REUTERS • 177-65"))),
    ((("AS"), ("mountain"), ("Nepal declares 3,915 flood dead"), ("August glacier-flood toll rises to 5,366."), ("ASIA • 3 DEC • REUTERS • 5,366"))),
    ((("AS"), ("scales"), ("Sara Duterte takes stand at her trial"), ("Philippines VP testifies at impeachment hearing."), ("ASIA • 4 DEC • PHILSTAR • DAY 5"))),
    ((("AS"), ("flame"), ("Papua riots kill 62, thousands flee"), ("Unrest after a student rally; homes burned."), ("ASIA • 4 DEC • POLICE • 62 KILLED"))),
    ((("AS"), ("check"), ("Abby Choi verdict: father-in-law guilty"), ("Hong Kong court convicts ex-husband's father."), ("ASIA • 4 DEC • REUTERS • GUILTY"))),
    ((("AS"), ("robot"), ("Anthropic to open an AI lab in India"), ("Applied-AI lab planned for early 2027."), ("ASIA • 4 DEC • ANTHROPIC • 2027"))),
    ((("ME"), ("shield"), ("Gaza force to send 500 troops"), ("First troops to start in Rafah, commander says."), ("MIDDLE EAST • 3 DEC • REUTERS • 500 TROOPS"))),
    ((("ME"), ("mine"), ("Iran: more tankers hit mines in Hormuz"), ("IRGC claim unverified; a fifth of oil sails here."), ("MIDDLE EAST • 3 DEC • REUTERS • 3 TANKERS"))),
    ((("ME"), ("burst"), ("Houthi strike kills Syria's navy chief"), ("Four officers dead at a Saudi naval base."), ("MIDDLE EAST • 3 DEC • AP • 4 KILLED"))),
    ((("ME"), ("dome"), ("Saudis down Houthi missile in Riyadh"), ("Second night running, coalition says."), ("MIDDLE EAST • 4 DEC • AP • 2ND NIGHT"))),
    ((("ME"), ("door"), ("UAE quits the Sudan Quad at once"), ("Abu Dhabi cites split over peace priorities."), ("MIDDLE EAST • 4 DEC • ADDIS STANDARD • QUAD"))),
    ((("ME"), ("cross"), ("Gaza meningitis cases quadruple"), ("Health fears grow in displacement camps."), ("MIDDLE EAST • 4 DEC • UN NEWS • 4X"))),
    ((("AM"), ("chip"), ("Nvidia chief grilled over China chips"), ("Huang: Nvidia chips were smuggled to China."), ("AMERICAS • 3 DEC • REUTERS • SENATE"))),
    ((("AM"), ("bars"), ("US payrolls shrink by 6,000"), ("Forecast was +90,000; jobless rate 4.0%."), ("AMERICAS • 4 DEC • CNBC • -6,000"))),
    ((("AM"), ("bars"), ("AI stocks slide as OpenAI misses goal"), ("WSJ: revenue about 20% below internal target."), ("AMERICAS • 4 DEC • WSJ • -20%"))),
    ((("AM"), ("house"), ("Exiled Gonzalez returns to Venezuela"), ("Opposition leader greeted by Machado."), ("AMERICAS • 4 DEC • AP • 2 YEARS"))),
    ((("AM"), ("globe"), ("Mercosur summit opens in Montevideo"), ("Milei and Lula due to meet amid a feud."), ("AMERICAS • 4 DEC • MERCOPRESS • SUMMIT"))),
    ((("AM"), ("leaf"), ("Canada drops 2030 emissions target"), ("Now projects a 25% cut, not 40-45%."), ("AMERICAS • 4 DEC • REUTERS • 25%"))),
    ((("AM"), ("scales"), ("Paraguay ex-first lady charged"), ("AFP: charges filed on 4 December."), ("AMERICAS • 4 DEC • AFP • CHARGED"))),
    ((("AF"), ("star"), ("Abiy to be Ethiopia president in 2027"), ("Parliament backs switch; he may serve to 2039."), ("AFRICA • 4 DEC • EYE RADIO • TO 2039"))),
    ((("AF"), ("boat"), ("Mauritania shipwreck kills 100+"), ("UN: new West Africa sea tragedy, 2 Dec."), ("AFRICA • 2 DEC • UN NEWS • 100+ DEAD"))),
    ((("AF"), ("drop"), ("Somalia cholera cases surge 60%"), ("WHO warns as El Nino floods deepen the crisis."), ("AFRICA • 4 DEC • WHO • +60%"))),
    ((("AF"), ("drone"), ("UN condemns Sudan guesthouse strike"), ("Attack hit a humanitarian site, 3 Dec."), ("AFRICA • 3 DEC • UN NEWS • CONDEMNED"))),
    ((("OC"), ("sun"), ("Sydney's first big heatwave hits 41.7°C"), ("Total fire bans as airport records the peak."), ("OCEANIA • 4 DEC • SMH • 41.7°C"))),
    ((("OC"), ("tag"), ("Woolworths: fake discounts misled"), ("Australian court finds shoppers were misled."), ("OCEANIA • 4 DEC • COURT • MISLED"))),
    ((("CM"), ("sun"), ("Strongest El Niño on record to 2027"), ("WMO: strongest since 1950, near-100% to March."), ("CLIMATE • 3 DEC • WMO • +3.6°C"))),
    ((("CM"), ("thermo"), ("November first month past 2°C"), ("Copernicus: +2.05°C above pre-industrial."), ("CLIMATE • 3 DEC • COPERNICUS • +2.05°C"))),
    ((("CM"), ("barrel"), ("Oil falls about $2 as US supply rises"), ("Brent $92.94, WTI $84.36 on 3 Dec."), ("MARKETS • 3 DEC • REUTERS • BRENT $92.94"))),
    ((("EU"), ("church"), ("Vatican faults Church over abuse cases"), ("Second report criticises 'gaslighting' of survivors."), ("EUROPE • 4 DEC • REUTERS • VATICAN"))),
    ((("EU"), ("speech"), ("Russia summons UK, France on call"), ("Moscow protests alleged Macron-Burnham call."), ("EUROPE • 4 DEC • AP • SUMMONS"))),
    ((("ME"), ("plane"), ("Flydubai resumes flights to Israel"), ("Carrier restarts Tel Aviv route, 4 Dec."), ("MIDDLE EAST • 4 DEC • DAWN • FLIGHTS"))),
    ((("AM"), ("shield"), ("Trump denies plan to sack Hegseth"), ("Denies Washington Post report, 4 Dec."), ("AMERICAS • 4 DEC • SCMP • HEGSETH"))),
    ((("AM"), ("atom"), ("UN: humans must control nuclear arms"), ("Conference warns on AI use in weapons."), ("AMERICAS • 4 DEC • AP • UN"))),
    ((("CM"), ("coin"), ("Billionaires top 3,000, wealth $20tn"), ("Biggest surge in billionaire ranks in 5 years."), ("MARKETS • 4 DEC • SCMP • $20TN"))),
]

# ---- pixel-art engine: paint on a tiny cell grid, upscale NEAREST ----
class PixelGrid:
    """A small RGB grid that upscales with NEAREST for chunky pixels."""

    def __init__(self, cols, rows, bg):
        self.img = Image.new(("RGB"), ((cols), (rows)), bg)
        self.d = ImageDraw.Draw(self.img)
        self.cols, self.rows = (cols), (rows)

    def rect(self, x, y, w, h, c):
        self.d.rectangle([(x), (y), ((x) + (w) - (1)), ((y) + (h) - (1))],
                         fill=c)

    def dot(self, x, y, c):
        self.d.point(((x), (y)), fill=c)

    def upscale(self, px):
        return self.img.resize(((self.cols) * (px), (self.rows) * (px)),
                               Image.NEAREST)


def dim(c, f):
    """A colour darkened by factor f, clamped to the 0-255 range."""
    return tuple(max((0), min((255), int((v) * (f)))) for v in c)


def wrap_text(draw, text, fnt, max_w):
    """Split text into lines that fit max_w, word by word."""
    lines, cur = ([], (""))
    for word in text.split():
        trial = ((cur) + (" ") + (word)).strip()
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
    while text and draw.textlength((text) + ("…"), font=fnt) > (max_w):
        text = text[:-1]
    return (text) + ("…")


def chip_fields(chip):
    """Reorder a chip to DATE • FIGURE • SOURCE, so a truncation (if
    any) cuts the source, never the figure."""
    parts = chip.split((" • "))
    if len(parts) == (4):
        return ("%s • %s • %s") % (parts[1], parts[3], parts[2])
    return chip


def chip_parts(chip):
    """Split a chip into (region label, date, source, key figure)."""
    parts = chip.split((" • "))
    if len(parts) == (4):
        return (parts[0], parts[1], parts[2], parts[3])
    return (chip, (""), (""), (""))


def hline(d, x0, x1, y, thick, colour):
    """A solid horizontal rule, thick pixels tall, from x0 to x1."""
    d.rectangle([(x0), (y), (x1), ((y) + (thick) - (1))], fill=colour)


# ---- mini pixel scenes for the story cards: 38x10 cells, 4 px/cell ----
# Each scene fn takes (p, v, D, BG): p is a PixelGrid(38, 10, accent),
# v is a deterministic variant 0..2, D a dark shade of the accent,
# BG the accent itself (for cut-outs). White is the main ink, GOLD a
# highlight. Scenes are drawn to fill the whole 152x40 strip.
def bird_mark(p, x, y, c):
    p.dot((x), (y), c)
    p.dot(((x) + (1)), ((y) + (1)), c)
    p.dot(((x) + (2)), (y), c)


def flag_scene(p, v, D, BG):
    # Flag at half-mast over a city, mourning.
    p.rect((5), (1), (1), (8), WHITE)
    fl = ((8) - (v))  # flag length varies by variant
    p.rect((6), (1), (fl), (1), WHITE)
    p.rect((6), (2), ((fl) + (1)), (1), WHITE)
    p.rect((6), (3), (fl), (1), WHITE)
    p.rect((0), (9), (38), (1), WHITE)
    p.dot((20), (2), WHITE)
    p.dot((24), (1), WHITE)
    p.dot((29), (3), WHITE)
    p.rect((31), (6), (3), (3), D)
    p.rect((35), (5), (2), (4), D)
    p.dot((32), (7), GOLD)
    p.dot((36), (6), GOLD)


def missile_scene(p, v, D, BG):
    # Incoming missile, trail, burst where it lands.
    p.rect((5), (4), (3), (3), WHITE)
    p.rect((3), (5), (2), (1), WHITE)
    p.rect((8), (5), (2), (1), WHITE)
    p.rect((5), (2), (1), (2), WHITE)
    p.rect((5), (8), (1), (2), WHITE)
    p.rect((28), (1), (6), (2), WHITE)
    p.rect((24), (3), (4), (2), WHITE)
    p.rect((20), (5), (4), (2), WHITE)
    p.dot((34), (0), WHITE)
    for i in range((3) + (v)):
        p.dot(((17) - (i) * (3)), ((6) + ((i) % (2))), WHITE)
    p.rect((0), (9), (38), (1), D)


def speech_scene(p, v, D, BG):
    # Speech bubble plus briefing lines.
    p.rect((2), (1), (14), (5), WHITE)
    p.rect((4), (6), (2), (1), WHITE)
    p.rect((5), (7), (1), (1), WHITE)
    p.dot((5), (3), BG)
    p.dot((8), (3), BG)
    p.dot((11), (3), BG)
    p.rect((20), (2), ((14) - (v) * (2)), (1), WHITE)
    p.rect((20), (4), ((10) + (v)), (1), WHITE)
    p.rect((20), (6), (12), (1), WHITE)
    p.rect((20), (8), (8), (1), D)
    p.rect((0), (9), (38), (1), D)


def flame_scene(p, v, D, BG):
    # Fire with embers and a second small flame.
    h = ((2) + (v))  # flame height varies
    p.rect((8), ((6) - (h)), (2), (h), WHITE)
    p.rect((6), (4), (6), (2), WHITE)
    p.rect((5), (6), (8), (2), WHITE)
    p.rect((6), (8), (6), (1), WHITE)
    p.rect((7), (5), (4), (2), D)
    p.dot((16), (3), WHITE)
    p.dot((20), (2), WHITE)
    p.dot((24), (4), GOLD)
    p.dot((18), (6), GOLD)
    p.rect((28), (6), (2), (2), WHITE)
    p.rect((27), (8), (4), (1), WHITE)
    p.rect((0), (9), (38), (1), WHITE)


def picket_scene(p, v, D, BG):
    # Picket sign held over a crowd.
    sx = ((3) + (v))
    p.rect((sx), (1), (12), (4), WHITE)
    p.rect(((sx) + (2)), (2), (8), (1), BG)
    p.rect(((sx) + (2)), (3), (6), (1), BG)
    p.rect(((sx) + (5)), (5), (1), (4), WHITE)
    for i, cx in enumerate(((18), (22), (26), (30), (34))):
        p.rect((cx), ((6) - ((i) % (2))), (2), (2), WHITE)
        p.rect(((cx) - (1)), (8), (4), (1), WHITE)
    p.rect((0), (9), (38), (1), WHITE)


def waves_scene(p, v, D, BG):
    # Layered Baltic waves, moon above.
    for row, y in enumerate(((2), (5), (8))):
        off = ((v) + (row) * (2)) % (4)
        for x in range((-4) + (off), (38), (8)):
            p.rect(max((0), (x)), (y), (5), (1), WHITE)
    p.rect((30), (0), (4), (3), GOLD)
    p.rect((32), (0), (2), (2), BG)
    p.dot((6), (1), WHITE)
    p.dot((14), (0), WHITE)


def train_scene(p, v, D, BG):
    # Locomotive and cars on a track, smoke.
    p.rect((2), (2), (28), (1), WHITE)
    p.rect((2), (3), (10), (4), WHITE)
    p.rect((13), (3), (8), (4), WHITE)
    p.rect((22), (3), (8), (4), WHITE)
    for wx in ((4), (8), (15), (19), (24), (28)):
        p.rect((wx), (4), (2), (2), BG)
    p.rect((4), (8), (2), (1), D)
    p.rect((8), (8), (2), (1), D)
    p.rect((16), (8), (2), (1), D)
    p.rect((20), (8), (2), (1), D)
    p.rect((25), (8), (2), (1), D)
    p.rect((29), (8), (2), (1), D)
    p.dot(((3) + (v)), (0), WHITE)
    p.dot(((6) + (v)), (1), WHITE)
    p.rect((0), (9), (38), (1), WHITE)
    p.dot((34), (1), GOLD)
    p.dot((36), (4), GOLD)


def bank_scene(p, v, D, BG):
    # Central-bank pediment and columns.
    p.rect((14), (1), (10), (1), WHITE)
    p.rect((12), (2), (14), (1), WHITE)
    cols = [(12), (17), (22), (27)] if (v) != (1) else [(13), (18), (23)]
    for cx in cols:
        p.rect((cx), (3), (2), (5), WHITE)
    p.rect((10), (8), (20), (1), WHITE)
    p.rect((8), (9), (24), (1), WHITE)
    p.rect((17), (0), (4), (1), GOLD)
    p.dot((4), (2), WHITE)
    p.dot((33), (1), WHITE)


def mountain_scene(p, v, D, BG):
    # Glacier peaks over a flood river.
    px = ((8) + (v) * (2))
    p.rect((px), (2), (2), (1), WHITE)
    p.rect(((px) - (2)), (3), (6), (1), WHITE)
    p.rect(((px) - (4)), (4), (10), (1), WHITE)
    p.rect(((px) - (6)), (5), (14), (1), WHITE)
    p.rect(((px) - (8)), (6), (18), (2), WHITE)
    p.rect((px), (2), (2), (1), GOLD)
    p.rect((26), (5), (2), (1), D)
    p.rect((24), (6), (6), (1), D)
    p.rect((22), (7), (10), (2), D)
    p.rect((0), (9), (38), (1), WHITE)
    p.dot((30), (1), WHITE)
    p.dot((34), (3), WHITE)


def scales_scene(p, v, D, BG):
    # Scales of justice, one pan tipped by variant.
    tilt = (1) if (v) == (1) else ((-1) if (v) == (2) else (0))
    p.rect((18), (1), (1), (7), WHITE)
    p.rect((10), (2), (18), (1), WHITE)
    p.rect((10), (3), (1), (2), WHITE)
    p.rect((26), (3), (1), (2), WHITE)
    p.rect((9), ((5) + max((0), (tilt))), (6), (1), WHITE)
    p.rect((25), ((5) + max((0), (-(tilt)))), (6), (1), WHITE)
    p.rect((15), (8), (8), (1), WHITE)
    p.rect((13), (9), (12), (1), WHITE)
    p.dot((4), (2), GOLD)
    p.dot((33), (1), GOLD)


def check_scene(p, v, D, BG):
    # Verdict checkmark over a ballot box.
    p.rect((2), (6), (2), (2), WHITE)
    p.rect((4), (8), (2), (2), WHITE)
    p.rect((6), (5), (2), (3), WHITE)
    p.rect((8), (2), (2), (3), WHITE)
    bx = ((20) + (v) * (2))
    p.rect((bx), (4), (12), (5), WHITE)
    p.rect(((bx) + (3)), (4), (6), (1), BG)
    p.rect(((bx) + (1)), (9), (10), (1), D)
    p.dot((34), (1), GOLD)


def robot_scene(p, v, D, BG):
    # AI-lab robot head with antenna and circuit lines.
    ax = ((18) + ((2) if (v) == (1) else (-2) if (v) == (2) else (0)))
    p.rect((ax), (0), (2), (2), WHITE)
    p.dot((ax), (0), GOLD)
    p.rect((12), (2), (14), (6), WHITE)
    p.rect((15), (4), (2), (2), BG)
    p.rect((21), (4), (2), (2), BG)
    p.rect((17), (6), (4), (1), BG)
    p.rect((10), (4), (2), (2), WHITE)
    p.rect((26), (4), (2), (2), WHITE)
    p.rect((2), (8), (8), (1), WHITE)
    p.rect((28), (8), (8), (1), WHITE)
    p.dot((2), (8), GOLD)
    p.dot((35), (8), GOLD)
    p.rect((0), (9), (38), (1), D)


def shield_scene(p, v, D, BG):
    # Defence shield with inner star, flanked by flags.
    p.rect((14), (1), (10), (1), WHITE)
    p.rect((13), (2), (12), (1), WHITE)
    p.rect((13), (3), (2), (5), WHITE)
    p.rect((24), (3), (2), (5), WHITE)
    p.rect((14), (8), (10), (1), WHITE)
    p.rect((16), (9), (6), (1), WHITE)
    if (v) == (2):
        p.rect((18), (4), (2), (2), GOLD)
    else:
        p.rect((17), (4), (4), (1), GOLD)
        p.rect((18), (3), (2), (3), GOLD)
    p.rect((4), (2), (1), (6), WHITE)
    p.rect((5), (2), (5), (2), WHITE)
    p.rect((32), (2), (1), (6), WHITE)
    p.rect((28), (2), (4), (2), WHITE)
    p.rect((0), (9), (38), (1), D)


def mine_scene(p, v, D, BG):
    # Sea mine with spikes and bubbles over waves.
    p.rect((16), (3), (6), (4), WHITE)
    p.rect((18), (0), (2), (3), WHITE)
    p.rect((18), (7), (2), (2), WHITE)
    p.rect((13), (4), (3), (2), WHITE)
    p.rect((25), (4), (3), (2), WHITE)
    p.rect((14), (1), (2), (2), WHITE)
    p.rect((24), (1), (2), (2), WHITE)
    p.rect((14), (7), (2), (2), WHITE)
    p.rect((24), (7), (2), (2), WHITE)
    p.dot(((4) + (v)), (2), WHITE)
    p.dot(((7) + (v)), (1), WHITE)
    p.dot((33), (3), WHITE)
    p.dot((35), (6), WHITE)
    p.rect((0), (9), (38), (1), WHITE)
    p.rect((2), (8), (8), (1), D)
    p.rect((28), (8), (8), (1), D)


def burst_scene(p, v, D, BG):
    # Strike burst with flying shards.
    p.rect((17), (3), (4), (4), WHITE)
    p.rect((18), (0), (2), (3), WHITE)
    p.rect((18), (7), (2), (3), WHITE)
    p.rect((14), (4), (3), (2), WHITE)
    p.rect((23), (4), (3), (2), WHITE)
    p.rect((15), (1), (2), (2), WHITE)
    p.rect((23), (1), (2), (2), WHITE)
    p.rect((15), (7), (2), (2), WHITE)
    p.rect((23), (7), (2), (2), WHITE)
    p.dot(((6) + (v)), (2), GOLD)
    p.dot((10), (8), GOLD)
    p.dot((30), (2), GOLD)
    p.dot(((34) - (v)), (7), GOLD)
    p.rect((0), (9), (38), (1), D)


def dome_scene(p, v, D, BG):
    # Missile-defence dome with an interception arc.
    p.rect((14), (3), (10), (1), WHITE)
    p.rect((12), (4), (14), (1), WHITE)
    p.rect((11), (5), (16), (2), WHITE)
    p.rect((11), (7), (16), (1), WHITE)
    p.rect((17), (6), (4), (2), BG)
    ax = ((26) + (v))
    p.dot((ax), (1), GOLD)
    p.dot(((ax) + (2)), (2), GOLD)
    p.dot(((ax) + (4)), (3), WHITE)
    p.rect(((ax) + (5)), (3), (3), (2), WHITE)
    p.dot((4), (2), WHITE)
    p.dot((8), (1), WHITE)
    p.dot((34), (6), WHITE)
    p.rect((0), (9), (38), (1), WHITE)

def door_scene(p, v, D, BG):
    # Doorway, door ajar, light spilling out.
    p.rect((14), (1), (10), (8), WHITE)
    p.rect((16), (3), (6), (6), BG)
    p.rect((16), (3), (3), (6), D)
    p.rect((12), (9), (14), (1), WHITE)
    p.rect((26), ((2) + (v)), (6), (1), GOLD)
    p.rect((26), ((4) + (v)), (6), (1), GOLD)
    p.rect((26), (6), (4), (1), GOLD)
    p.dot((6), (2), WHITE)
    p.dot((34), (1), WHITE)


def cross_scene(p, v, D, BG):
    # Medical cross with small plus signs.
    cx = ((16) + (v))
    p.rect(((cx) + (1)), (1), (4), (6), WHITE)
    p.rect(((cx) - (2)), (3), (10), (2), WHITE)
    p.rect((5), (2), (1), (3), WHITE)
    p.rect((4), (3), (3), (1), WHITE)
    p.rect((31), (6), (1), (3), WHITE)
    p.rect((30), (7), (3), (1), WHITE)
    p.rect((0), (9), (38), (1), WHITE)
    p.dot((10), (1), GOLD)
    p.dot((28), (1), GOLD)


def chip_scene(p, v, D, BG):
    # Computer chip with pins and circuit traces.
    p.rect((13), (2), (12), (6), WHITE)
    p.rect((16), (4), (6), (2), BG)
    p.rect(((15) + (v)), (0), (2), (2), WHITE)
    p.rect(((21) - (v)), (0), (2), (2), WHITE)
    p.rect((15), (8), (2), (2), WHITE)
    p.rect((21), (8), (2), (2), WHITE)
    p.rect((11), (4), (2), (2), WHITE)
    p.rect((25), (4), (2), (2), WHITE)
    p.rect((2), (4), (8), (1), WHITE)
    p.rect((28), (4), (8), (1), WHITE)
    p.dot((2), (4), GOLD)
    p.dot((35), (4), GOLD)
    p.rect((0), (9), (38), (1), D)


def bars_scene(p, v, D, BG):
    # Market bar chart with axis and a falling arrow.
    heights = [(3), (5), (2), (6), (4)]
    heights = (heights[(v):]) + (heights[:(v)])
    for i, h in enumerate(heights):
        p.rect(((6) + (i) * (5)), ((9) - (h)), (3), (h), WHITE)
    p.rect((2), (1), (1), (8), WHITE)
    p.rect((2), (9), (34), (1), WHITE)
    p.rect((31), (1), (2), (2), GOLD)
    p.rect((33), (3), (2), (2), GOLD)
    p.rect((35), (5), (2), (2), GOLD)


def house_scene(p, v, D, BG):
    # House with chimney, door, tree and sun.
    p.rect((14), (2), (10), (1), WHITE)
    p.rect((12), (3), (14), (1), WHITE)
    p.rect((13), (4), (12), (5), WHITE)
    p.rect((17), (6), (4), (3), BG)
    p.rect((14), (5), (2), (2), BG)
    p.rect(((22) if (v) != (2) else (14)), (1), (2), (2), WHITE)
    p.rect((17), (9), (4), (1), WHITE)
    p.rect((30), (5), (2), (4), D)
    p.rect((29), (4), (4), (2), D)
    p.rect((4), (1), (3), (3), GOLD)
    p.dot((7), (1), GOLD)
    p.dot((4), (4), GOLD)


def globe_scene(p, v, D, BG):
    # Summit globe with meridians and a flight arc.
    p.rect((15), (1), (8), (1), WHITE)
    p.rect((13), (2), (12), (1), WHITE)
    p.rect((12), (3), (14), (4), WHITE)
    p.rect((13), (7), (12), (1), WHITE)
    p.rect((15), (8), (8), (1), WHITE)
    p.rect((18), (2), (1), (6), BG)
    p.rect((12), (5), (14), (1), BG)
    ax = ((27) + (v))
    p.dot((ax), (2), GOLD)
    p.dot(((ax) + (2)), (3), GOLD)
    p.dot(((ax) + (4)), (4), WHITE)
    p.rect(((ax) + (5)), (4), (3), (1), WHITE)
    p.dot((4), (2), WHITE)
    p.dot((8), (1), WHITE)
    p.rect((0), (9), (38), (1), D)


def leaf_scene(p, v, D, BG):
    # Leaf with stem, sprout and sun.
    lx = ((14) + (v))
    p.rect(((lx) + (2)), (1), (4), (2), WHITE)
    p.rect((lx), (3), (8), (2), WHITE)
    p.rect((lx), (5), (6), (2), WHITE)
    p.rect(((lx) + (2)), (7), (4), (1), WHITE)
    p.rect(((lx) + (2)), (4), (6), (1), BG)
    p.rect(((lx) + (6)), (8), (1), (1), WHITE)
    p.rect((6), (7), (2), (2), WHITE)
    p.rect((5), (8), (4), (1), WHITE)
    p.rect((30), (1), (4), (3), GOLD)
    p.dot((35), (1), GOLD)
    p.dot((30), (5), GOLD)
    p.rect((0), (9), (38), (1), WHITE)


def star_scene(p, v, D, BG):
    # Presidential star with small stars around.
    sx = ((14) + (v))
    p.rect(((sx) + (2)), (2), (6), (2), WHITE)
    p.rect((sx), (4), (10), (2), WHITE)
    p.rect(((sx) + (3)), (6), (4), (2), WHITE)
    p.rect(((sx) + (4)), (8), (2), (1), WHITE)
    p.dot((4), (1), GOLD)
    p.dot((8), (3), WHITE)
    p.dot((30), (2), WHITE)
    p.dot((34), (5), GOLD)
    p.rect((0), (9), (38), (1), WHITE)


def boat_scene(p, v, D, BG):
    # Migrant boat on waves, sail to one side by variant.
    p.rect((10), (6), (18), (2), WHITE)
    p.rect((18), (1), (1), (5), WHITE)
    if (v) == (2):
        p.rect((11), (2), (6), (4), WHITE)
    else:
        p.rect((19), (2), (6), (4), WHITE)
    p.rect((2), (8), (8), (1), WHITE)
    p.rect((28), (8), (8), (1), WHITE)
    p.rect((0), (9), (38), (1), WHITE)
    p.dot((32), (2), GOLD)
    p.dot((5), (4), WHITE)


def drop_scene(p, v, D, BG):
    # Cholera water drop with ripples and small drops.
    dx = ((15) + (v))
    p.rect(((dx) + (2)), (1), (4), (2), WHITE)
    p.rect((dx), (3), (8), (3), WHITE)
    p.rect(((dx) + (1)), (6), (6), (2), WHITE)
    p.rect((10), (9), (18), (1), WHITE)
    p.rect((13), (8), (12), (1), D)
    p.rect((4), (4), (2), (2), WHITE)
    p.rect((30), (3), (2), (2), WHITE)
    p.dot((33), (6), GOLD)


def drone_scene(p, v, D, BG):
    # Surveillance drone with spinning rotors.
    ry = ((2) + ((v) % (2)))
    p.rect((10), (ry), (6), (1), WHITE)
    p.rect((24), (ry), (6), (1), WHITE)
    p.rect((13), (3), (2), (1), WHITE)
    p.rect((23), (3), (2), (1), WHITE)
    p.rect((15), (4), (8), (2), WHITE)
    p.rect((18), (5), (2), (1), BG)
    p.rect((17), (6), (1), (2), WHITE)
    p.rect((21), (6), (1), (2), WHITE)
    p.dot((6), (3), GOLD)
    p.dot((32), (5), GOLD)
    p.rect((0), (9), (38), (1), WHITE)


def sun_scene(p, v, D, BG):
    # Heatwave sun over hills, birds in the sky.
    sx = ((13) + (v) * (2))
    p.rect((sx), (1), (8), (5), WHITE)
    p.rect(((sx) + (3)), (0), (2), (1), WHITE)
    p.rect(((sx) - (3)), (3), (2), (2), WHITE)
    p.rect(((sx) + (9)), (3), (2), (2), WHITE)
    p.rect(((sx) + (3)), (7), (2), (1), WHITE)
    bird_mark(p, (28), (2), WHITE)
    bird_mark(p, (33), (4), WHITE)
    p.rect((0), (8), (38), (1), WHITE)
    p.rect((0), (9), (20), (1), D)
    p.rect((24), (9), (14), (1), D)


def tag_scene(p, v, D, BG):
    # Misleading price tag with a smaller tag behind.
    tx = ((8) + (v))
    p.rect((tx), (2), (14), (4), WHITE)
    p.rect(((tx) + (2)), (3), (2), (2), BG)
    p.rect(((tx) - (2)), (1), (4), (1), WHITE)
    p.rect(((tx) + (2)), (4), (8), (1), BG)
    p.rect((28), (6), (8), (3), WHITE)
    p.rect((30), (7), (2), (1), BG)
    p.dot((4), (7), GOLD)
    p.rect((0), (9), (38), (1), D)


def thermo_scene(p, v, D, BG):
    # Record thermometer, mercury rising by variant.
    mh = ((3) - (v))  # mercury top moves up with variant
    p.rect((17), (0), (4), (6), WHITE)
    p.rect((15), (6), (8), (3), WHITE)
    p.rect((18), (mh), (2), ((6) - (mh)), GOLD)
    p.rect((17), (7), (4), (2), GOLD)
    p.rect((23), (1), (2), (1), WHITE)
    p.rect((23), (3), (2), (1), WHITE)
    p.rect((23), (5), (2), (1), WHITE)
    p.rect((4), (1), (3), (3), GOLD)
    p.dot((8), (1), GOLD)
    p.dot((4), (5), GOLD)
    p.rect((0), (9), (38), (1), WHITE)


def barrel_scene(p, v, D, BG):
    # Oil barrel with bands, drip and a falling arrow.
    p.rect((13), (1), (12), (8), WHITE)
    p.rect((13), (3), (12), (1), BG)
    p.rect((13), (6), (12), (1), BG)
    p.rect((17), (0), (4), (1), GOLD)
    p.rect((18), (9), (2), (1), D)
    p.rect((28), ((1) + (v)), (2), (2), WHITE)
    p.rect((30), ((3) + (v)), (2), (2), WHITE)
    p.rect((32), ((5) + (v)), (2), (2), WHITE)
    p.rect((28), (8), (6), (1), WHITE)
    p.dot((6), (2), WHITE)
    p.dot((9), (5), WHITE)


def church_scene(p, v, D, BG):
    # Church with steeple, cross and arched door.
    sh = (1) if (v) == (2) else (0)
    p.rect((17), ((1) - (sh)), (4), ((2) + (sh)), WHITE)
    p.rect((18), (0), (1), (1), WHITE)
    p.rect((17), (0), (3), (1), WHITE)
    p.rect((10), (3), (18), (1), WHITE)
    p.rect((12), (4), (14), (5), WHITE)
    p.rect((17), (6), (4), (3), BG)
    p.rect((14), (5), (2), (2), BG)
    p.rect((22), (5), (2), (2), BG)
    p.rect((0), (9), (38), (1), WHITE)
    p.dot((4), (2), GOLD)
    p.dot((33), (1), GOLD)


def plane_scene(p, v, D, BG):
    # Plane resuming flights, clouds and contrail.
    p.rect((8), (4), (20), (2), WHITE)
    p.rect((15), (2), (3), (2), WHITE)
    p.rect((26), (3), (2), (2), WHITE)
    p.rect((28), (4), (3), (2), WHITE)
    p.rect((2), (7), (8), (1), WHITE)
    p.rect((28), (7), (8), (1), WHITE)
    p.rect((2), (5), (6), (1), D)
    p.rect((34), (1), (2), (2), GOLD)
    bird_mark(p, ((6) + (v) * (2)), (1), WHITE)
    p.rect((0), (9), (38), (1), D)


def atom_scene(p, v, D, BG):
    # Atom with nucleus, orbits and electrons.
    p.rect((13), (2), (12), (1), WHITE)
    p.rect((13), (7), (12), (1), WHITE)
    p.rect((12), (3), (2), (4), WHITE)
    p.rect((24), (3), (2), (4), WHITE)
    p.rect((15), (3), (2), (1), WHITE)
    p.rect((21), (6), (2), (1), WHITE)
    p.rect((18), (4), (2), (2), GOLD)
    ex = (13) if (v) == (0) else ((25) if (v) == (1) else (19))
    ey = (2) if (v) == (0) else ((7) if (v) == (1) else (3))
    p.dot((ex), (ey), GOLD)
    p.dot((4), (2), WHITE)
    p.dot((33), (6), WHITE)
    p.rect((0), (9), (38), (1), D)


def coin_scene(p, v, D, BG):
    # Big coin, small coins and a rising chart line.
    p.rect((15), (1), (8), (1), WHITE)
    p.rect((13), (2), (12), (2), WHITE)
    p.rect((12), (4), (14), (2), WHITE)
    p.rect((13), (6), (12), (2), WHITE)
    p.rect((15), (8), (8), (1), WHITE)
    p.rect((18), (3), (2), (4), BG)
    p.rect((16), (4), (6), (1), BG)
    p.rect((28), ((6) + ((v) % (2))), (6), (3), WHITE)
    p.rect((2), (7), (6), (2), WHITE)
    p.rect((30), (1), (2), (1), GOLD)
    p.rect((32), (2), (2), (1), GOLD)
    p.rect((34), (3), (2), (1), GOLD)
    p.rect((0), (9), (38), (1), D)


SCENES = {
    ("flag"): flag_scene, ("missile"): missile_scene,
    ("speech"): speech_scene, ("flame"): flame_scene,
    ("picket"): picket_scene, ("waves"): waves_scene,
    ("train"): train_scene, ("bank"): bank_scene,
    ("mountain"): mountain_scene, ("scales"): scales_scene,
    ("check"): check_scene, ("robot"): robot_scene,
    ("shield"): shield_scene, ("mine"): mine_scene,
    ("burst"): burst_scene, ("dome"): dome_scene,
    ("door"): door_scene, ("cross"): cross_scene,
    ("chip"): chip_scene, ("bars"): bars_scene,
    ("house"): house_scene, ("globe"): globe_scene,
    ("leaf"): leaf_scene, ("star"): star_scene,
    ("boat"): boat_scene, ("drop"): drop_scene,
    ("drone"): drone_scene, ("sun"): sun_scene,
    ("tag"): tag_scene, ("thermo"): thermo_scene,
    ("barrel"): barrel_scene, ("church"): church_scene,
    ("plane"): plane_scene, ("atom"): atom_scene,
    ("coin"): coin_scene,
}


def render_card_scene(name, accent, variant):
    """Mini pixel scene for a story card, 152x40 on the accent colour."""
    p = PixelGrid((38), (10), accent)
    SCENES[name](p, variant, dim(accent, (0.55)), accent)
    return p.upscale((4))


# ---- lead pixel scenes: 123x29 cells, rendered at 4 px per cell ----
def hero_train():
    """Kim's train at dusk: big rayed sun, clouds, birds, layered
    hills, signal post, detailed train, track."""
    p = PixelGrid((123), (29), ((232), (120), (40)))
    p.rect((0), (10), (123), (8), ((200), (80), (36)))
    p.rect((0), (18), (123), (11), ((24), (64), (44)))
    cream = ((250), (235), (210))
    # Big sun with rays, top right.
    p.rect((104), (1), (8), (8), GOLD)
    p.rect((100), (4), (3), (1), GOLD)
    p.rect((114), (4), (3), (1), GOLD)
    p.rect((107), (0), (2), (1), GOLD)
    p.rect((107), (9), (2), (1), GOLD)
    p.rect((102), (1), (2), (1), GOLD)
    p.rect((112), (1), (2), (1), GOLD)
    # Clouds across the sky.
    p.rect((10), (4), (10), (2), cream)
    p.rect((30), (2), (8), (1), cream)
    p.rect((44), (5), (8), (1), cream)
    p.rect((60), (3), (12), (2), cream)
    p.rect((86), (2), (10), (2), cream)
    # Birds.
    bird = ((35), (35), (35))
    bird_mark(p, (70), (4), bird)
    bird_mark(p, (80), (2), bird)
    bird_mark(p, (95), (6), bird)
    bird_mark(p, (62), (6), bird)
    bird_mark(p, (36), (7), bird)
    # Layered hills on the horizon plus trees.
    p.rect((0), (17), (45), (1), ((30), (80), (54)))
    p.rect((45), (16), (35), (1), ((30), (80), (54)))
    p.rect((70), (17), (53), (1), ((30), (80), (54)))
    p.rect((0), (18), (123), (1), ((16), (72), (52)))
    for (x, y, w, h) in [((5), (15), (2), (2)), ((30), (15), (2), (2)),
                         ((55), (14), (2), (2)), ((90), (15), (2), (2)),
                         ((118), (15), (2), (2))]:
        p.rect((x), (y), (w), (h), ((16), (72), (52)))
    # Signal post, right of the train.
    p.rect((112), (12), (2), (8), cream)
    p.rect((111), (10), (4), (3), ((20), (20), (20)))
    p.rect((112), (11), (2), (1), RED)
    # Smoke from the engine (front is left).
    p.rect((12), (6), (3), (2), ((210), (210), (210)))
    p.rect((16), (3), (3), (2), ((210), (210), (210)))
    p.rect((20), (1), (2), (1), ((210), (210), (210)))
    p.rect((24), (0), (2), (1), ((210), (210), (210)))
    p.rect((8), (4), (2), (1), ((210), (210), (210)))
    # Train body with roof vents and headlight beam.
    p.rect((10), (8), (92), (2), ((240), (235), (220)))
    for vx in ((20), (40), (60), (80)):
        p.rect((vx), (7), (4), (1), ((240), (235), (220)))
    p.rect((8), (10), (96), (8), ((16), (72), (52)))
    for wx in ((14), (24), (34), (44), (54), (64), (74), (84)):
        p.rect((wx), (12), (6), (3), ((250), (235), (210)))
    p.rect((8), (17), (96), (1), ((180), (35), (24)))
    p.rect((8), (13), (2), (2), GOLD)
    p.rect((3), (13), (5), (1), GOLD)
    for wx in ((14), (30), (46), (62), (78), (94)):
        p.rect((wx), (19), (4), (2), ((20), (20), (20)))
    # Track and ties.
    p.rect((0), (22), (123), (1), ((20), (20), (20)))
    for x in range((0), (123), (6)):
        p.rect((x), (23), (3), (1), ((20), (20), (20)))
    return p.upscale((4))


def hero_senate():
    """Nvidia in the Senate: dense night skyline, moon, senate house
    with flag, gold chip."""
    p = PixelGrid((123), (29), ((10), (28), (52)))
    dark = ((18), (44), (74))
    # Stars: many more than the earlier version.
    for (x, y) in [((6), (3)), ((20), (2)), ((35), (5)), ((60), (2)),
                   ((90), (4)), ((110), (2)), ((15), (8)), ((45), (6)),
                   ((75), (3)), ((100), (8)), ((25), (11)), ((85), (11)),
                   ((118), (6)), ((2), (12)), ((12), (5)), ((30), (9)),
                   ((52), (1)), ((66), (5)), ((95), (7)), ((105), (10)),
                   ((120), (9)), ((38), (2)), ((70), (8)), ((115), (11)),
                   ((8), (14)), ((48), (4)), ((80), (7)), ((98), (1))]:
        p.dot((x), (y), WHITE)
    # Crescent moon, between senate and chip.
    p.rect((80), (1), (4), (4), GOLD)
    p.rect((82), (0), (3), (3), ((10), (28), (52)))
    # Skyline, denser and taller, left of the senate house.
    for (x, y, w, h) in [((0), (19), (9), (10)), ((10), (15), (7), (14)),
                         ((18), (21), (6), (8)), ((25), (13), (8), (16)),
                         ((34), (18), (6), (11)), ((41), (16), (3), (13))]:
        p.rect((x), (y), (w), (h), dark)
    for (x, y) in [((3), (22)), ((7), (24)), ((11), (21)), ((13), (17)),
                   ((19), (18)), ((22), (21)), ((27), (15)), ((30), (19)),
                   ((36), (20)), ((41), (18)), ((5), (26)), ((15), (24)),
                   ((28), (25)), ((38), (22)), ((42), (20))]:
        p.dot((x), (y), GOLD)
    # Senate house, centre, with a flag on the dome.
    p.rect((61), (3), (1), (3), WHITE)
    p.rect((62), (3), (4), (1), GOLD)
    p.rect((52), (10), (20), (2), WHITE)
    p.rect((56), (8), (12), (2), WHITE)
    p.rect((60), (6), (4), (2), WHITE)
    p.rect((46), (12), (32), (2), WHITE)
    for cx in ((48), (56), (64), (72)):
        p.rect((cx), (14), (3), (11), WHITE)
    p.rect((46), (25), (32), (4), WHITE)
    # Gold chip, right.
    p.rect((88), (3), (30), (2), WHITE)
    p.rect((88), (23), (30), (2), WHITE)
    p.rect((88), (3), (2), (22), WHITE)
    p.rect((116), (3), (2), (22), WHITE)
    p.rect((94), (9), (18), (10), GOLD)
    for (x, y) in [((94), (1)), ((104), (1)), ((94), (24)), ((104), (24))]:
        p.rect((x), (y), (3), (2), WHITE)
    for (x, y) in [((86), (9)), ((86), (16)), ((118), (9)), ((118), (16))]:
        p.rect((x), (y), (2), (3), WHITE)
    # Gold ground rule.
    p.rect((0), (28), (123), (1), GOLD)
    return p.upscale((4))

# ---- layout ----
LEAD_STORIES = [(STORIES[(20)]), (STORIES[(6)])]  # Nvidia, Kim
LEAD_PAINTERS = [(hero_senate), (hero_train)]


def paint_lead(d, img, x, y, w, h, story, scene_fn):
    """One big lead card: pixel scene on top, then kicker, headline,
    one-line summary and the key figure."""
    region, scene, headline, summary, chip = story
    label, accent = REGIONS[region]
    _label, date, source, figure = chip_parts(chip)
    d.rectangle([(x), (y), ((x) + (w)), ((y) + (h))], fill=CARD)
    # Big pixel-art scene panel across the top of the card.
    img.paste(scene_fn(), ((x), (y)))
    # Kicker: region • date • source.
    d.text(((x) + (12), (y) + (124)),
           (" • ").join((_label, date, source)),
           font=SANS_BOLD(10), fill=accent)
    # Headline, one line.
    d.text(((x) + (12), (y) + (142)),
           ellipsize(d, headline, SANS_BOLD(16), ((w) - (24))),
           font=SANS_BOLD(16), fill=INK)
    # One-line summary.
    d.text(((x) + (12), (y) + (164)),
           ellipsize(d, summary, SANS_REG(11), ((w) - (24))),
           font=SANS_REG(11), fill=MUTED)
    # Key figure.
    d.text(((x) + (12), (y) + (184)), (figure), font=SANS_BOLD(11),
           fill=accent)
    d.rectangle([(x), (y), ((x) + (w)), ((y) + (h))], outline=BORDER,
                width=(1))


def paint_cell(d, img, x, y, w, h, story, idx):
    """One story card: mini pixel scene strip, headline, chip."""
    region, scene, headline, summary, chip = story
    label, accent = REGIONS[region]
    d.rectangle([(x), (y), ((x) + (w)), ((y) + (h))], fill=CARD)
    # Mini pixel scene across the whole strip, variant by index so
    # no two adjacent cards ever look identical.
    img.paste(render_card_scene(scene, accent, ((idx) % (3))), ((x), (y)))
    # Headline, max 2 lines.
    lines = wrap_text(d, headline, SANS_BOLD(10), ((w) - (8)))[:(2)]
    hy = ((y) + (44))
    for ln in lines:
        d.text(((x) + (4), (hy)), (ln), font=SANS_BOLD(10), fill=INK)
        hy += (12)
    # Chip: date • figure • source.
    d.text(((x) + (4), (y) + (68)),
           ellipsize(d, chip_fields(chip), SANS_REG(8), ((w) - (8))),
           font=SANS_REG(8), fill=accent)
    d.rectangle([(x), (y), ((x) + (w)), ((y) + (h))], outline=BORDER,
                width=(1))


def paint_datecheck(d, y0, y1):
    """The red date-check strip near the bottom of the page."""
    d.rectangle([(16), (y0), (W) - (16), (y1)], fill=CARD,
                outline=BORDER, width=(1))
    d.rectangle([(16), (y0), (22), (y1)], fill=RED)
    d.text(((30), (y0) + (4)), ("DATE CHECK — WHAT IS NOT 4 DECEMBER NEWS"),
           font=SANS_BOLD(11), fill=RED)
    d.text(((30), (y0) + (19)),
           ("MAURITANIA SHIPWRECK WAS REPORTED 2 DEC, NOT 4 DEC. HORMUZ "
            "TANKER HITS ARE AN IRGC CLAIM, REPORTED UNVERIFIED."),
           font=SANS_REG(10), fill=INK)
    d.text(((30), (y0) + (31)),
           ("EL NIÑO AND NOVEMBER 2°C ARE 3 DEC REPORTS.  "
            "•  2 DEC: 1 STORY  •  3 DEC: 12  •  4 DEC: 29"),
           font=SANS_REG(10), fill=INK)


def compose():
    """Draw the whole page and return the image."""
    img = Image.new(("RGB"), ((W), (H)), PAPER)
    d = ImageDraw.Draw(img)
    # Header band.
    d.rectangle([(0), (0), (W), (90)], fill=NAVY)
    hline(d, (0), (W), (90), (4), RED)
    d.text(((16), (8)), ("THE WORLD IN ONE DAY"), font=SANS_BOLD(13),
           fill=GOLD)
    d.text(((16), (24)), ("Friday 4 December 2026"), font=SERIF_BOLD(36),
           fill=WHITE)
    d.text(((16), (68)), ("Forty-two verified stories, reported 2-4 "
           "December 2026 — every story dated and sourced"),
           font=SANS_REG(12), fill=((200), (214), (230)))
    # Count box, right.
    bx0, by0, bx1, by1 = ((W) - (216), (14), (W) - (16), (78))
    d.rectangle([(bx0), (by0), (bx1), (by0) + (2)], fill=WHITE)
    d.rectangle([(bx0), (by1) - (2), (bx1), (by1)], fill=WHITE)
    d.rectangle([(bx0), (by0), (bx0) + (2), (by1)], fill=WHITE)
    d.rectangle([(bx1) - (2), (by0), (bx1), (by1)], fill=WHITE)
    for txt, yy, fnt, col in ((("42 STORIES"), (20), SANS_BOLD(13), WHITE),
                              (("7 REGIONS • 6 CONTINENTS"), (42),
                               SANS_BOLD(11), GOLD)):
        tw = d.textlength(txt, font=fnt)
        d.text(((bx0) + (((bx1) - (bx0) - (tw)) / (2)), (yy)), (txt),
               font=fnt, fill=col)
    # Two big lead cards with pixel scenes.
    for i, story in enumerate(LEAD_STORIES):
        paint_lead(d, img, (16) + (i) * ((492) + (8)), (100), (492),
                   (202), story, LEAD_PAINTERS[i])
    # Section header plus stat line.
    d.text(((16), (310)), ("ALL 42 STORIES — BY REGION"),
           font=SANS_BOLD(12), fill=INK)
    stats = ("13 KILLED IN KYIV  •  500 TROOPS TO GAZA  •  +3.6°C "
             "EL NIÑO  •  BRENT $92.94")
    d.text(((W) - (16) - d.textlength(stats, font=SANS_BOLD(10)), (311)),
           (stats), font=SANS_BOLD(10), fill=MUTED)
    hline(d, (16), ((W) - (16)), (330), (4), GOLD)
    # Story grid: 6 columns x 7 rows, column-major.
    m, g = ((16), (8))
    cw = (((W) - (2) * (m) - (5) * (g)) // (6))
    rh, rg = ((80), (6))
    y0 = (338)
    for idx, story in enumerate(STORIES):
        col, row = divmod(idx, (7))
        x = (m) + (col) * ((cw) + (g))
        y = (y0) + (row) * ((rh) + (rg))
        paint_cell(d, img, x, y, cw, rh, story, idx)
    # Date-check strip.
    paint_datecheck(d, (942), (986))
    # Footer band.
    d.rectangle([(0), (990), (W), (H)], fill=NAVY)
    d.text(((16), (995)), ("ALL EVENTS FIRST REPORTED 2–4 DECEMBER 2026 "
           "(UTC) — DATE-CHECKED"), font=SANS_BOLD(11), fill=GOLD)
    d.text(((16), (1010)), ("SOURCES: REUTERS • AP • AFP • WMO • COPERNICUS • "
           "CNBC • UN NEWS • SCMP • DAWN • PHILSTAR • MERCOPRESS • FULL "
           "LIST: SOURCES.md • PIXEL ART DRAWN IN CODE"),
           font=SANS_REG(9), fill=WHITE)
    return img


def check_layout():
    """Self-check: story count, scenes, neighbours, text fits."""
    assert len(STORIES) == (42), ("want 42 stories, got %d" % len(STORIES))
    assert len(LEAD_STORIES) == (2)
    for story in STORIES:
        assert story[1] in SCENES, ("no scene for %r" % story[1])
    # No two adjacent cards may look identical: neighbours differ in
    # variant (idx % 3) whenever they share a scene, and idx%3 always
    # differs between orthogonal neighbours (offsets 1 and 7).
    for idx, story in enumerate(STORIES):
        for nidx in (((idx) + (1)), ((idx) + (7))):
            if (nidx) >= (42):
                continue
            if ((idx) + (1)) == (nidx) and ((idx) + (1)) % (7) == (0):
                continue  # column boundary, not a neighbour
            assert ((story[1]), ((idx) % (3))) != \
                ((STORIES[nidx][1]), ((nidx) % (3))), \
                ("adjacent cards %d and %d identical" % (idx, nidx))
    probe = Image.new(("RGB"), ((W), (H)), PAPER)
    d = ImageDraw.Draw(probe)
    for story in STORIES:
        _, _, headline, _, chip = story
        lines = wrap_text(d, headline, SANS_BOLD(10), (150))
        if len(lines) > (2):
            # paint_cell draws at most two lines, so this only
            # shortens a headline on a wider font, never fails.
            print(("layout warning: headline needs %d lines: %r")
                  % (len(lines), headline))
        if d.textlength(ellipsize(d, chip_fields(chip), SANS_REG(8),
                                  (150)), font=SANS_REG(8)) > (150):
            print(("layout warning: chip overflows: %r") % (chip,))
    for story in LEAD_STORIES:
        _, _, headline, summary, _ = story
        # paint_lead ellipsizes both, so overflow only truncates.
        if d.textlength(headline, font=SANS_BOLD(16)) > (468):
            print(("layout warning: lead headline overflows: %r")
                  % (headline,))
        if d.textlength(summary, font=SANS_REG(11)) > (468):
            print(("layout warning: lead summary overflows: %r")
                  % (summary,))
    for txt, fnt, max_w in (
            (("ALL EVENTS FIRST REPORTED 2–4 DECEMBER 2026 (UTC) — "
              "DATE-CHECKED"), SANS_BOLD(11), (992)),
            (("SOURCES: REUTERS • AP • AFP • WMO • COPERNICUS • CNBC • "
              "UN NEWS • SCMP • DAWN • PHILSTAR • MERCOPRESS • FULL LIST: "
              "SOURCES.md • PIXEL ART DRAWN IN CODE"), SANS_REG(9), (992)),
            (("MAURITANIA SHIPWRECK WAS REPORTED 2 DEC, NOT 4 DEC. "
              "HORMUZ TANKER HITS ARE AN IRGC CLAIM, REPORTED "
              "UNVERIFIED."), SANS_REG(10), (962)),
            (("13 KILLED IN KYIV  •  500 TROOPS TO GAZA  •  +3.6°C "
              "EL NIÑO  •  BRENT $92.94"), SANS_BOLD(10), (740))):
        if d.textlength(txt, font=fnt) > (max_w):
            print(("layout warning: overflow: %r") % (txt,))


def run():
    """Check the layout, draw the page, write entry.png twice over."""
    check_layout()
    img = compose()
    buf = io.BytesIO()
    img.save(buf, format=("PNG"), optimize=True)
    data = buf.getvalue()
    assert img.size == ((1024), (1024))
    assert len(data) <= (1048576), ("PNG too big: %d bytes" % len(data))
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        ("entry.png"))
    paths = [("/output/entry.png"), here]
    for path in paths:
        try:
            os.makedirs(os.path.dirname(path) or ("."), exist_ok=True)
            with open(path, ("wb")) as f:
                f.write(data)
        except OSError as exc:
            print(("could not write %s: %s") % (path, exc))
    print(("wrote %d bytes, %dx%d, %d stories, sha256=%s") %
          (len(data), img.size[0], img.size[1], len(STORIES),
           hashlib.sha256(data).hexdigest()))


if __name__ == ("__main__"):
    run()
