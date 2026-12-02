"""De Zolderkamer – Reel: Stëlz (€50.000 spaargeld → Heineken stapt in). Gebruik: python3 render.py all"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CAN_COLS = [(250, 170, 190), (150, 205, 235), (255, 210, 120), (170, 225, 170), (215, 180, 240)]
HEIN = (20, 120, 60)

SENT = [
    (0.00, 3.63, "Twee vrienden staken hun spaargeld in honderdduizend blikjes."),
    (4.10, 5.81, "En toen ging alles dicht."),
    (6.49, 8.11, "Dit is het verhaal van Stëlz."),
    (9.04, 10.56, "November 2020."),
    (11.10, 12.90, "Milan Voet en Glenn Cornelisse."),
    (13.37, 15.55, "Twintigers, nul ervaring in drank."),
    (16.25, 20.00, "Ze bestellen 100.000 blikjes hard seltzer bij een Duitse producent."),
    (20.49, 22.49, "Kosten: €50.000."),
    (22.92, 23.91, "Hun eigen spaargeld."),
    (24.54, 26.83, "Het plan: kroegen en supermarkten."),
    (27.44, 28.89, "Maar dan: corona."),
    (29.37, 31.48, "Kroegen dicht. Festivals afgelast."),
    (32.33, 35.83, "In 2021 stapt Monica Geuze in als aandeelhouder."),
    (36.11, 38.80, "Samen met ID&T, van de grote festivals."),
    (39.45, 41.87, "Albert Heijn neemt het op. Daarna Jumbo."),
    (42.61, 46.57, "Het jaar voor de grote deal: 6,5 miljoen blikjes."),
    (47.17, 48.74, "En dan, op 1 april:"),
    (49.17, 51.88, "een vrachtwagen verliest een straat vol blikjes."),
    (52.40, 54.08, "Ruim 7 miljoen views."),
    (54.29, 56.03, "200.000 reacties."),
    (56.59, 58.02, "Alleen: het was nep."),
    (58.53, 61.40, "Gemaakt met AI, voor minder dan €1.000."),
    (62.16, 63.27, "Maar dan de twist."),
    (63.85, 65.34, "Die twee vrienden met hun spaargeld?"),
    (65.98, 68.81, "In mei 2024 koopt Heineken zich in."),
    (69.23, 71.58, "Inmiddels tientallen miljoenen blikjes per jaar."),
    (72.08, 73.83, "Het doel: 100 miljoen."),
    (74.37, 77.28, "Dus: slimme zet? Of uitverkocht?"),
]
STARTS = [0, 6.3, 8.9, 16.0, 24.3, 32.1, 39.2, 46.9, 56.35, 61.9, 69.0, 74.1]
CHAPTERS = ["Start", "Corona", "Groei", "Viraal", "Twist"]
SCENE_CH = [0, 0, 0, 0, 1, 2, 2, 3, 3, 4, 4, 4]
SCENES = [
    dict(label="ALLES OP ÉÉN KAART", title="€50.000 in blikjes", src="Duo Diligence; MT/Sprout"),
    dict(label="HET VERHAAL VAN", title="Stëlz", src=""),
    dict(label="01 · DE START", title="Twee vrienden", src="Checkon; Duo Diligence"),
    dict(label="01 · DE START", title="De eerste bestelling", src="Duo Diligence (Substack)"),
    dict(label="02 · CORONA", title="Alles dicht", src="MT/Sprout"),
    dict(label="03 · DE GROEI", title="Nieuwe aandeelhouders", src="Quote (2021); Bovenlaag"),
    dict(label="03 · DE GROEI", title="In de supermarkt", src="MT/Sprout; Slijtersvakblad"),
    dict(label="04 · VIRAAL", title="1 april", src="Duo Diligence; Frappant"),
    dict(label="04 · VIRAAL", title="Het was nep", src="Duo Diligence (Substack)"),
    dict(label="05 · DE TWIST", title="Heineken stapt in", src="Just Drinks; The Spirits Business (mei 2024)", dark=True),
    dict(label="05 · DE TWIST", title="En nu?", src="Entree Magazine; BNR", dark=True),
    dict(label="JOUW OORDEEL", title="Slim of uitverkocht?", src=""),
]
BOARD = [
    "HOOK — Stapel pastelblikjes groeit, teller '100.000'; spaarvarken '€50.000' ernaast; stempel 'DICHT' slaat neer.",
    "TITEL — Groot generiek blikje (geen logo) draait in beeld; naam 'Stëlz' + 'hard seltzer · 4,5%'.",
    "TWEE VRIENDEN — Twee silhouetten met naamkaartjes; badge 'Nov. 2020'; pill '0 jaar drankervaring'.",
    "BESTELLING — Pallet met blikjes vult zich, teller 0 → 100.000; pijl uit 'Duitsland'; €50.000 spaargeld eraf.",
    "CORONA — Kaarten 'Kroegen' en 'Supermarkten' met vinkjes; daarna rode kruizen + stempel 'DICHT'.",
    "AANDEELHOUDERS — Kaartjes 'Monica Geuze · 2021' en 'ID&T · festivals' ploppen naast het blikje.",
    "SUPERMARKT — Schap vult zich met blikjes, labels 'Albert Heijn' → 'Jumbo'; teller 6,5 mln blikjes.",
    "1 APRIL — Vrachtwagen rijdt in beeld, klep open, blikjes rollen de straat op; tellers 7 mln views / 200.000 reacties.",
    "NEP — Stempel 'NEP'; pill 'AI · < €1.000'.",
    "TWIST — Rode flits, donker; twee silhouetten → groen kaartje 'Heineken · minderheidsbelang · mei 2024'.",
    "NU — Balken: 6,5 mln → 'tientallen miljoenen' → gestippelde doelbalk '100 mln'.",
    "AFSLUITING — Kaarten SLIM vs UITVERKOCHT + 'Wat vind jij?'.",
]


# ---------------------------------------------------------------- illustraties
def can(w=160, col=CAN_COLS[0], label=True):
    """Generiek blikje (eigen tekening, geen logo)."""
    h = int(w * 1.9)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 10, 10, 10 + w, 10 + h
    silver = (205, 205, 210)
    d.rounded_rectangle((x0 + w * 0.06, y0, x1 - w * 0.06, y0 + h * 0.1), int(w * 0.08), fill=silver)
    d.rounded_rectangle((x0, y0 + h * 0.06, x1, y1 - h * 0.04), int(w * 0.12), fill=col)
    d.rounded_rectangle((x0 + w * 0.06, y1 - h * 0.08, x1 - w * 0.06, y1), int(w * 0.08), fill=silver)
    d.rectangle((x0 + w * 0.12, y0 + h * 0.12, x0 + w * 0.22, y1 - h * 0.12), fill=mix(col, WHITE, 0.45))
    if label:
        rrect(d, (x0 + w * 0.12, y0 + h * 0.42, x1 - w * 0.12, y0 + h * 0.6), int(w * 0.06), fill=WHITE)
        f = font(BLACK, max(10, int(w * 0.13)))
        draw_text(d, ((x0 + x1) / 2, y0 + h * 0.51), "SELTZER", f, INK, "mm")
    return im


def person(s=1.0, col=INK):
    im = Image.new("RGBA", (int(300 * s), int(380 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 150 * s
    d.ellipse((cx - 62 * s, 10 * s, cx + 62 * s, 134 * s), fill=col)
    d.pieslice((cx - 140 * s, 150 * s, cx + 140 * s, 430 * s), 180, 360, fill=col)
    return im


def name_card(title, sub, w=380, fill=WHITE, fg=INK, sub_fg=GREY):
    card, pad = shadow_card(w, 130, 24, fill, shadow=10)
    d = ImageDraw.Draw(card)
    draw_text(d, (pad + w / 2, pad + 48), title, font(BLACK, 40), fg, "mm")
    draw_text(d, (pad + w / 2, pad + 94), sub, font(SEMI, 28), sub_fg, "mm")
    return card


def ill_hook(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = ease_out(prog(t, t0 + 0.1, 2.6))
    n = int(15 * p)
    for k in range(n):
        row, colm = divmod(k, 5)
        x = 130 + colm * 100 + (row % 2) * 50
        y = 480 - row * 140
        im.alpha_composite(can(84, CAN_COLS[k % 5]), (int(x), int(y)))
    draw_text(d, (480, 50), counter_text(int(100000 * p)), font(BLACK, 120), INK, "mm")
    draw_text(d, (480, 140), "BLIKJES", font(XB, 40), INK, "mm")
    q = back_out(prog(t, t0 + 0.6, 0.45))
    if q > 0.05:
        pill(d, 810, 320, "€50.000", q, fill=GRN, size=46, h=96)
        draw_text(d, (810, 390), "spaargeld", font(XB, 32), INK, "mm")
    st = R.T(4.88)
    if t >= st:
        s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("DICHT", size=110), 480, 470, s, -9)
    return im


def ill_title(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = back_out(prog(t, t0 + 0.05, 0.5))
    if q > 0.05:
        for k, (dx, col, rot) in enumerate(((-230, CAN_COLS[1], 10), (230, CAN_COLS[2], -10), (0, CAN_COLS[0], 0))):
            paste_layer(im, can(200 if k == 2 else 160, col), 480 + dx * q, 300 + (40 if k < 2 else 0),
                        q, rot + 3 * math.sin(t * 2 + k))
    p = ease_out(prog(t, t0 + 0.4, 0.4))
    if p > 0:
        draw_text(d, (480, 620), "Stëlz", font(BLACK, 130), mix(BG, INK, p), "mm")
        draw_text(d, (480, 720), "hard seltzer · sinds 2020", font(XB, 38), mix(BG, GREY, p), "mm")
    return im


def ill_friends(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, 480, 60, "NOVEMBER 2020", back_out(prog(t, t0 + 0.1, 0.4)), fill=INK, size=44, h=96)
    for k, (cx, nm, ts) in enumerate(((260, "Milan Voet", R.T(11.1)), (700, "Glenn Cornelisse", R.T(11.9)))):
        q = back_out(prog(t, ts, 0.45))
        if q > 0.05:
            paste_layer(im, person(0.9, [BLUE, RED][k]), cx, 330, q)
            paste_layer(im, name_card(nm, "medeoprichter", 390), cx, 530, q)
    p = back_out(prog(t, R.T(14.3), 0.4))
    if p > 0.05:
        pill(d, 480, 700, "0 JAAR DRANKERVARING", p, fill=RED, size=44, h=96)
    return im


def ill_order(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # pallet
    rrect(d, (120, 500, 840, 540), 8, fill=(180, 140, 90))
    for x in (140, 460, 780):
        d.rectangle((x, 540, x + 40, 580), fill=(150, 110, 70))
    p = ease_out(prog(t, R.T(16.6), 3.0))
    n = int(14 * p)
    for k in range(n):
        row, colm = divmod(k, 7)
        im.alpha_composite(can(84, CAN_COLS[(k + row) % 5], label=False), (140 + colm * 100, 330 - row * 165))
    draw_text(d, (480, 40), counter_text(int(100000 * p)), font(BLACK, 110), INK, "mm")
    draw_text(d, (480, 120), "BLIKJES · DUITSE PRODUCENT", font(XB, 34), GREY, "mm")
    q = back_out(prog(t, R.T(21.27), 0.45))
    if q > 0.05:
        pill(d, 480, 650, "−€50.000", q, fill=RED, size=60, h=120)
    r = ease_out(prog(t, R.T(22.92), 0.4))
    if r > 0:
        draw_text(d, (480, 740), "hun eigen spaargeld", font(XB, 38), mix(BG, INK, r), "mm")
    return im


def plan_card(kind, label, ok, x_q):
    card, pad = shadow_card(330, 330, 30, WHITE, shadow=12)
    d = ImageDraw.Draw(card)
    cx, cy = pad + 165, pad + 130
    if kind == "bar":
        d.rectangle((cx - 110, cy + 30, cx + 110, cy + 60), fill=(140, 100, 60))
        for k, c in enumerate((CAN_COLS[0], CAN_COLS[2], CAN_COLS[1])):
            x = cx - 80 + k * 70
            d.polygon([(x - 22, cy - 60), (x + 22, cy - 60), (x + 14, cy + 28), (x - 14, cy + 28)], fill=c)
    else:
        d.rectangle((cx - 110, cy - 80, cx + 110, cy + 60), outline=INK, width=8)
        for row in range(2):
            for k in range(4):
                d.rectangle((cx - 95 + k * 50, cy - 65 + row * 65, cx - 60 + k * 50, cy - 20 + row * 65),
                            fill=CAN_COLS[(k + row) % 5])
    draw_text(d, (cx, pad + 270), label, font(BLACK, 40), INK, "mm")
    if x_q > 0:
        cross(d, cx, cy, 110 * x_q, RED, 22)
    elif ok:
        check(d, pad + 280, pad + 50, 34, GRN, 10)
    return card


def ill_corona(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    xq = ease_out(prog(t, R.T(29.37), 0.35))
    for k, (kind, lab, cx, ts) in enumerate((("bar", "Kroegen", 260, R.T(25.5)), ("shop", "Supermarkten", 700, R.T(26.0)))):
        q = back_out(prog(t, ts, 0.45))
        if q > 0.05:
            paste_layer(im, plan_card(kind, lab, True, xq), cx, 260, q, (-3, 3)[k])
    st = R.T(28.37)
    if t >= st:
        s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("CORONA", size=100), 480, 560, s, -6)
    p = back_out(prog(t, R.T(30.28), 0.4))
    if p > 0.05:
        pill(ImageDraw.Draw(im), 480, 720, "FESTIVALS AFGELAST", p, fill=INK, size=42, h=92)
    return im


def ill_share(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    q = back_out(prog(t, t0 + 0.05, 0.45))
    paste_layer(im, can(190, CAN_COLS[0]), 480, 360, q, 3 * math.sin(t * 2))
    a = back_out(prog(t, R.T(33.3), 0.45))
    if a > 0.05:
        paste_layer(im, name_card("Monica Geuze", "aandeelhouder · 2021", 400), 230, 140, a, -4)
    b = back_out(prog(t, R.T(36.6), 0.45))
    if b > 0.05:
        paste_layer(im, name_card("ID&T", "grote festivals", 360, fill=INK, fg=WHITE, sub_fg=(200, 200, 200)),
                    730, 600, b, 4)
    return im


def ill_shelf(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, (lab, ts, y) in enumerate((("Albert Heijn", R.T(39.45), 120), ("Jumbo", R.T(40.84), 370))):
        p = ease_out(prog(t, ts, 0.9))
        rrect(d, (100, y + 200, 860, y + 222), 6, fill=(120, 110, 100))
        n = int(8 * p)
        for j in range(n):
            im.alpha_composite(can(70, CAN_COLS[(j + k) % 5], label=False), (int(130 + j * 90), int(y + 60)))
        if p > 0:
            pill(d, 480, y + 30, lab.upper(), min(1, p * 2), fill=[BLUE, YEL][k], fg=[WHITE, INK][k], size=38, h=80)
    c = ease_out(prog(t, R.T(44.52), 1.6))
    if c > 0:
        draw_text(d, (480, 680), f"{6.5 * c:.1f}".replace(".", ",") + " mln blikjes", font(BLACK, 80), INK, "mm")
        draw_text(d, (480, 755), "in het jaar vóór de grote deal", font(SEMI, 32), GREY, "mm")
    return im


def truck(open_q=0.0):
    im = Image.new("RGBA", (620, 340), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((180, 20, 610, 250), 16, fill=WHITE, outline=INK, width=8)
    d.rounded_rectangle((10, 110, 190, 250), 20, fill=RED, outline=INK, width=8)
    d.rectangle((40, 130, 140, 185), fill=(170, 210, 235))
    for x in (80, 300, 520):
        d.ellipse((x - 45, 220, x + 45, 310), fill=INK)
        d.ellipse((x - 18, 247, x + 18, 283), fill=GREY)
    # klep (achterkant rechts) zwaait open
    ang = math.radians(90 * open_q)
    hx, hy = 610, 250
    ex, ey = hx + 200 * math.sin(ang), hy - 200 * math.cos(ang)
    d.line([(hx, hy), (ex, ey)], fill=INK, width=12)
    return im


def ill_truck(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 420, 960, 560), fill=(90, 90, 95))
    for x in range(0, 960, 160):
        d.rectangle((x + 30, 485, x + 110, 495), fill=WHITE)
    drive = ease_out(prog(t, t0 + 0.05, 1.4))
    op = ease_out(prog(t, R.T(49.6), 0.5))
    tx = lerp(-700, 0, drive)
    im.alpha_composite(truck(op), (int(tx), 150))
    sp = prog(t, R.T(49.9), 2.2)
    rnd = random.Random(7)
    for k in range(int(26 * sp)):
        x = 620 + rnd.uniform(0, 320) * min(1, sp * 1.5)
        y = 440 + rnd.uniform(-10, 100)
        paste_layer(im, can(46, CAN_COLS[k % 5], label=False), x, y, 1.0, rnd.uniform(60, 120))
    a = back_out(prog(t, R.T(52.4), 0.4))
    if a > 0.05:
        pill(d, 260, 650, "7+ MLN VIEWS", a, fill=INK, size=42, h=92)
    b = back_out(prog(t, R.T(54.29), 0.4))
    if b > 0.05:
        pill(d, 700, 650, "200.000 REACTIES", b, fill=BLUE, size=42, h=92)
    pill(d, 160, 60, "1 APRIL", back_out(prog(t, R.T(47.89), 0.4)), fill=RED, size=40, h=84)
    return im


def ill_fake(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    im.alpha_composite(truck(1.0), (170, 120))
    st = R.T(57.46)
    if t >= st:
        s = lerp(2.2, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("NEP", size=150), 480, 300, s, -10)
    q = back_out(prog(t, R.T(58.9), 0.45))
    if q > 0.05:
        pill(d, 480, 560, "GEMAAKT MET AI", q, fill=INK, size=46, h=100)
    r = back_out(prog(t, R.T(60.0), 0.45))
    if r > 0.05:
        pill(d, 480, 690, "BUDGET < €1.000", r, fill=GRN, size=50, h=110)
    return im


def ill_twist(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = back_out(prog(t, R.T(63.85), 0.45))
    if q > 0.05:
        paste_layer(im, person(0.7, BLUE), 360, 230, q)
        paste_layer(im, person(0.7, RED), 600, 230, q)
    st = R.T(66.6)
    if t >= st:
        s = lerp(1.6, 1.0, ease_out(prog(t, st, 0.3)))
        paste_layer(im, name_card("Heineken", "neemt minderheidsbelang", 560, fill=HEIN, fg=WHITE,
                                  sub_fg=(210, 240, 215)), 480, 520, s, -3)
    p = ease_out(prog(t, R.T(67.6), 0.4))
    if p > 0:
        draw_text(d, (480, 690), "MEI 2024", font(BLACK, 64), mix(DARK_BG, WHITE, p), "mm")
    return im


def ill_volume(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    base = 640
    bars = [("vóór deal", 6.5, "6,5 mln", CAN_COLS[1], t0 + 0.1),
            ("nu", 50, "tientallen mln", CAN_COLS[0], R.T(69.8)),
            ("doel", 100, "100 mln", None, R.T(72.94))]
    for k, (lab, v, txt, col, ts) in enumerate(bars):
        p = ease_out(prog(t, ts, 1.0))
        x = 120 + k * 260
        hh = 480 * v / 100 * p
        if p <= 0:
            continue
        if col:
            rrect(d, (x, base - hh, x + 200, base), 16, fill=col)
        else:
            for yy in range(int(base - hh), base, 36):
                d.rectangle((x, yy, x + 200, min(base, yy + 18)), fill=YEL)
        draw_text(d, (x + 100, base - hh - 40), txt, font(BLACK, 40), WHITE, "mm")
        draw_text(d, (x + 100, base + 40), lab, font(XB, 34), (200, 200, 200), "mm")
    d.line([(90, base), (870, base)], fill=WHITE, width=6)
    draw_text(d, (480, 20), "BLIKJES PER JAAR", font(XB, 36), (200, 200, 200), "mm")
    return im


def ill_vote(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p1 = back_out(prog(t, R.T(75.08), 0.45))
    p2 = back_out(prog(t, R.T(76.3), 0.45))
    if p1 > 0:
        rrect(d, (60, 120 + 80 * (1 - p1), 450, 560), 40, fill=GRN)
        draw_text(d, (255, 290), "SLIM", font(BLACK, 100), WHITE, "mm")
        draw_text(d, (255, 400), "met Heineken", font(XB, 36), WHITE, "mm")
        draw_text(d, (255, 445), "naar 100 mln", font(XB, 36), WHITE, "mm")
    if p2 > 0:
        rrect(d, (510, 120 + 80 * (1 - p2), 900, 560), 40, fill=RED)
        draw_text(d, (705, 290), "UITVER-", font(BLACK, 72), WHITE, "mm")
        draw_text(d, (705, 360), "KOCHT", font(BLACK, 72), WHITE, "mm")
        draw_text(d, (705, 445), "aan een gigant", font(XB, 36), WHITE, "mm")
    if p1 > 0 and p2 > 0:
        r = 60 * p2
        d.ellipse((480 - r, 340 - r, 480 + r, 340 + r), fill=INK)
        draw_text(d, (480, 340), "OF", font(BLACK, int(44 * max(p2, 0.1))), WHITE, "mm")
    q = ease_out(prog(t, R.T(76.6), 0.4))
    if q > 0:
        draw_text(d, (480, 660), "Wat vind jij? Zeg het in de reacties.", font(XB, 40), mix(BG, INK, q), "mm")
    return im


ILL = [ill_hook, ill_title, ill_friends, ill_order, ill_corona, ill_share, ill_shelf, ill_truck, ill_fake,
       ill_twist, ill_volume, ill_vote]


def stage(R, i, t, t0):
    lay = ILL[i](R, t0, t)
    q = ease_out(prog(t, t0, 0.35))
    return [(lay, 540, STAGE_Y + 75 + (1 - q) * 40, 1.0, 0)]


def cover(R):
    img = R.cover_base("€50.000 SPAARGELD", ["Ze kochten", "100.000", "blikjes."], "Het verhaal achter Stëlz")
    for k, (dx, col, rot) in enumerate(((-210, CAN_COLS[1], 12), (210, CAN_COLS[2], -12), (0, CAN_COLS[0], 0))):
        paste_layer(img, can(220 if k == 2 else 180, col), 540 + dx, 1180 + (40 if k < 2 else 0), 1.0, rot)
    paste_layer(img, stamp("DICHT", size=90), 600, 1430, 0.9, -8)
    return img


SFX = [("thud", 4.88, 0.8), ("pop", 6.6, 0.3, 700), ("pop", 11.1, 0.3, 660), ("pop", 11.9, 0.3, 780),
       ("pop", 14.3, 0.3, 900), ("pop", 21.27, 0.35, 520), ("pop", 25.5, 0.3, 700), ("pop", 26.0, 0.3, 820),
       ("thud", 28.37, 0.7), ("pop", 33.3, 0.3, 760), ("pop", 36.6, 0.3, 880), ("pop", 39.45, 0.25, 700),
       ("pop", 40.84, 0.25, 820), ("thud", 49.6, 0.5), ("pop", 52.4, 0.3, 740), ("pop", 54.29, 0.3, 880),
       ("thud", 57.46, 0.8), ("pop", 60.0, 0.3, 990), ("scene", 9, 0.8), ("thud", 66.6, 0.6),
       ("pop", 75.08, 0.3, 740), ("pop", 76.3, 0.3, 520)]

R = Reel(HERE, "Stëlz", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=77.28, sfx_cues=SFX,
         board=BOARD, twist_scene=9, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
