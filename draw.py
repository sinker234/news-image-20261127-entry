#!/usr/bin/env python3
"""Render news-image-20261127 r3: THE WORLD TODAY, 27 Nov 2026.
Local render only. Pillow + system DejaVu/Liberation fonts.
Deterministic: no timestamps, no randomness. Output: entry.png (1024x1024).
Layout reproduced from the r3 layout spec (measured off r2's entry.png).
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

DEJAVU_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
LIB_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
LIB_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

BLACK = (0, 0, 0)
RED = (204, 0, 0)
NAVY = (58, 88, 128)
GREY = (110, 110, 110)
DARKGREY = (80, 80, 80)
YELLOW = (255, 200, 0)
RAIN = (140, 170, 200)

W, H = 1024, 1024
X0, X1 = 28, 996


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, font, width):
    """Greedy word wrap; returns list of lines, each <= width."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if font.getlength(t) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def wrap_labelled(label, text, fb, fr, width):
    """Wrap 'LABEL text' where the label is bold and the rest regular.
    Returns list of (label_or_None, line_text) with exact mixed widths."""
    words = text.split()
    lines = []
    cur_text = ""
    cur_w = fb.getlength(label)
    first = True
    for wd in words:
        add = fr.getlength((" " if cur_text or first else "") + wd)
        if cur_w + add <= width:
            cur_text = (cur_text + " " + wd).strip()
            cur_w += add
        else:
            lines.append((label if first else None, cur_text))
            first = False
            cur_text, cur_w = wd, fr.getlength(wd)
    lines.append((label if first else None, cur_text))
    return lines


def box(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], outline=BLACK, width=2)


def main():
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    # ---------- masthead ----------
    d.text((X0, 72), "THE WORLD TODAY", font=F(DEJAVU_B, 62),
           fill=BLACK, anchor="ls")
    # globe, top right
    cx, cy, r = 940, 46, 25
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=2)
    d.ellipse([cx - 9, cy - r, cx + 9, cy + r], outline=NAVY, width=1)
    d.ellipse([cx - r, cy - 9, cx + r, cy + 9], outline=NAVY, width=1)
    d.line([(cx - r + 2, cy), (cx + r - 2, cy)], fill=NAVY, width=1)
    d.line([(cx, cy - r), (cx, cy + r)], fill=NAVY, width=1)

    # ---------- red subline + double rule ----------
    d.text((X0, 86), "FRIDAY 27 NOVEMBER 2026 \u2022 40 VERIFIED STORIES "
           "\u2022 THANKSGIVING IN THE US", font=F(LIB_B, 13),
           fill=RED, anchor="ls")
    d.line([(X0, 92), (X1, 92)], fill=BLACK, width=2)
    d.line([(X0, 96), (X1, 96)], fill=BLACK, width=1)

    # ---------- hero ----------
    box(d, X0, 102, X1, 224)
    d.line([(X0, 230), (X1, 230)], fill=BLACK, width=2)
    d.text((38, 119), "US EAST COAST \u2022 TOP STORY", font=F(LIB_B, 11),
           fill=RED, anchor="ls")
    d.text((38, 152), "THANKSGIVING NOR\u2019EASTER", font=F(DEJAVU_B, 38),
           fill=BLACK, anchor="ls")
    d.text((38, 188), "BATTERS EAST COAST", font=F(DEJAVU_B, 38),
           fill=BLACK, anchor="ls")
    hero_body = ("A powerful nor\u2019easter battered the US East Coast on "
                 "Thanksgiving, cutting power to 900,000+ homes and "
                 "businesses, cancelling 400+ flights, with gusts to 70 mph.")
    hb_lines = wrap(hero_body, F(LIB_R, 14), 760)
    assert len(hb_lines) == 2, hb_lines
    for i, ln in enumerate(hb_lines):
        d.text((38, 204 + i * 14), ln, font=F(LIB_R, 14),
               fill=BLACK, anchor="ls")
    # storm cloud (navy blob) + lightning + rain, right side
    d.ellipse([812, 128, 882, 178], fill=NAVY)
    d.ellipse([848, 110, 928, 172], fill=NAVY)
    d.ellipse([892, 130, 952, 180], fill=NAVY)
    d.rectangle([812, 158, 952, 180], fill=NAVY)
    d.polygon([(908, 172), (928, 172), (914, 188), (922, 188), (903, 206),
               (910, 192), (902, 192)], fill=YELLOW)
    for rx in (828, 848, 868):
        d.line([(rx, 186), (rx - 8, 206)], fill=RAIN, width=3)
    cap = "NOR\u2019EASTER \u2022 US EAST COAST"
    cw = F(LIB_B, 10).getlength(cap)
    d.text((881 - cw / 2, 216), cap, font=F(LIB_B, 10),
           fill=GREY, anchor="ls")

    # ---------- mediums: 3 cols x 2 rows ----------
    med_cols = [(28, 345), (353, 670), (678, 996)]
    med_rows = [232, 342]
    mediums = [
        ("STRAIT OF HORMUZ", "TANKERS HIT MINES IN HORMUZ; BRENT JUMPS",
         "Two tankers \u2014 one supertanker with 2m+ barrels \u2014 hit mines "
         "and caught fire off Khasab. Brent settled at $96.57, up $1.96."),
        ("EUROPE", "EU BUDGET TALKS COLLAPSE; UKRAINE LOAN STUCK",
         "EU leaders failed after 12+ hours to agree the \u20ac1.58tn budget "
         "or a \u20ac45bn Ukraine loan. A new summit meets 17\u201318 Dec."),
        ("UKRAINE", "RUSSIA HITS KYIV; NEW MASS STRIKE FEARED",
         "Russia hit Kyiv with missiles and 113 drones, wounding seven. "
         "Zelensky warned of a new mass strike on the power grid."),
        ("UNITED STATES", "TRUMP CALLS PRE-ELECTION GDP FIGURES \u2018FAKE\u2019",
         "Trump called pre-election GDP figures \u2018fake\u2019 without "
         "evidence and demanded a probe, after Q3 growth was revised to 4.3%."),
        ("EUROPE", "EU LEADERS PICK DE COS AS NEXT ECB CHIEF",
         "EU leaders chose Spain\u2019s Pablo Hern\u00e1ndez de Cos, 55, as "
         "next ECB president. He succeeds Lagarde, who steps down on 7 Feb."),
        ("FOOTBALL", "EAGLES STUN COWBOYS 39\u201338 IN COMEBACK",
         "Eagles rallied from 31\u201310 down with a 22-point fourth quarter, "
         "sealed by Elliott\u2019s 59-yard field goal with 2 seconds left."),
    ]
    for idx, (kick, head, body) in enumerate(mediums):
        x0, x1 = med_cols[idx % 3]
        y0 = med_rows[idx // 3]
        box(d, x0, y0, x1, y0 + 104)
        tx = x0 + 10
        d.text((tx, y0 + 15), kick, font=F(LIB_B, 11), fill=RED, anchor="ls")
        hl = wrap(head, F(LIB_B, 19), x1 - x0 - 20)
        assert len(hl) == 2, (head, hl)
        for i, ln in enumerate(hl):
            d.text((tx, y0 + 37 + i * 19), ln, font=F(LIB_B, 19),
                   fill=BLACK, anchor="ls")
        bl = wrap(body, F(LIB_R, 13), x1 - x0 - 20)
        assert len(bl) == 3, (body, bl)
        for i, ln in enumerate(bl):
            d.text((tx, y0 + 71 + i * 14), ln, font=F(LIB_R, 13),
                   fill=BLACK, anchor="ls")

    # ---------- smalls: 4 cols x 3 rows ----------
    sm_cols = [(28, 264), (272, 508), (516, 752), (760, 996)]
    sm_rows = [454, 539, 624]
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
        ("SAUDI ARABIA", "HOUTHI STRIKE ON SAUDI REFINERY KILLS ONE",
         "Houthi strike on Saudi Arabia\u2019s Jazan refinery kills one "
         "worker, sparks a fire."),
        ("TECH", "NVIDIA HALTS AI SERVER SHIPMENTS TO SE ASIA",
         "Nvidia told Dell, Supermicro to halt AI server shipments to SE Asia."),
        ("GAZA", "KATZ THREATENS NEW GAZA OPERATION",
         "Katz threatens Gaza operation displacing 1m Palestinians."),
        ("NIGER", "NIGER ATTACK KILLS 13 SOLDIERS",
         "13 Niger soldiers killed, 20 wounded in an attack at Sanam near Mali."),
        ("ESTONIA", "NATO JETS SCRAMBLED IN ESTONIA",
         "NATO jets scrambled from \u00c4mari as drones prompted a border "
         "air alert."),
        ("KUWAIT", "DRONE STRIKE IN KUWAIT KILLS TWO ITALIANS",
         "Two Italians killed in a Kuwait drone strike; Iran denies it, "
         "offers a probe."),
        ("ST PETERSBURG", "UKRAINE DRONES HIT ST PETERSBURG",
         "Ukrainian drones hit St Petersburg; Pulkovo shut, 26+ flights "
         "delayed."),
    ]
    for idx, (kick, head, body) in enumerate(smalls):
        x0, x1 = sm_cols[idx % 4]
        y0 = sm_rows[idx // 4]
        box(d, x0, y0, x1, y0 + 79)
        tx = x0 + 8
        d.text((tx, y0 + 16), kick, font=F(LIB_B, 10), fill=RED, anchor="ls")
        hl = wrap(head, F(LIB_B, 15), x1 - x0 - 16)
        assert len(hl) <= 2, (head, hl)
        for i, ln in enumerate(hl):
            d.text((tx, y0 + 34 + i * 14), ln, font=F(LIB_B, 15),
                   fill=BLACK, anchor="ls")
        bl = wrap(body, F(LIB_R, 12), x1 - x0 - 16)
        assert len(bl) == 2, (body, bl)
        for i, ln in enumerate(bl):
            d.text((tx, y0 + 60 + i * 13), ln, font=F(LIB_R, 12),
                   fill=BLACK, anchor="ls")

    # ---------- wide strip (13th small) ----------
    box(d, X0, 709, X1, 745)
    sx = X0 + 10
    strip_head = "ZAPORIZHZHIA "
    strip_mid = "RUSSIA STRIKES KILL ONE IN ZAPORIZHZHIA "
    strip_body = ("Zaporizhzhia attack killed one, injured four; two 250kg "
                  "bombs on Sloviansk killed one more.")
    sw = (F(LIB_B, 13).getlength(strip_head)
          + F(LIB_B, 13).getlength(strip_mid)
          + F(LIB_R, 13).getlength(strip_body))
    assert sw <= X1 - X0 - 20, sw
    d.text((sx, 732), strip_head, font=F(LIB_B, 13), fill=RED, anchor="ls")
    sx += F(LIB_B, 13).getlength(strip_head)
    d.text((sx, 732), strip_mid, font=F(LIB_B, 13), fill=BLACK, anchor="ls")
    sx += F(LIB_B, 13).getlength(strip_mid)
    d.text((sx, 732), strip_body, font=F(LIB_R, 13), fill=BLACK, anchor="ls")

    # ---------- timeline strip ----------
    box(d, X0, 751, X1, 783)
    d.text((38, 764), "TIMELINE \u2014 27 NOVEMBER, ALL TIMES UTC",
           font=F(LIB_B, 11), fill=BLACK, anchor="ls")
    tl = ("04:06 Niger attack reported \u2022 04:40 Estonia air alert "
          "\u2022 04:44 Seoul repatriates 6 N. Koreans \u2022 07:19 Erdogan "
          "signs pact \u2022 07:51 Marseille violence condemned")
    assert F(LIB_R, 11).getlength(tl) <= X1 - X0 - 20, \
        F(LIB_R, 11).getlength(tl)
    d.text((38, 778), tl, font=F(LIB_R, 11), fill=BLACK, anchor="ls")

    # ---------- briefs header ----------
    d.line([(X0, 810), (X1, 810)], fill=BLACK, width=1)
    d.text((X0, 827), "IN BRIEF", font=F(LIB_B, 16), fill=BLACK, anchor="ls")
    d.text((X1, 827), "20 MORE STORIES", font=F(LIB_R, 11), fill=GREY,
           anchor="rs")

    # ---------- briefs: 3 cols, 7/7/6 ----------
    br_cols = [(28, 341), (345, 678), (683, 996)]
    briefs = [
        [("INDIA \u2014 ", "India rejects US tariff findings behind proposed "
          "25% duties."),
         ("RUPEE \u2014 ", "Rupee falls to 92.44 per dollar as Brent tops $96."),
         ("RUSSIA \u2014 ", "November losses top 55,629 \u2014 a wartime "
          "record, Kyiv says."),
         ("UKRAINE \u2014 ", "Drones hit a Russian refinery and an airfield."),
         ("TOKYO \u2014 ", "Tokyo core inflation hits a 16-month high, "
          "strengthening the case for a BOJ rate rise next month."),
         ("BITCOIN \u2014 ", "Bitcoin closes 26 Nov at $60,660, holding "
          "above $60,000."),
         ("GOLD \u2014 ", "Gold near $3,571; silver $41.92.")],
        [("ANKARA \u2014 ", "Erdogan completes Turkey\u2019s ratification of "
          "the Mecca defence pact with Pakistan and Saudi Arabia."),
         ("CHINA \u2014 ", "China stages weeks-long amphibious landing "
          "drills off Fujian, testing a floating bridge of linked vessels."),
         ("CANBERRA \u2014 ", "Australia sanctions two men over Iran-linked "
          "arson attacks in Sydney and Melbourne."),
         ("OPEC+ \u2014 ", "OPEC+ meets 29 Nov on 2027 output."),
         ("RAMS \u2014 ", "Rams beat Packers 26\u201313 in Thanksgiving Eve game."),
         ("BELGRADE \u2014 ", "Serbia\u2019s student movement yet to name a PM."),
         ("MARSEILLE \u2014 ", "French and Bulgarian leaders condemn fan "
          "violence in Marseille; 11 injured in clashes.")],
        [("SEOUL \u2014 ", "South Korea repatriates six North Koreans rescued "
          "from a drifting boat; a seventh chose to remain."),
         ("GAZA \u2014 ", "Overnight Gaza strikes kill eight, health "
          "officials say."),
         ("BEARS \u2014 ", "Bears beat Lions 39\u201335 as Williams hit Odunze "
          "for the go-ahead TD with three seconds left."),
         ("BILLS \u2014 ", "Bills edge Chiefs 13\u201310 as Tyler Bass drills "
          "a 57-yard field goal as time expires."),
         ("NEW ZEALAND \u2014 ", "Final count leaves Luxon\u2019s coalition one "
          "seat short of a majority."),
         ("AFP \u2014 ", "AFP hit by cyberattack; its Forum content platform "
          "is offline.")],
    ]
    for ci, col in enumerate(briefs):
        x0, x1 = br_cols[ci]
        y = 852  # first baseline
        for label, text in col:
            lines = wrap_labelled(label, text, F(LIB_B, 11), F(LIB_R, 11),
                                  x1 - x0)
            assert len(lines) <= 2, (label, text, lines)
            for lab, ln in lines:
                if lab:
                    d.text((x0, y), lab, font=F(LIB_B, 11), fill=RED,
                           anchor="ls")
                    lx = x0 + F(LIB_B, 11).getlength(lab)
                else:
                    lx = x0
                d.text((lx, y), ln, font=F(LIB_R, 11), fill=BLACK,
                       anchor="ls")
                y += 12
            y += 2  # gap between briefs
        # y overshoots by one line-step + one gap after the last brief;
        # the last real baseline is y-14, descenders end ~3px below it.
        assert y - 14 <= 988, (ci, y)

    # ---------- footer ----------
    footer = ("Sources: Reuters, AP, Al Jazeera, Ukrinform, WSJ, CNA, KCNA, "
              "RNZ, theScore, Bank of England, Finnhub, ERR, Kyiv Post, CNN, "
              "Financial Times, Gulf News \u2014 all stories first reported "
              "26\u201327 November 2026.")
    assert F(LIB_R, 10).getlength(footer) <= X1 - X0, \
        F(LIB_R, 10).getlength(footer)
    d.text((X0, 1006), footer, font=F(LIB_R, 10), fill=DARKGREY, anchor="ls")

    img.save(OUT)
    print("saved", OUT, img.size)


if __name__ == "__main__":
    main()
