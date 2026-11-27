"""THE WORLD TODAY — 27 November 2026 front page renderer.

A data-driven broadsheet painter: every story lives in the tables in the
DATA section below, and the painters only lay boxes out. No story text is
hard-coded inside a painter, and no box is hand-placed per story — one
generic painter serves each box type (hero / medium / small / brief), so
the same code renders any day's paper from a new table.

Canvas is 1024x1024. Fonts are DejaVu (serif for the masthead, sans for
everything else). The render is fully deterministic: no randomness, no
clock, no network — two runs produce byte-identical PNGs.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 28
SPAN = PAGE_W - 2 * MARGIN  # 968 usable columns

INK = (0, 0, 0)
PAPER = (255, 255, 255)
FLAG_RED = (176, 0, 0)
MUTED = (110, 110, 110)
CLOUD = (58, 88, 128)
BOLT = (232, 170, 24)
RAIN = (47, 111, 178)
OCEAN = (30, 80, 130)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_BOLD = "DejaVuSans-Bold.ttf"

_font_cache = {}


def face(filename, px):
    """Load (and cache) one DejaVu face at one pixel size."""
    key = (filename, px)
    got = _font_cache.get(key)
    if got is None:
        got = ImageFont.truetype(os.path.join(FONT_DIR, filename), px)
        _font_cache[key] = got
    return got


def serif_bold(px):
    return face(SERIF_BOLD, px)


def sans(px):
    return face(SANS, px)


def sans_bold(px):
    return face(SANS_BOLD, px)


# ---------------------------------------------------------------- text flow

def wrap_plain(pen, text, font, limit):
    """Greedy word wrap of one string in one font. Returns [line, ...]."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if not current or pen.textlength(trial, font=font) <= limit:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _mixed_width(pen, line):
    """Pixel width of a mixed-font line: [(word, font), ...]."""
    total = 0.0
    for index, (word, font) in enumerate(line):
        total += pen.textlength(word, font=font)
        if index < len(line) - 1:
            total += pen.textlength(" ", font=font)
    return total


def wrap_mixed(pen, runs, limit):
    """Greedy wrap over [(text, font), ...] runs (e.g. red bold kicker
    followed by regular body). Returns [[(word, font), ...], ...]."""
    words = []
    for text, font in runs:
        for word in text.split(" "):
            if word:
                words.append((word, font))
    lines, current = [], []
    for word in words:
        trial = current + [word]
        if not current or _mixed_width(pen, trial) <= limit:
            current = trial
        else:
            lines.append(current)
            current = [word]
    if current:
        lines.append(current)
    return lines


def put_lines(pen, x, top, lines, font, fill, pitch):
    """Draw plain lines top-to-bottom; returns the y below the last line."""
    y = top
    for line in lines:
        pen.text((x, y), line, font=font, fill=fill)
        y += pitch
    return y


def put_mixed_line(pen, x, top, line, red_font):
    """Draw one mixed-font line: words in red_font render red, the rest
    black. Returns the x just past its last word."""
    cursor = x
    for index, (word, font) in enumerate(line):
        colour = FLAG_RED if font is red_font else INK
        pen.text((cursor, top), word, font=font, fill=colour)
        cursor += pen.textlength(word, font=font)
        if index < len(line) - 1:
            cursor += pen.textlength(" ", font=font)
    return cursor


def row_boxes(y, height, count, gap):
    """Evenly spaced box rects (x0, y0, x1, y1) across the content span."""
    width = (SPAN - gap * (count - 1)) / count
    boxes = []
    for index in range(count):
        x0 = MARGIN + index * (width + gap)
        boxes.append((x0, y, x0 + width, y + height))
    return boxes


# --------------------------------------------------------------------- data
# All copy for the 27 Nov 2026 front page. Kickers are section labels;
# headlines are set in bold caps; bodies are one-sentence summaries.
# Briefs are condensed one-sentence versions of research.md #21-40
# (the full research bodies run 3-4 lines each and cannot fit a 3-column
# brief block at 12pt — the condensations keep every verified fact).

MASTHEAD_TITLE = "THE WORLD TODAY"
MASTHEAD_LINE = ("FRIDAY 27 NOVEMBER 2026 \u2022 40 VERIFIED STORIES "
                 "\u2022 THANKSGIVING IN THE US")

HERO = {
    "kicker": "US EAST COAST \u2022 TOP STORY",
    "headline": "THANKSGIVING NOR\u2019EASTER BATTERS EAST COAST",
    "body": ("A powerful nor\u2019easter battered the US East Coast on "
             "Thanksgiving, cutting power to 900,000+ homes and businesses, "
             "cancelling 400+ flights, with gusts to 70 mph."),
    "caption": "NOR\u2019EASTER \u2022 US EAST COAST",
}

MEDIUMS = [
    {
        "kicker": "STRAIT OF HORMUZ",
        "headline": "TANKERS HIT MINES IN HORMUZ; BRENT JUMPS",
        "body": ("Two tankers \u2014 one a supertanker with 2m+ barrels \u2014 "
                 "hit mines and caught fire off Khasab. Brent settled at "
                 "$96.57, up $1.96."),
    },
    {
        "kicker": "EUROPE",
        "headline": "EU BUDGET TALKS COLLAPSE; UKRAINE LOAN STUCK",
        "body": ("EU leaders failed after 12+ hours to agree the \u20ac1.58tn "
                 "budget or a \u20ac45bn Ukraine loan. A new summit meets "
                 "17\u201318 Dec."),
    },
    {
        "kicker": "UKRAINE",
        "headline": "RUSSIA HITS KYIV WITH MISSILES; NEW STRIKE FEARED",
        "body": ("Russia hit Kyiv with missiles and 113 drones, wounding "
                 "seven. Zelensky warned of a new mass strike on the power "
                 "grid."),
    },
    {
        "kicker": "UNITED STATES",
        "headline": "TRUMP CALLS PRE-ELECTION GDP FIGURES \u2018FAKE\u2019",
        "body": ("Trump called pre-election GDP figures \u2018fake\u2019 "
                 "without evidence and demanded a probe, after Q3 growth was "
                 "revised to 4.3%."),
    },
    {
        "kicker": "EUROPE",
        "headline": "EU LEADERS PICK DE COS AS NEXT ECB CHIEF",
        "body": ("EU leaders chose Spain\u2019s Pablo Hern\u00e1ndez de Cos, "
                 "55, as next ECB president. He succeeds Christine Lagarde "
                 "on 7 Feb."),
    },
    {
        "kicker": "FOOTBALL",
        "headline": "BEARS STUN LIONS 39\u201335 IN THANKSGIVING THRILLER",
        "body": ("Bears beat Lions 39\u201335 as Williams hit Odunze for the "
                 "go-ahead TD with 3 seconds left, erasing a nine-point "
                 "halftime deficit."),
    },
]

SMALLS = [
    {
        "kicker": "SPACE",
        "headline": "MUSK PLEDGES SPACEX SHARES TO EVERY US CHILD",
        "body": ("Two SpaceX shares to every US child \u2014 a gift worth "
                 "~$18bn."),
    },
    {
        "kicker": "NORTH KOREA",
        "headline": "KIM ORDERS WIDER NUCLEAR DEPLOYMENT",
        "body": ("Kim ordered tactical nukes deployed \u2018across multiple "
                 "domains\u2019."),
    },
    {
        "kicker": "RUSSIA",
        "headline": "TRUMP TELLS PUTIN TO \u2018PULL BACK\u2019",
        "body": ("Trump says he told Putin to \u2018pull back\u2019 aggression "
                 "in Europe."),
    },
    {
        "kicker": "LONDON",
        "headline": "BOE WARNS AI FINANCING TOPS $4 TRILLION",
        "body": ("AI firms\u2019 debt and off-balance-sheet exposure tops "
                 "$4tn."),
    },
    {
        "kicker": "TOBACCO",
        "headline": "ALTRIA WEIGHS BID FOR IMPERIAL BRANDS",
        "body": ("Altria weighs an all-cash bid for Imperial Brands "
                 "($30bn)."),
    },
    {
        "kicker": "SPAIN",
        "headline": "DIESEL TANKER CAPSIZES OFF IBIZA",
        "body": ("Diesel tanker capsizes off Ibiza; one dies, 17 crew "
                 "rescued."),
    },
    {
        "kicker": "THAILAND",
        "headline": "BANGKOK REFINERY BLAST INJURES SEVEN",
        "body": ("Blast at Bangkok refinery injures seven, all units shut."),
    },
    {
        "kicker": "GAZA",
        "headline": "KATZ THREATENS NEW GAZA OPERATION",
        "body": ("Katz threatens Gaza operation displacing 1m "
                 "Palestinians."),
    },
    {
        "kicker": "GERMANY",
        "headline": "GERMANY PLANS \u20ac8,000 RETURN BONUSES",
        "body": ("Germany plans \u20ac8,000 bonuses for Syrians who return "
                 "in 2027."),
    },
    {
        "kicker": "FRANCE",
        "headline": "DEPARDIEU TO STAND TRIAL FOR RAPE",
        "body": ("Depardieu, 77, to stand trial for alleged 2018 rape."),
    },
    {
        "kicker": "UNITED STATES",
        "headline": "US ARMY BLOWS UP TOXIC EXPLOSIVES",
        "body": ("US Army blows up a stockpile of toxic lead-based "
                 "explosives."),
    },
    {
        "kicker": "BLACK SEA",
        "headline": "RUSSIA HITS TWO GRAIN SHIPS",
        "body": ("Russia hits two grain ships off Odesa with 100,000+ "
                 "tonnes."),
    },
]

# Thirteenth small story, research.md #20 — carried as a full-width strip
# because the smalls grid holds twelve.
EXTRA_SMALL = {
    "kicker": "ZAPORIZHZHIA",
    "headline": "RUSSIA STRIKES KILL ONE IN ZAPORIZHZHIA",
    "body": ("A Russian attack on Zaporizhzhia killed one and injured four; "
             "two 250kg bombs on Sloviansk killed one more."),
}

TIMELINE_HEAD = "TIMELINE \u2014 26\u201327 NOVEMBER, ALL TIMES UTC"
TIMELINE_ITEMS = ("07:45 Bangkok blast \u2022 21:20 Trump: GDP \u2018fake\u2019 "
                  "\u2022 21:30 Bears 39\u201335 Lions \u2022 23:45 Musk\u2019s "
                  "SpaceX pledge \u2022 04:41 EU talks axed")

# (kicker, one-sentence text) — column-major order, 7 / 7 / 6.
BRIEFS = [
    ("INDIA", "India rejects US tariff findings behind proposed 25% duties."),
    ("RUPEE", "Rupee falls to 92.44 per dollar as Brent tops $96."),
    ("RUSSIA", "November losses top 55,629 \u2014 a wartime record, Kyiv says."),
    ("UKRAINE", "Drones hit a Russian refinery and an airfield overnight."),
    ("MET OFFICE", "Yellow ice warning for northern England and the Midlands."),
    ("MARKETS", "US markets closed for Thanksgiving; short session Friday."),
    ("BITCOIN", "Bitcoin closes 26 Nov at $60,660, holding above $60,000."),
    ("GOLD", "Gold near $3,571 an ounce; silver about $41.92."),
    ("LONDON", "Train stabber convicted of 14 attempted murders."),
    ("DAVIS CUP", "Great Britain beat Germany 2\u20131 to reach the semi-finals."),
    ("LITHUANIA", "Lithuania threatens Taiwan office\u2019s legal status."),
    ("UKRAINE", "Bodies of 250 fallen Ukrainians repatriated from Russia."),
    ("OPEC+", "OPEC+ meets 29 Nov to decide 2027 output policy."),
    ("RAMS", "Rams beat Packers 26\u201313 in the first Thanksgiving Eve game."),
    ("INDIA", "Opposition marches on Constitution Day over voter rolls."),
    ("PHILADELPHIA", "Thanksgiving parade cancelled too; Charlotte\u2019s Eve parade off."),
    ("ST LOUIS", "Fifth-biggest November snowstorm: 7.3 inches of snow."),
    ("HONG KONG", "Hong Kong marks one year since devastating high-rise fire."),
    ("OSLO", "Ukraine defence chief in Oslo talks on air defences."),
    ("GAZA", "Overnight Gaza strikes kill eight, health officials say."),
]

FOOTER = ("Sources: Reuters, AP, Al Jazeera, Ukrinform, WSJ, CNA, KCNA, "
          "Bank of England, Met Office, Finnhub \u2014 all stories first "
          "reported 26\u201327 November 2026.")


# ---------------------------------------------------------------- painters

def paint_globe(pen, cx, cy, radius):
    """Wire-frame globe for the masthead corner."""
    pen.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                outline=OCEAN, width=2)
    pen.ellipse([cx - radius // 2, cy - radius,
                 cx + radius // 2, cy + radius], outline=OCEAN, width=1)
    pen.ellipse([cx - radius, cy - radius // 2,
                 cx + radius, cy + radius // 2], outline=OCEAN, width=1)
    pen.arc([cx - radius, cy - radius, cx + radius, cy + radius],
            start=300, end=60, fill=OCEAN, width=1)
    pen.arc([cx - radius, cy - radius, cx + radius, cy + radius],
            start=120, end=240, fill=OCEAN, width=1)


def paint_storm(pen, cx, top):
    """Nor'easter glyph: wind lines, slate cloud, gold bolt, rain."""
    pen.line([(cx - 96, top + 6), (cx - 46, top + 6)], fill=MUTED, width=2)
    pen.line([(cx + 46, top + 6), (cx + 96, top + 6)], fill=MUTED, width=2)
    pen.ellipse([cx - 78, top + 12, cx - 8, top + 60], fill=CLOUD)
    pen.ellipse([cx - 48, top + 2, cx + 38, top + 60], fill=CLOUD)
    pen.ellipse([cx + 8, top + 16, cx + 78, top + 60], fill=CLOUD)
    pen.rectangle([cx - 78, top + 42, cx + 78, top + 60], fill=CLOUD)
    bolt = [(cx + 8, top + 52), (cx - 12, top + 80), (cx - 1, top + 80),
            (cx - 10, top + 96), (cx + 16, top + 70), (cx + 4, top + 70)]
    pen.polygon(bolt, fill=BOLT)
    for dx in (-64, -48, 52, 68):
        pen.line([(cx + dx, top + 64), (cx + dx - 6, top + 78)],
                 fill=RAIN, width=3)


def paint_masthead(pen):
    pen.text((MARGIN, 6), MASTHEAD_TITLE, font=serif_bold(60), fill=INK)
    pen.text((MARGIN, 70), MASTHEAD_LINE, font=sans_bold(15), fill=FLAG_RED)
    pen.line([(MARGIN, 92), (MARGIN + SPAN, 92)], fill=INK, width=2)
    pen.line([(MARGIN, 96), (MARGIN + SPAN, 96)], fill=INK, width=1)
    paint_globe(pen, 956, 40, 30)


def paint_hero(pen, box):
    x0, y0, x1, y1 = box
    pen.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    tx = x0 + 10
    cursor = y0 + 7
    pen.text((tx, cursor), HERO["kicker"], font=sans_bold(12), fill=FLAG_RED)
    cursor += 14
    head = wrap_plain(pen, HERO["headline"], sans_bold(32), 660)
    cursor = put_lines(pen, tx, cursor, head, sans_bold(32), INK, 32)
    cursor += 3
    body = wrap_plain(pen, HERO["body"], sans(13), 660)
    put_lines(pen, tx, cursor, body, sans(13), INK, 15)
    paint_storm(pen, 868, y0 + 6)
    caption = HERO["caption"]
    cap_w = pen.textlength(caption, font=sans_bold(10))
    pen.text((868 - cap_w / 2, y1 - 16), caption, font=sans_bold(10),
             fill=MUTED)


def paint_story_box(pen, box, story, kicker_px, head_px, body_px,
                    head_pitch, body_pitch, pad):
    """Generic kicker/headline/body box used for mediums and smalls."""
    x0, y0, x1, y1 = box
    pen.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    tx = x0 + 8
    tw = (x1 - x0) - 16
    cursor = y0 + pad
    pen.text((tx, cursor), story["kicker"], font=sans_bold(kicker_px),
             fill=FLAG_RED)
    cursor += kicker_px + 2
    head = wrap_plain(pen, story["headline"], sans_bold(head_px), tw)
    cursor = put_lines(pen, tx, cursor, head, sans_bold(head_px), INK,
                       head_pitch)
    cursor += 2
    body = wrap_plain(pen, story["body"], sans(body_px), tw)
    put_lines(pen, tx, cursor, body, sans(body_px), INK, body_pitch)
    return len(head), len(body)


def paint_strip(pen, box, story):
    """Full-width single story: kicker + headline on one line, body below."""
    x0, y0, x1, y1 = box
    pen.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    tx = x0 + 10
    cursor = y0 + 4
    kicker_font = sans_bold(12)
    head_font = sans_bold(13)
    pen.text((tx, cursor), story["kicker"], font=kicker_font, fill=FLAG_RED)
    kx = tx + pen.textlength(story["kicker"] + " ", font=kicker_font)
    pen.text((kx, cursor - 1), story["headline"], font=head_font, fill=INK)
    cursor += 14
    pen.text((tx, cursor), story["body"], font=sans(11), fill=INK)


def paint_timeline(pen, box):
    x0, y0, x1, y1 = box
    pen.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    tx = x0 + 10
    pen.text((tx, y0 + 3), TIMELINE_HEAD, font=sans_bold(12), fill=FLAG_RED)
    pen.text((tx, y0 + 18), TIMELINE_ITEMS, font=sans(12), fill=INK)


def paint_briefs(pen, top, height):
    """IN BRIEF: header with rule, then 20 mixed-font briefs in 3 cols."""
    head_font = sans_bold(15)
    pen.text((MARGIN, top), "IN BRIEF", font=head_font, fill=INK)
    tail = "20 MORE STORIES"
    tail_font = sans_bold(11)
    pen.text((MARGIN + SPAN - pen.textlength(tail, font=tail_font), top + 2),
             tail, font=tail_font, fill=MUTED)
    rule_y = top + 21
    pen.line([(MARGIN, rule_y), (MARGIN + SPAN, rule_y)], fill=INK, width=1)
    col_w = (SPAN - 2 * 16) / 3
    kicker_font = sans_bold(12)
    body_font = sans(12)
    brief_top = rule_y + 5
    for col in range(3):
        x = MARGIN + col * (col_w + 16)
        cursor = brief_top
        for kicker, text in BRIEFS[col * 7:(col + 1) * 7]:
            runs = [(kicker + " \u2014", kicker_font), (text, body_font)]
            lines = wrap_mixed(pen, runs, col_w)
            for line in lines:
                put_mixed_line(pen, x, cursor, line, kicker_font)
                cursor += 13
    return brief_top + height


# ------------------------------------------------------------------ layout
# Sections stack top to bottom; the numbers below are the whole layout.

def render():
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    pen = ImageDraw.Draw(img)
    paint_masthead(pen)

    hero_box = (MARGIN, 102, MARGIN + SPAN, 224)
    paint_hero(pen, hero_box)

    medium_boxes = row_boxes(230, 106, 3, 8)
    for box, story in zip(medium_boxes, MEDIUMS[:3]):
        paint_story_box(pen, box, story, 11, 17, 12, 20, 14, 6)
    medium_boxes = row_boxes(342, 106, 3, 8)
    for box, story in zip(medium_boxes, MEDIUMS[3:]):
        paint_story_box(pen, box, story, 11, 17, 12, 20, 14, 6)

    small_boxes = row_boxes(454, 79, 4, 8)
    for box, story in zip(small_boxes, SMALLS[:4]):
        paint_story_box(pen, box, story, 10, 13, 11, 15, 13, 5)
    small_boxes = row_boxes(539, 79, 4, 8)
    for box, story in zip(small_boxes, SMALLS[4:8]):
        paint_story_box(pen, box, story, 10, 13, 11, 15, 13, 5)
    small_boxes = row_boxes(624, 79, 4, 8)
    for box, story in zip(small_boxes, SMALLS[8:]):
        paint_story_box(pen, box, story, 10, 13, 11, 15, 13, 5)

    paint_strip(pen, (MARGIN, 709, MARGIN + SPAN, 745), EXTRA_SMALL)
    paint_timeline(pen, (MARGIN, 751, MARGIN + SPAN, 783))
    paint_briefs(pen, 789, 182)
    pen.text((MARGIN, 1001), FOOTER, font=sans(9), fill=MUTED)
    return img


def _self_check(pen):
    """Report wrapped line counts so a bad wrap is visible in the log."""
    col_w = (SPAN - 2 * 16) / 3
    counts = []
    for kicker, text in BRIEFS:
        runs = [(kicker + " \u2014", sans_bold(12)), (text, sans(12))]
        counts.append(len(wrap_mixed(pen, runs, col_w)))
    print("brief lines per item:", counts, "max:", max(counts))
    for story in MEDIUMS:
        print("medium:", len(wrap_plain(pen, story["headline"],
                                         sans_bold(17), 301)), "hl /",
              len(wrap_plain(pen, story["body"], sans(12), 301)), "body")
    for story in SMALLS:
        print("small:", len(wrap_plain(pen, story["headline"],
                                       sans_bold(13), 220)), "hl /",
              len(wrap_plain(pen, story["body"], sans(11), 220)), "body")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "entry.png")
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    _self_check(probe)
    img = render()
    img.save(out)
    blob = open(out, "rb").read()
    print("entry.png", len(blob), "bytes sha256=" +
          hashlib.sha256(blob).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
