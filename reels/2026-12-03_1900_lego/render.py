"""De Zolderkamer – Reel: LEGO (bijna failliet → grootste speelgoedmaker). Gebruik: python3 render.py all"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BRICK = (214, 40, 40)
BRICK_D = (160, 26, 26)
BRICK_L = (236, 84, 74)

SENT = [
    (0.00, 2.78, "LEGO stond ooit op de rand van faillissement."),
    (3.50, 6.30, "Begin jaren 2000 wil LEGO alles tegelijk."),
    (6.76, 9.22, "Pretparken. Videogames. Kleding."),
    (9.74, 12.12, "Sommige sets worden zelfs met verlies verkocht."),
    (12.61, 15.10, "De onderdelen kosten meer dan de doos opbrengt."),
    (15.69, 19.28, "In 2003 verliest LEGO zo'n $300 miljoen."),
    (19.73, 20.24, "De schuld:"),
    (20.63, 22.09, "ongeveer $800 miljoen."),
    (22.75, 24.17, "Dan komt er een nieuwe baas."),
    (24.55, 25.91, "Jørgen Vig Knudstorp,"),
    (26.30, 27.28, "een oud-consultant."),
    (27.85, 28.99, "En hij snijdt."),
    (29.49, 31.94, "Bijna de helft van de banen in Billund verdwijnt."),
    (32.45, 34.83, "De productie gaat deels naar Tsjechië en Mexico."),
    (35.33, 36.89, "Zelfs Legoland wordt verkocht."),
    (37.21, 39.49, "In 2005, om de schulden af te lossen."),
    (40.07, 41.08, "Terug naar de basis:"),
    (41.41, 42.00, "de steen."),
    (42.50, 44.54, "Datzelfde jaar maakt LEGO weer winst."),
    (45.03, 48.74, "In 2014 verkoopt LEGO voor het eerst meer dan Mattel,"),
    (48.99, 50.15, "het bedrijf achter Barbie."),
    (50.61, 52.13, "En in 2025:"),
    (52.48, 55.38, "ruim 83 miljard Deense kronen omzet."),
    (55.78, 57.77, "Dat is meer dan €11 miljard."),
    (58.39, 59.57, "Maar dan de twist."),
    (60.03, 60.82, "Die pretparken?"),
    (61.35, 66.07, "In 2019 koopt de familie achter LEGO ze terug. Samen met investeerders."),
    (66.54, 67.87, "Was verkopen dus een fout?"),
    (68.28, 69.36, "Of juist de redding?"),
]
STARTS = [0, 3.1, 9.5, 15.4, 22.4, 27.55, 35.1, 39.8, 44.8, 50.4, 58.1, 66.3]
CHAPTERS = ["Chaos", "Crisis", "Redding", "Comeback", "Twist"]
SCENE_CH = [0, 0, 0, 1, 2, 2, 2, 3, 3, 3, 4, 4]
SCENES = [
    dict(label="BIJNA FAILLIET", title="LEGO ging bijna kopje onder", src="Wharton; IMD (case study)"),
    dict(label="01 · DE CHAOS", title="Alles tegelijk willen", src="IMD; Wharton"),
    dict(label="01 · DE CHAOS", title="Verlies op elke doos", src="Entrepreneur (2013)"),
    dict(label="02 · DE CRISIS", title="2003: het dieptepunt", src="Wharton; IMD"),
    dict(label="03 · DE REDDING", title="Een nieuwe baas", src="Irish Times; IMD"),
    dict(label="03 · DE REDDING", title="Hij snijdt", src="The Irish Times"),
    dict(label="03 · DE REDDING", title="Legoland verkocht", src="NZ Herald / Reuters (2005)"),
    dict(label="04 · DE COMEBACK", title="Terug naar de steen", src="The Irish Times"),
    dict(label="04 · DE COMEBACK", title="Groter dan Barbie", src="Money; Fortune (sept. 2014)"),
    dict(label="04 · DE COMEBACK", title="Record na record", src="LEGO Group jaarcijfers 2025"),
    dict(label="05 · DE TWIST", title="Die pretparken?", src="Fortune, juni 2019", dark=True),
    dict(label="JOUW OORDEEL", title="Fout of redding?", src=""),
]
BOARD = [
    "HOOK — Grote rode bouwsteen met barst die openscheurt; stempel 'BIJNA FAILLIET' slaat neer.",
    "CHAOS — Bouwsteen in het midden; drie kaarten ploppen op: pretpark (achtbaan), videogame (controller), kleding (T-shirt).",
    "VERLIES — Weegschaal: links 'onderdelen' zakt, rechts 'prijs van de doos' stijgt.",
    "CRISIS — Rode tellers: −$300 mln verlies (2003) en $800 mln schuld; dalende pijl.",
    "NIEUWE BAAS — Silhouet met naamkaart 'Jørgen Vig Knudstorp · CEO vanaf 2004'.",
    "SNIJDEN — Schaar knipt balk 'banen Billund' doormidden (−bijna 50%); pijlen naar Tsjechië en Mexico.",
    "LEGOLAND — Pretpark-poort met stempel 'VERKOCHT 2005'.",
    "STEEN — Bouwsteen stuitert terug; groene badge '2005: weer winst'.",
    "MATTEL — Staafgrafiek 1e helft 2014: LEGO ≈ $2,03 mld vs Mattel ≈ $2,0 mld.",
    "RECORD — Teller naar 83,5 mld DKK, onderregel '≈ €11 mld'.",
    "TWIST — Rode flits, donker; poort met stempel 'TERUG IN DE FAMILIE 2019' + investeerders.",
    "AFSLUITING — Kaarten FOUT vs REDDING + 'Wat vind jij?'.",
]


# ---------------------------------------------------------------- illustraties
def brick(w=520, h=300, col=BRICK, crack=0.0, cols=4):
    """Generieke bouwsteen (eigen tekening, geen logo)."""
    im = Image.new("RGBA", (w + 40, h + 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dk = mix(col, (0, 0, 0), 0.28)
    lt = mix(col, (255, 255, 255), 0.25)
    top = 110
    d.rounded_rectangle((20, top + 16, 20 + w, top + h + 16), 18, fill=dk)
    d.rounded_rectangle((20, top, 20 + w, top + h), 18, fill=col)
    sw = w / cols
    for k in range(cols):
        cx = 20 + sw * k + sw / 2
        r = sw * 0.32
        d.rectangle((cx - r, top - 50, cx + r, top + 4), fill=dk)
        d.ellipse((cx - r, top - 50 - r * 0.35, cx + r, top - 50 + r * 0.35), fill=lt)
        d.ellipse((cx - r, top - r * 0.35, cx + r, top + r * 0.35), fill=dk)
        d.rectangle((cx - r, top - 50, cx + r, top), fill=col)
        d.ellipse((cx - r, top - 50 - r * 0.35, cx + r, top - 50 + r * 0.35), fill=lt)
    if crack > 0:
        pts = [(20 + w * 0.48, top - 20), (20 + w * 0.55, top + h * 0.3), (20 + w * 0.44, top + h * 0.55),
               (20 + w * 0.56, top + h * 0.8), (20 + w * 0.5, top + h + 16)]
        n = max(2, int(len(pts) * crack + 1))
        d.line(pts[:n], fill=INK, width=12, joint="curve")
    return im


def icon_card(kind, label, col):
    card, pad = shadow_card(250, 270, 26, WHITE, shadow=12)
    d = ImageDraw.Draw(card)
    cx, cy = pad + 125, pad + 110
    if kind == "park":
        d.arc((cx - 90, cy - 70, cx + 90, cy + 110), 180, 360, fill=col, width=14)
        for x in (-70, -20, 30, 80):
            d.line([(cx + x - 5, cy - 30 + abs(x) * 0.5), (cx + x - 5, cy + 70)], fill=col, width=8)
        d.line([(cx - 100, cy + 70), (cx + 100, cy + 70)], fill=INK, width=8)
    elif kind == "game":
        d.rounded_rectangle((cx - 95, cy - 45, cx + 95, cy + 45), 40, fill=col)
        d.rectangle((cx - 60, cy - 8, cx - 20, cy + 8), fill=WHITE)
        d.rectangle((cx - 48, cy - 20, cx - 32, cy + 20), fill=WHITE)
        d.ellipse((cx + 30, cy - 18, cx + 48, cy), fill=WHITE)
        d.ellipse((cx + 52, cy, cx + 70, cy + 18), fill=WHITE)
    elif kind == "shirt":
        d.polygon([(cx - 40, cy - 70), (cx + 40, cy - 70), (cx + 100, cy - 30), (cx + 70, cy + 5), (cx + 50, cy - 10),
                   (cx + 50, cy + 80), (cx - 50, cy + 80), (cx - 50, cy - 10), (cx - 70, cy + 5), (cx - 100, cy - 30)],
                  fill=col)
    draw_text(d, (pad + 125, pad + 230), label, font(XB, 32), INK, "mm")
    return card


def ill_hook(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    cr = prog(t, t0 + 0.6, 1.2)
    b = brick(560, 300, crack=cr)
    shake = 6 * math.sin(t * 50) * (1 - prog(t, t0 + 0.6, 1.5)) if cr > 0 else 0
    im.alpha_composite(b, (int(180 + shake), 120))
    st = R.T(1.6)
    if t >= st:
        s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("BIJNA FAILLIET", size=70), 480, 620, s * 0.9, -8)
    return im


def ill_chaos(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    b = brick(300, 170)
    im.alpha_composite(b, (int(480 - b.width / 2), 240))
    items = [("park", "Pretparken", (40, 140, 200), R.T(6.76), (170, 120)),
             ("game", "Videogames", (120, 70, 180), R.T(7.6), (790, 120)),
             ("shirt", "Kleding", (230, 150, 30), R.T(8.4), (480, 600))]
    for kind, lab, col, ts, (x, y) in items:
        q = back_out(prog(t, ts, 0.45))
        if q > 0.05:
            paste_layer(im, icon_card(kind, lab, col), x, y, q * 0.95, 4 * math.sin(t * 2 + x))
    return im


def ill_scale(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tilt = ease_in_out(prog(t, R.T(12.61), 1.0)) * 14
    cx, cy = 480, 300
    d.polygon([(cx, cy), (cx - 70, 640), (cx + 70, 640)], fill=INK)
    a = math.radians(tilt)
    lx, ly = cx - 330 * math.cos(a), cy + 330 * math.sin(a)
    rx, ry = cx + 330 * math.cos(a), cy - 330 * math.sin(a)
    d.line([(lx, ly), (rx, ry)], fill=INK, width=14)
    for (x, y, lab, col) in ((lx, ly, "ONDERDELEN", BRICK), (rx, ry, "PRIJS DOOS", GRN)):
        d.line([(x, y), (x, y + 90)], fill=INK, width=6)
        rrect(d, (x - 120, y + 90, x + 120, y + 120), 12, fill=INK)
        if lab == "ONDERDELEN":
            for k in range(3):
                for j in range(2 - k // 2):
                    rrect(d, (x - 100 + k * 66, y + 40 - j * 40, x - 44 + k * 66, y + 88 - j * 40), 6, fill=col)
        else:
            rrect(d, (x - 60, y + 20, x + 60, y + 88), 10, fill=col)
            draw_text(d, (x, y + 54), "€", font(BLACK, 46), WHITE, "mm")
        draw_text(d, (x, y + 160), lab, font(BLACK, 36), INK, "mm")
    pill(d, 480, 710, "VERLIES PER DOOS", back_out(prog(t, R.T(13.6), 0.4)), fill=RED, size=40)
    return im


def ill_crisis(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = ease_out(prog(t, R.T(16.4), 1.6))
    draw_text(d, (480, 90), f"−${int(300 * p)} mln", font(BLACK, 140), RED, "mm")
    draw_text(d, (480, 200), "VERLIES IN 2003", font(XB, 40), INK, "mm")
    q = ease_out(prog(t, R.T(20.63), 1.2))
    if q > 0:
        draw_text(d, (480, 360), f"${int(800 * q)} mln", font(BLACK, 120), INK, "mm")
        draw_text(d, (480, 460), "SCHULD", font(XB, 40), INK, "mm")
    # dalende lijn
    pts = [(120, 560), (300, 590), (480, 640), (660, 700), (840, 740)]
    n = 1 + int(4 * ease_out(prog(t, t0 + 0.2, 2.0)))
    if n >= 2:
        d.line(pts[:n], fill=RED, width=10, joint="curve")
    return im


def ill_boss(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = back_out(prog(t, t0 + 0.1, 0.5))
    if q > 0.05:
        s = q
        cx, cy = 480, 380
        d.ellipse((cx - 90 * s, cy - 300 * s, cx + 90 * s, cy - 120 * s), fill=INK)
        d.pieslice((cx - 200 * s, cy - 100 * s, cx + 200 * s, cy + 300 * s), 180, 360, fill=INK)
        d.polygon([(cx, cy - 95 * s), (cx - 22 * s, cy - 60 * s), (cx, cy + 60 * s), (cx + 22 * s, cy - 60 * s)], fill=RED)
    p = back_out(prog(t, R.T(24.55), 0.45))
    if p > 0.05:
        w = 760 * min(p, 1)
        rrect(d, (480 - w / 2, 470, 480 + w / 2, 640), 26, fill=WHITE)
        if p > 0.8:
            draw_text(d, (480, 530), "Jørgen Vig Knudstorp", font(BLACK, 54), INK, "mm")
            draw_text(d, (480, 595), "CEO vanaf 2004 · oud-consultant", font(SEMI, 32), GREY, "mm")
    return im


def ill_cut(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_text(d, (100, 40), "BANEN IN BILLUND", font(XB, 36), INK)
    cut = ease_in_out(prog(t, R.T(29.8), 1.2))
    rrect(d, (100, 100, 860, 190), 20, fill=(150, 180, 210))
    if cut > 0:
        x = 100 + 760 * (1 - 0.48 * cut)
        rrect(d, (x, 100, 860, 190), 20, fill=RED)
        draw_text(d, (860, 230), "−bijna 50%", font(BLACK, 44), RED, "rm")
        # schaar
        sx = x
        d.ellipse((sx - 40, 40, sx, 80), outline=INK, width=8)
        d.ellipse((sx - 40, 210, sx, 250), outline=INK, width=8)
        d.line([(sx - 10, 70), (sx + 60, 150)], fill=INK, width=10)
        d.line([(sx - 10, 220), (sx + 60, 140)], fill=INK, width=10)
    # productie verhuist
    p = ease_out(prog(t, R.T(32.45), 1.0))
    if p > 0:
        bx, by = 200, 520
        d.ellipse((bx - 22, by - 22, bx + 22, by + 22), fill=INK)
        draw_text(d, (bx, by + 60), "Billund", font(XB, 34), INK, "mm")
        for (tx, ty, lab) in ((640, 380, "Tsjechië"), (640, 640, "Mexico")):
            ex, ey = lerp(bx, tx, p), lerp(by, ty, p)
            d.line([(bx + 30, by), (ex - 30, ey)], fill=GREY, width=8)
            if p > 0.95:
                d.polygon([(tx - 30, ty - 16), (tx - 30, ty + 16), (tx - 4, ty)], fill=GREY)
                d.ellipse((tx - 4, ty - 22, tx + 40, ty + 22), fill=RED)
                draw_text(d, (tx + 60, ty), lab, font(XB, 38), INK, "lm")
    return im


def park_gate(col=(40, 140, 200)):
    im = Image.new("RGBA", (700, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((60, 120, 130, 500), fill=col)
    d.rectangle((570, 120, 640, 500), fill=col)
    d.rounded_rectangle((30, 80, 670, 200), 30, fill=YEL)
    draw_text(d, (350, 140), "PRETPARK", font(BLACK, 66), INK, "mm")
    d.arc((140, 220, 560, 640), 180, 360, fill=BRICK, width=18)
    for x in (180, 260, 340, 420, 500):
        d.line([(x, 330), (x, 500)], fill=(170, 160, 150), width=8)
    for k, x in enumerate((30, 150, 270, 390, 510, 630)):
        d.polygon([(x, 80), (x + 40, 20), (x + 80, 80)], fill=[BRICK, GRN, BLUE][k % 3])
    return im


def ill_park(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    q = back_out(prog(t, t0 + 0.1, 0.5))
    paste_layer(im, park_gate(), 480, 330, 0.95 * q)
    st = R.T(37.21)
    if t >= st:
        s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("VERKOCHT · 2005", size=66), 480, 640, s * 0.9, -7)
    return im


def ill_back(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = prog(t, R.T(41.41), 0.9)
    bounce = abs(math.sin(p * math.pi * 2)) * (1 - p) * 120 if p < 1 else 0
    b = brick(560, 300)
    im.alpha_composite(b, (180, int(100 - bounce)))
    pill(d, 480, 640, "2005: WEER WINST", back_out(prog(t, R.T(42.5), 0.4)), fill=GRN, size=46)
    return im


def ill_mattel(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_text(d, (480, 20), "OMZET, 1e HELFT 2014", font(XB, 36), GREY, "mm")
    base = 620
    for k, (lab, v, col, ts) in enumerate([("LEGO", 2.03, BRICK, R.T(45.4)), ("MATTEL", 2.00, (226, 120, 180), R.T(46.6))]):
        p = ease_out(prog(t, ts, 1.0))
        hh = 440 * v / 2.03 * p
        x = 180 + k * 360
        rrect(d, (x, base - hh, x + 240, base), 20, fill=col)
        if p > 0:
            draw_text(d, (x + 120, base - hh - 50), f"${v * p:.2f} mld".replace(".", ","), font(BLACK, 58), INK, "mm")
        draw_text(d, (x + 120, base + 44), lab, font(BLACK, 40), INK, "mm")
    d.line([(120, base), (840, base)], fill=INK, width=6)
    return im


def ill_record(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = ease_in_out(prog(t, R.T(52.48), 2.2))
    draw_text(d, (480, 120), f"{83.5 * p:.1f}".replace(".", ","), font(BLACK, 200), INK, "mm")
    draw_text(d, (480, 260), "MILJARD DEENSE KRONEN", font(XB, 42), INK, "mm")
    draw_text(d, (480, 310), "omzet 2025", font(SEMI, 32), GREY, "mm")
    pill(d, 480, 420, "≈ €11 MILJARD", back_out(prog(t, R.T(55.78), 0.4)), fill=YEL, fg=INK, size=52, h=100)
    # stapel steentjes groeit
    n = int(10 * p)
    for k in range(n):
        x = 150 + (k % 5) * 135
        y = 640 - (k // 5) * 70
        rrect(ImageDraw.Draw(im), (x, y, x + 120, y + 60), 10, fill=[BRICK, YEL, BLUE, GRN, BRICK_L][k % 5])
    return im


def ill_twist(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = back_out(prog(t, t0 + 0.15, 0.5))
    paste_layer(im, park_gate(), 480, 300, 0.85 * q)
    st = R.T(61.6)
    if t >= st:
        s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("TERUG · 2019", col=GRN, size=66), 480, 560, s * 0.9, -6)
    p = ease_out(prog(t, R.T(64.5), 0.5))
    if p > 0:
        draw_text(d, (480, 700), "familie (KIRKBI) + investeerders", font(XB, 36), mix(DARK_BG, WHITE, p), "mm")
    return im


def ill_vote(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p1 = back_out(prog(t, R.T(66.54), 0.45))
    p2 = back_out(prog(t, R.T(68.28), 0.45))
    if p1 > 0:
        rrect(d, (60, 120 + 80 * (1 - p1), 450, 560), 40, fill=RED)
        draw_text(d, (255, 290), "FOUT", font(BLACK, 96), WHITE, "mm")
        draw_text(d, (255, 400), "de parken", font(XB, 36), WHITE, "mm")
        draw_text(d, (255, 445), "nooit verkopen", font(XB, 36), WHITE, "mm")
    if p2 > 0:
        rrect(d, (510, 120 + 80 * (1 - p2), 900, 560), 40, fill=GRN)
        draw_text(d, (705, 290), "REDDING", font(BLACK, 72), WHITE, "mm")
        draw_text(d, (705, 400), "zonder verkoop", font(XB, 36), WHITE, "mm")
        draw_text(d, (705, 445), "geen LEGO", font(XB, 36), WHITE, "mm")
    if p1 > 0 and p2 > 0:
        r = 60 * p2
        d.ellipse((480 - r, 340 - r, 480 + r, 340 + r), fill=INK)
        draw_text(d, (480, 340), "OF", font(BLACK, int(44 * max(p2, 0.1))), WHITE, "mm")
    q = ease_out(prog(t, R.T(68.9), 0.4))
    if q > 0:
        draw_text(d, (480, 660), "Wat vind jij? Zeg het in de reacties.", font(XB, 40), mix(BG, INK, q), "mm")
    return im


ILL = [ill_hook, ill_chaos, ill_scale, ill_crisis, ill_boss, ill_cut, ill_park, ill_back, ill_mattel, ill_record,
       ill_twist, ill_vote]


def stage(R, i, t, t0):
    lay = ILL[i](R, t0, t)
    q = ease_out(prog(t, t0, 0.35))
    return [(lay, 540, STAGE_Y + 75 + (1 - q) * 40, 1.0, 0)]


def cover(R):
    img = R.cover_base("BIJNA FAILLIET", ["LEGO ging", "bijna kopje", "onder."], "En kwam terug als nummer 1")
    paste_layer(img, brick(560, 300, crack=1.0), 540, 1130, 1.0, -4)
    paste_layer(img, stamp("BIJNA FAILLIET", size=70), 560, 1420, 0.9, -8)
    return img


SFX = [("thud", 1.6, 0.7), ("pop", 6.76, 0.3, 660), ("pop", 7.6, 0.3, 780), ("pop", 8.4, 0.3, 900),
       ("thud", 13.6, 0.4), ("thud", 29.8, 0.5), ("thud", 37.21, 0.8), ("pop", 42.5, 0.3, 990),
       ("pop", 55.78, 0.3, 880), ("scene", 10, 0.8), ("thud", 61.6, 0.7), ("pop", 66.54, 0.3, 740),
       ("pop", 68.28, 0.3, 520)]

R = Reel(HERE, "LEGO", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=69.36, sfx_cues=SFX,
         board=BOARD, twist_scene=10, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
