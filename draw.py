#!/usr/bin/env python3
"""Render news-image-20261127 r2 entry.png — fresh rewrite.

Newspaper front page, 1024x1024, 40 verified stories:
1 hero + 6 medium + 12 small grid + 1 wide strip + 20 briefs.
Round 2 delta vs r1: Eagles-Cowboys final, Bills-Chiefs final,
NZ final election count, AFP cyberattack, Kuwait drone strike (r1 miss);
Bears-Lions demoted to brief; dropped Met Office ice warning,
Philadelphia parade, Hong Kong fire anniversary, London train stabber.
Layout geometry measured off the r1 render (box edges probed by pixel scan).
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
INK = (0, 0, 0)
RED = (204, 0, 0)
GREY = (115, 115, 115)
MIDGREY = (90, 90, 90)
BLUE = (30, 80, 130)
CLOUD = (58, 88, 128)
RAIN = (47, 111, 178)
BOLT = (232, 170, 24)

DJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DJB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
LS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
LSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_box(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], outline=INK, width=2)


def kicker_head_body(d, box, kick, head, body, sizes):
    """One boxed story: red kicker, bold headline, regular body.
    box = (x0, y0, x1, y1); sizes = (kick_pt, head_pt, body_pt,
    head_pitch, body_pitch, pad, head_max_lines, body_max_lines)."""
    x0, y0, x1, y1 = box
    kp, hp, bp, hpitch, bpitch, pad, hmax, bmax = sizes
    kf, hf, bf = font(LSB, kp), font(LSB, hp), font(LS, bp)
    tx = x0 + pad
    tw = (x1 - x0) - 2 * pad
    y = y0 + pad - 1
    d.text((tx, y), kick, font=kf, fill=RED)
    y += kp + 4
    hlines = wrap(d, head, hf, tw)
    assert len(hlines) <= hmax, f"headline overflow ({len(hlines)}>{hmax}): {head}"
    for ln in hlines:
        d.text((tx, y), ln, font=hf, fill=INK)
        y += hpitch
    y += 2
    blines = wrap(d, body, bf, tw)
    assert len(blines) <= bmax, f"body overflow ({len(blines)}>{bmax}): {body}"
    for ln in blines:
        d.text((tx, y), ln, font=bf, fill=INK)
        y += bpitch


def draw_globe(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLUE, width=2)
    d.ellipse([cx - 9, cy - r, cx + 9, cy + r], outline=BLUE, width=1)
    d.line([cx - r + 2, cy, cx + r - 2, cy], fill=BLUE, width=1)
    d.arc([cx - r, cy - r // 2, cx + r, cy + r // 2], 0, 360, fill=BLUE, width=1)


def draw_storm(d):
    # Cloud body: flat-bottomed cluster of ellipses, slate blue.
    d.rectangle([815, 150, 945, 180], fill=CLOUD)
    d.ellipse([812, 128, 950, 182], fill=CLOUD)
    d.ellipse([822, 116, 884, 162], fill=CLOUD)
    d.ellipse([878, 110, 942, 158], fill=CLOUD)
    # Lightning bolt, golden yellow, centre-bottom of cloud.
    d.polygon([(886, 172), (906, 172), (896, 190), (910, 190),
               (878, 222), (887, 198), (874, 198)], fill=BOLT)
    # Rain slashes, blue, both sides of the bolt.
    for x0, y0 in [(818, 190), (836, 192), (854, 194),
                   (920, 194), (938, 192), (956, 190)]:
        d.line([x0, y0, x0 - 8, y0 + 16], fill=RAIN, width=3)
    cap = font(DJB, 11)
    txt = "NOR\u2019EASTER \u2022 US EAST COAST"
    d.text((880 - d.textlength(txt, font=cap) / 2, 206), txt,
           font=cap, fill=MIDGREY)


def main():
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    d.text((36, 14), "THE WORLD TODAY", font=font(DJB, 62), fill=INK)
    draw_globe(d, 956, 46, 28)
    d.text((36, 72), "FRIDAY 27 NOVEMBER 2026 \u2022 40 VERIFIED STORIES "
                     "\u2022 THANKSGIVING IN THE US",
           font=font(DJB, 16), fill=RED)
    # Double rule under masthead.
    d.rectangle([28, 92, 996, 93], fill=INK)
    d.rectangle([28, 96, 996, 96], fill=INK)
    d.rectangle([28, 102, 996, 103], fill=INK)

    # ---- Hero ----
    draw_box(d, 28, 102, 996, 224)
    d.text((38, 110), "US EAST COAST \u2022 TOP STORY",
           font=font(DJB, 12), fill=RED)
    hf = font(DJB, 32)
    d.text((38, 126), "THANKSGIVING NOR\u2019EASTER", font=hf, fill=INK)
    d.text((38, 160), "BATTERS EAST COAST", font=hf, fill=INK)
    hero_body = ("A powerful nor'easter battered the US East Coast on "
                 "Thanksgiving, cutting power to 900,000+ homes and "
                 "businesses, cancelling 400+ flights, with gusts to 70 mph.")
    hb = font(DJ, 16)
    hblines = wrap(d, hero_body, hb, 742)
    assert len(hblines) == 2, f"hero body wrapped to {len(hblines)} lines"
    for i, ln in enumerate(hblines):
        d.text((38, 190 + i * 16), ln, font=hb, fill=INK)
    draw_storm(d)

    # ---- Medium grid: 2 rows x 3 cols ----
    med_cols = [(28, 345), (353, 670), (678, 996)]
    med_rows = [(230, 336), (342, 448)]
    mediums = [
        ("STRAIT OF HORMUZ",
         "TANKERS HIT MINES IN HORMUZ; BRENT JUMPS",
         "Two tankers \u2014 one supertanker with 2m+ barrels \u2014 hit mines "
         "and caught fire off Khasab. Brent settled at $96.57, up $1.96."),
        ("EUROPE",
         "EU BUDGET TALKS COLLAPSE; UKRAINE LOAN STUCK",
         "EU leaders failed after 12+ hours to agree the \u20ac1.58tn budget "
         "or a \u20ac45bn Ukraine loan. A new summit meets 17\u201318 Dec."),
        ("UKRAINE",
         "RUSSIA HITS KYIV; NEW MASS STRIKE FEARED",
         "Russia hit Kyiv with missiles and 113 drones, wounding seven. "
         "Zelensky warned of a new mass strike on the power grid."),
        ("UNITED STATES",
         "TRUMP CALLS PRE-ELECTION GDP FIGURES \u2018FAKE\u2019",
         "Trump called pre-election GDP figures \u2018fake\u2019 without "
         "evidence and demanded a probe, after Q3 growth was revised to 4.3%."),
        ("EUROPE",
         "EU LEADERS PICK DE COS AS NEXT ECB CHIEF",
         "EU leaders chose Spain\u2019s Pablo Hern\u00e1ndez de Cos, 55, as "
         "next ECB president. He succeeds Lagarde, who steps down on 7 Feb."),
        ("FOOTBALL",
         "EAGLES STUN COWBOYS 39\u201338 AFTER 21-POINT COMEBACK",
         "Eagles rallied from 31\u201310 down with a 22-point fourth quarter, "
         "sealed by Elliott\u2019s 59-yard field goal with 2 seconds left."),
    ]
    med_sizes = (12, 19, 13, 19, 14, 8, 2, 3)
    for i, (kick, head, body) in enumerate(mediums):
        cx0, cx1 = med_cols[i % 3]
        ry0, ry1 = med_rows[i // 3]
        draw_box(d, cx0, ry0, cx1, ry1)
        kicker_head_body(d, (cx0, ry0, cx1, ry1), kick, head, body, med_sizes)

    # ---- Small grid: 3 rows x 4 cols ----
    sm_cols = [(28, 264), (272, 508), (516, 752), (760, 996)]
    sm_rows = [(454, 533), (539, 618), (624, 703)]
    smalls = [
        ("SPACE", "MUSK PLEDGES SPACEX SHARES TO EVERY US CHILD",
         "Two SpaceX shares to every US child \u2014 a gift worth ~$18bn."),
        ("NORTH KOREA", "KIM ORDERS WIDER NUCLEAR DEPLOYMENT",
         "Kim ordered tactical nukes deployed \u2018across multiple domains\u2019."),
        ("RUSSIA", "TRUMP TELLS PUTIN TO \u2018PULL BACK\u2019",
         "Trump says he told Putin to \u2018pull back\u2019 aggression in Europe."),
        ("LONDON", "BOE WARNS AI FINANCING TOPS $4 TRILLION",
         "AI firms\u2019 debt and off-balance-sheet exposure tops $4tn."),
        ("TOBACCO", "ALTRIA WEIGHS BID FOR IMPERIAL BRANDS",
         "Altria weighs an all-cash bid for Imperial Brands ($30bn)."),
        ("SPAIN", "DIESEL TANKER CAPSIZES OFF IBIZA",
         "Diesel tanker capsizes off Ibiza; one of 17 rescued crew later died."),
        ("THAILAND", "BANGKOK REFINERY BLAST INJURES SEVEN",
         "Blast at Bangkok refinery injures seven, all units shut."),
        ("GAZA", "KATZ THREATENS NEW GAZA OPERATION",
         "Katz threatens Gaza operation displacing 1m Palestinians."),
        ("GERMANY", "GERMANY PLANS \u20ac8,000 RETURN BONUSES",
         "Germany plans \u20ac8,000 bonuses for Syrians who return in 2027."),
        ("FRANCE", "DEPARDIEU TO STAND TRIAL FOR RAPE",
         "Depardieu, 77, to stand trial for alleged 2018 rape."),
        ("KUWAIT", "DRONE STRIKE IN KUWAIT KILLS TWO ITALIANS",
         "Two Italians killed in a Kuwait drone strike; Iran denies blame."),
        ("BLACK SEA", "RUSSIA HITS TWO GRAIN SHIPS",
         "Russia hits two grain ships off Odesa with 100,000+ tonnes."),
    ]
    sm_sizes = (11, 15, 12, 14, 13, 7, 2, 2)
    for i, (kick, head, body) in enumerate(smalls):
        cx0, cx1 = sm_cols[i % 4]
        ry0, ry1 = sm_rows[i // 4]
        draw_box(d, cx0, ry0, cx1, ry1)
        kicker_head_body(d, (cx0, ry0, cx1, ry1), kick, head, body, sm_sizes)

    # ---- Wide strip (13th small) ----
    draw_box(d, 28, 709, 996, 745)
    sf = font(LSB, 14)
    d.text((38, 716), "ZAPORIZHZHIA", font=sf, fill=RED)
    kx = 38 + d.textlength("ZAPORIZHZHIA ", font=sf)
    d.text((kx, 716), "RUSSIA STRIKES KILL ONE IN ZAPORIZHZHIA",
           font=sf, fill=INK)
    d.text((38, 729),
           "A Russian attack on Zaporizhzhia killed one and injured four; "
           "two 250kg bombs on Sloviansk killed one more.",
           font=font(LS, 13), fill=INK)

    # ---- Timeline strip ----
    draw_box(d, 28, 751, 996, 783)
    d.text((38, 757), "TIMELINE \u2014 27 NOVEMBER, ALL TIMES UTC",
           font=font(LSB, 13), fill=INK)
    items = ("01:00 NZ coalition loses majority \u2022 01:07 AFP cyberattack "
             "\u2022 02:23 Eagles 39\u201338 Cowboys \u2022 04:27 Bills 13\u201310 "
             "Chiefs \u2022 04:41 EU talks axed")
    itf = font(LS, 13)
    assert d.textlength(items, font=itf) <= 958, "timeline items too wide"
    d.text((38, 771), items, font=itf, fill=INK)

    # ---- In brief ----
    d.text((36, 790), "IN BRIEF", font=font(DJB, 16), fill=INK)
    more = font(DJB, 12)
    d.text((996 - d.textlength("20 MORE STORIES", font=more), 793),
           "20 MORE STORIES", font=more, fill=GREY)
    d.rectangle([28, 810, 996, 810], fill=INK)

    briefs = [
        [("INDIA", "India rejects US tariff findings behind proposed 25% duties."),
         ("RUPEE", "Rupee falls to 92.44 per dollar as Brent tops $96."),
         ("RUSSIA", "November losses top 55,629 \u2014 a wartime record, Kyiv says."),
         ("UKRAINE", "Drones hit a Russian refinery and an airfield."),
         ("MARKETS", "US markets closed for Thanksgiving; short session Friday."),
         ("BITCOIN", "Bitcoin closes 26 Nov at $60,660, holding above $60,000."),
         ("GOLD", "Gold near $3,571; silver $41.92.")],
        [("DAVIS CUP", "Great Britain beat Germany 2\u20131 to reach the semi-finals."),
         ("LITHUANIA", "Lithuania threatens Taiwan office\u2019s legal status."),
         ("UKRAINE", "Bodies of 250 fallen Ukrainians repatriated from Russia."),
         ("OPEC+", "OPEC+ meets 29 Nov on 2027 output."),
         ("RAMS", "Rams beat Packers 26\u201313 in first Thanksgiving Eve game."),
         ("INDIA", "Opposition marches on Constitution Day over voter rolls."),
         ("ST LOUIS", "Fifth-biggest November snowstorm: 7.3 inches of snow.")],
        [("OSLO", "Ukraine defence chief in Oslo talks on air defences."),
         ("GAZA", "Overnight Gaza strikes kill eight, health officials say."),
         ("BEARS", "Bears beat Lions 39\u201335 as Williams hit Odunze for the "
                   "go-ahead TD with three seconds left."),
         ("BILLS", "Bills edge Chiefs 13\u201310 as Tyler Bass drills a 57-yard "
                   "field goal as time expires."),
         ("NEW ZEALAND", "Final count leaves Luxon\u2019s coalition one seat "
                         "short of a majority."),
         ("AFP", "AFP hit by cyberattack; its Forum content platform is offline.")],
    ]
    brief_cols = [(28, 348), (356, 676), (684, 996)]
    bkf, btf = font(LSB, 12), font(LS, 12)
    for ci, col in enumerate(briefs):
        bx0, bx1 = brief_cols[ci]
        tx = bx0 + 8
        tw = (bx1 - bx0) - 8
        y = 815
        for kick, text in col:
            lead = kick + " \u2014 "
            lead_w = d.textlength(lead, font=bkf)
            words = text.split()
            line1, idx = "", 0
            for idx, w in enumerate(words):
                trial = (line1 + " " + w).strip()
                if d.textlength(trial, font=btf) <= tw - lead_w:
                    line1 = trial
                else:
                    break
            else:
                idx = len(words)
            lines = [line1]
            if idx < len(words):
                lines += wrap(d, " ".join(words[idx:]), btf, tw)
            d.text((tx, y), lead, font=bkf, fill=RED)
            d.text((tx + lead_w, y), lines[0], font=btf, fill=INK)
            y += 12
            for ln in lines[1:]:
                d.text((tx, y), ln, font=btf, fill=INK)
                y += 12
            y += 2  # gap between briefs
        assert y <= 990, f"brief column {ci} overflows (ends y={y})"

    # ---- Footer ----
    foot = ("Sources: Reuters, AP, Al Jazeera, Ukrinform, WSJ, CNA, KCNA, "
            "RNZ, theScore, Bank of England, Finnhub \u2014 all stories first "
            "reported 26\u201327 November 2026.")
    ff = font(LS, 11)
    if d.textlength(foot, font=ff) > 960:
        ff = font(LS, 10)
    d.text((28, 987), foot, font=ff, fill=GREY)

    img.save("entry.png", optimize=True)
    data = open("entry.png", "rb").read()
    print("stories: 1 hero + 6 medium + 13 small + 20 briefs = 40")
    print("sha256:", hashlib.sha256(data).hexdigest())
    print("bytes:", len(data))


if __name__ == "__main__":
    main()
