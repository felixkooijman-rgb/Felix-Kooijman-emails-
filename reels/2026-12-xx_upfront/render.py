"""De Zolderkamer – Reel: Upfront (AH zei nee → eigen supermarkt). Gebruik: python3 render.py all

Timing: Assets/timings.json = lijst [start, eind] per zin (in seconden van voiceover.mp3).
Zonder dat bestand wordt een schatting gebruikt (alleen voor previews).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, "Assets", "products")
ORANGE = (236, 110, 40)
AH_BLUE = (0, 160, 226)
JUMBO_YEL = (255, 204, 0)

TEXT = [
    "Albert Heijn wilde hun eiwitreep eerst niet.",            # 0
    "Nu hebben ze hun eigen supermarkt.",                      # 1
    "Dit is Upfront.",                                         # 2
    "Januari 2020: Mark de Boer, zijn oude buurjongen Harro Schwencke en Nick Schijvens beginnen een merk.",  # 3
    "De eerste repen kneden ze op de keukentafel.",            # 4
    "Ei, dadels en noten.",                                    # 5
    "De naam?",                                                # 6
    "De voedingswaarden staan op de voorkant.",                # 7
    "Upfront.",                                                # 8
    "Maar Albert Heijn wil ze niet.",                          # 9
    "Jumbo belt pas na een LinkedIn-post.",                    # 10
    "Pas in 2023 liggen ze bij allebei.",                      # 11
    "Dan gaat het hard.",                                      # 12
    "2023: €6,3 miljoen omzet.",                               # 13
    "2024: 23 miljoen.",                                       # 14
    "2025: zo'n 70 miljoen.",                                  # 15
    "En winstgevend sinds 2022.",                              # 16
    "Sinds mei 2025 hebben ze een eigen fabriek in Rotterdam.",  # 17
    "Maar dan de twist.",                                      # 18
    "Het merk dat eerst niet in de supermarkt mocht?",         # 19
    "Opent eind 2025 een eigen supermarkt, in de Van Nelle Fabriek.",  # 20
    "Alleen: het doel voor 2025 was 90 miljoen.",              # 21
    "Ze haalden er 70.",                                       # 22
    "Dus: wordt Upfront de nieuwe Albert Heijn?",              # 23
    "Of gaan ze te snel?",                                     # 24
]

_tf = os.path.join(HERE, "Assets", "timings.json")
if os.path.exists(_tf):
    TIM = json.load(open(_tf))
else:
    TIM, _t = [], 0.0
    for s in TEXT:
        d = max(0.6, len(s) / 14.0)
        TIM.append([_t, _t + d])
        _t += d + 0.45
assert len(TIM) == len(TEXT)
SENT = [(a, b, s) for (a, b), s in zip(TIM, TEXT)]


def S(i, frac=0.0):
    """Starttijd (origineel) van zin i, optioneel een fractie de zin in."""
    a, b = TIM[i]
    return a + (b - a) * frac


SCENE_SENT = [0, 2, 3, 4, 6, 9, 12, 17, 18, 21, 23]
STARTS = [0] + [max(0, S(i) - 0.3) for i in SCENE_SENT[1:]]
CHAPTERS = ["Begin", "Supermarkt", "Groei", "Twist"]
SCENE_CH = [0, 0, 0, 0, 0, 1, 2, 2, 3, 3, 3]
SRC_P = "Productfoto's: upfront.nl"
SCENES = [
    dict(label="VAN NEE NAAR EIGEN WINKEL", title="AH wilde ze niet", src="MT/Sprout; RetailDetail"),
    dict(label="HET VERHAAL VAN", title="Upfront", src=SRC_P),
    dict(label="01 · HET BEGIN", title="Drie oprichters", src="MT/Sprout; Quote"),
    dict(label="01 · HET BEGIN", title="Op de keukentafel", src="MT/Sprout · " + SRC_P),
    dict(label="01 · HET BEGIN", title="Waarom 'Upfront'?", src="MT/Sprout · " + SRC_P),
    dict(label="02 · DE SUPERMARKT", title="Eerst een nee", src="MT/Sprout"),
    dict(label="03 · DE GROEI", title="Dan gaat het hard", src="FoodHolland; AGF.nl (Quote)"),
    dict(label="03 · DE GROEI", title="Eigen fabriek", src="MT/Sprout; Duo Diligence · " + SRC_P),
    dict(label="04 · DE TWIST", title="Een eigen supermarkt", src="RetailDetail · foto: upfront.nl", dark=True),
    dict(label="04 · DE TWIST", title="Maar het doel…", src="Duo Diligence; FoodHolland", dark=True),
    dict(label="JOUW OORDEEL", title="Nieuwe AH of te snel?", src=""),
]
BOARD = [
    "HOOK — Echte productfoto eiwitreep; stempel 'NEE' van AH; daarna foto van de Upfront-supermarkt.",
    "TITEL — Rij echte producten (reep, oats, whey, pindakaas) schuift in beeld; naam 'Upfront'.",
    "OPRICHTERS — Badge 'Januari 2020'; drie naamkaartjes: Mark de Boer, Harro Schwencke (oude buurjongen), Nick Schijvens.",
    "KEUKENTAFEL — Getekende tafel; chips 'Ei', 'Dadels', 'Noten' ploppen op; reep verschijnt.",
    "DE NAAM — Grote foto van de reep; pijl naar de voedingswaarden op de voorkant; stempel 'UPFRONT'.",
    "SUPERMARKT — Kaart AH met rood kruis; Jumbo-kaart met LinkedIn-bubbel; 2023: beide groene vinkjes.",
    "OMZET — Staafgrafiek 2023 €6,3 mln → 2024 €23,4 mln → 2025 ~€70 mln; pill 'winstgevend sinds 2022'.",
    "FABRIEK — Getekende fabriek 'Rotterdam · mei 2025'; echte zakken whey en oats schuiven ernaast.",
    "TWIST — Rode flits, donker; foto Upfront-supermarkt als polaroid; stempel 'EIGEN SUPERMARKT'; 'Van Nelle Fabriek · eind 2025'.",
    "DOEL — Gestippelde doelbalk €90 mln vs echte balk €70 mln; '−€20 mln'.",
    "AFSLUITING — Kaarten 'NIEUWE AH' vs 'TE SNEL' + 'Wat vind jij?'.",
]

# ---------------------------------------------------------------- foto's
_ph = {}


def photo(name, h):
    key = (name, h)
    if key not in _ph:
        im = Image.open(os.path.join(PROD, name)).convert("RGBA")
        bb = im.getbbox()
        if bb:
            im = im.crop(bb)
        w = int(im.width * h / im.height)
        _ph[key] = im.resize((w, h), Image.LANCZOS)
    return _ph[key]


def with_shadow(im, blur=18, off=14, alpha=90):
    pad = blur * 2 + off
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(im.getchannel("A").point(lambda v: v * alpha // 255))
    out.alpha_composite(sh, (pad + off // 2, pad + off))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(im, (pad, pad))
    return out


_shc = {}


def prod(name, h):
    key = (name, h)
    if key not in _shc:
        _shc[key] = with_shadow(photo(name, h))
    return _shc[key]


def polaroid(name, w):
    im = Image.open(os.path.join(PROD, name)).convert("RGBA")
    h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    card = Image.new("RGBA", (w + 40, h + 110), WHITE + (255,))
    card.alpha_composite(im, (20, 20))
    return with_shadow(card, 20, 16, 110)


# ---------------------------------------------------------------- scènes
def ill_hook(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    q = back_out(prog(t, t0 + 0.05, 0.5))
    shop = ease_out(prog(t, R.T(S(1)), 0.5))
    if q > 0.05 and shop < 1:
        paste_layer(im, prod("bar_0.png", 600), 480 - 400 * shop, 330, q * (1 - 0.4 * shop), -8 + 3 * math.sin(t * 2))
        st = R.T(S(0, 0.55))
        if t >= st:
            s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
            paste_layer(im, stamp("NEE", size=120), 480 - 400 * shop, 420, s, -12)
    if shop > 0:
        paste_layer(im, polaroid("supermarkt_0.jpg", 470), 480 + 400 * (1 - shop), 340, 0.95, 4)
    return im


def ill_title(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    items = [("oats_0.png", 360, 150, 240, -6), ("whey_2.png", 360, 810, 240, 6),
             ("pindakaas_1.png", 320, 330, 270, -3), ("bar_1.png", 440, 600, 230, 4)]
    for k, (n, h, x, y, r) in enumerate(items):
        q = back_out(prog(t, t0 + 0.08 + 0.12 * k, 0.45))
        if q > 0.05:
            paste_layer(im, prod(n, h), x, y, q, r)
    p = ease_out(prog(t, t0 + 0.5, 0.4))
    if p > 0:
        draw_text(d, (480, 560), "Upfront", font(BLACK, 120), mix(BG, INK, p), "mm")
        draw_text(d, (480, 650), "eiwitmerk · sinds 2020", font(XB, 38), mix(BG, GREY, p), "mm")
    return im


def name_card(title, sub, w=420, fill=WHITE, fg=INK, sub_fg=GREY, size=38):
    card, pad = shadow_card(w, 120, 24, fill, shadow=10)
    d = ImageDraw.Draw(card)
    draw_text(d, (pad + w / 2, pad + 44), title, font(BLACK, size), fg, "mm")
    draw_text(d, (pad + w / 2, pad + 88), sub, font(SEMI, 26), sub_fg, "mm")
    return card


def person(s, col):
    im = Image.new("RGBA", (int(300 * s), int(320 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 150 * s
    d.ellipse((cx - 60 * s, 10 * s, cx + 60 * s, 130 * s), fill=col)
    d.pieslice((cx - 135 * s, 145 * s, cx + 135 * s, 415 * s), 180, 360, fill=col)
    return im


def ill_founders(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, 480, 50, "JANUARI 2020", back_out(prog(t, t0 + 0.1, 0.4)), fill=INK, size=44, h=96)
    ppl = [(170, "Mark de Boer", "medeoprichter", BLUE, 0.18),
           (480, "Harro Schwencke", "de oude buurjongen", ORANGE, 0.45),
           (790, "Nick Schijvens", "medeoprichter", GRN, 0.75)]
    for cx, nm, sub, col, fr in ppl:
        q = back_out(prog(t, R.T(S(3, fr)), 0.45))
        if q > 0.05:
            paste_layer(im, person(0.75, col), cx, 290, q)
            paste_layer(im, name_card(nm, sub, 280, size=32), cx, 480, q)
    return im


def ill_kitchen(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # tafel
    d.rounded_rectangle((60, 470, 900, 520), 14, fill=(170, 120, 75))
    d.rectangle((120, 520, 160, 740), fill=(140, 95, 60))
    d.rectangle((800, 520, 840, 740), fill=(140, 95, 60))
    # deegbal
    q = ease_out(prog(t, t0 + 0.1, 0.5))
    if q > 0:
        r = 70 + 6 * math.sin(t * 9) * (1 - prog(t, R.T(S(5)), 1))
        d.ellipse((480 - r * 1.4, 470 - r, 480 + r * 1.4, 470 + 8), fill=(120, 80, 50))
    chips = [("Ei", (255, 214, 120), S(5, 0.0), 210), ("Dadels", (120, 70, 40), S(5, 0.33), 480),
             ("Noten", (200, 150, 90), S(5, 0.66), 750)]
    for lab, col, ts, x in chips:
        p = back_out(prog(t, R.T(ts), 0.4))
        if p > 0.05:
            fg = INK if sum(col) > 500 else WHITE
            pill(d, x, 170, lab.upper(), p, fill=col, fg=fg, size=46, h=100)
    b = back_out(prog(t, R.T(S(5, 0.9)), 0.45))
    if b > 0.05:
        paste_layer(im, prod("bar_2.png", 300), 790, 330, b * 0.9, 18)
    return im


def ill_name(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    z = lerp(1.0, 1.25, ease_in_out(prog(t, R.T(S(7)), 1.4)))
    q = back_out(prog(t, t0 + 0.05, 0.5))
    if q > 0.05:
        paste_layer(im, prod("bar_0.png", 620), 360, 380, q * z, -4)
    a = ease_out(prog(t, R.T(S(7, 0.2)), 0.6))
    if a > 0:
        # pijl naar de voedingswaardentabel
        x0, y0 = 860, 560
        x1, y1 = lerp(x0, 470, a), lerp(y0, 470, a)
        d.line([(x0, y0), (x1, y1)], fill=RED, width=12)
        if a > 0.95:
            d.polygon([(470, 470), (515, 470), (480, 505)], fill=RED)
        rrect(d, (700, 590, 940, 720), 22, fill=RED)
        draw_text(d, (820, 630), "voedings-", font(BLACK, 34), WHITE, "mm")
        draw_text(d, (820, 678), "waarden voor", font(BLACK, 30), WHITE, "mm")
    st = R.T(S(8))
    if t >= st:
        s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("UP·FRONT", col=ORANGE, size=80), 640, 160, s, 8)
    return im


def store_card(name, col, fg, logo_txt, state, liq=0.0):
    card, pad = shadow_card(340, 360, 30, WHITE, shadow=12)
    d = ImageDraw.Draw(card)
    cx = pad + 170
    rrect(d, (pad + 30, pad + 30, pad + 310, pad + 150), 26, fill=col)
    draw_text(d, (cx, pad + 90), logo_txt, font(BLACK, 40), fg, "mm")
    draw_text(d, (cx, pad + 300), name, font(BLACK, 38), INK, "mm")
    if state == "x":
        cross(d, cx, pad + 215, 50, RED, 16)
    elif state == "ok":
        check(d, cx, pad + 215, 50, GRN, 16)
    elif state == "?":
        draw_text(d, (cx, pad + 215), "?", font(BLACK, 80), GREY, "mm")
    return card


def ill_shelf(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    both = t >= R.T(S(11, 0.3))
    q1 = back_out(prog(t, t0 + 0.1, 0.45))
    if q1 > 0.05:
        paste_layer(im, store_card("Albert Heijn", AH_BLUE, WHITE, "AH", "ok" if both else "x"), 250, 260, q1, -3)
    q2 = back_out(prog(t, R.T(S(10)), 0.45))
    if q2 > 0.05:
        paste_layer(im, store_card("Jumbo", JUMBO_YEL, INK, "JUMBO", "ok" if both else "?"), 710, 260, q2, 3)
    q3 = back_out(prog(t, R.T(S(10, 0.5)), 0.4))
    if q3 > 0.05 and not both:
        paste_layer(im, name_card("LinkedIn-post", "daarna belt Jumbo", 360, fill=(10, 102, 194), fg=WHITE,
                                  sub_fg=(210, 230, 250)), 710, 560, q3, -2)
    if both:
        pill(d, 480, 590, "2023: BIJ ALLEBEI", back_out(prog(t, R.T(S(11, 0.3)), 0.4)), fill=GRN, size=50, h=110)
        p = back_out(prog(t, R.T(S(11, 0.5)), 0.45))
        if p > 0.05:
            paste_layer(im, prod("barbox_0.png", 200), 480, 720, p * 0.8)
    return im


def ill_revenue(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    base, top = 600, 140
    bars = [("2023", 6.3, "€6,3 mln", S(13)), ("2024", 23.4, "€23,4 mln", S(14)), ("2025", 70, "~€70 mln", S(15))]
    for k, (yr, v, lab, ts) in enumerate(bars):
        p = ease_out(prog(t, R.T(ts), 1.0))
        x = 130 + k * 260
        hh = (base - top) * v / 70 * p
        if p > 0:
            rrect(d, (x, base - max(hh, 16), x + 180, base), 16, fill=[YEL, ORANGE, RED][k])
            draw_text(d, (x + 90, base - hh - 40), lab, font(BLACK, 44), INK, "mm")
        draw_text(d, (x + 90, base + 40), yr, font(XB, 38), INK, "mm")
    d.line([(100, base), (860, base)], fill=INK, width=6)
    pill(d, 480, 730, "WINSTGEVEND SINDS 2022", back_out(prog(t, R.T(S(16, 0.2)), 0.4)), fill=GRN, size=42, h=96)
    return im


def factory():
    im = Image.new("RGBA", (440, 380), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((300, 20, 360, 200), fill=(120, 110, 105))
    d.polygon([(20, 360), (20, 180), (110, 120), (110, 180), (200, 120), (200, 180), (290, 120), (290, 180),
               (420, 180), (420, 360)], fill=(80, 75, 72))
    for k in range(4):
        d.rectangle((50 + k * 90, 230, 100 + k * 90, 280), fill=YEL)
    d.rectangle((180, 300, 260, 360), fill=INK)
    return im


def ill_factory(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = back_out(prog(t, t0 + 0.1, 0.5))
    if q > 0.05:
        paste_layer(im, factory(), 480, 260, q)
        # rook
        for k in range(3):
            ph = (t * 0.6 + k / 3) % 1
            r = 20 + 40 * ph
            a = int(160 * (1 - ph))
            sm = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
            ImageDraw.Draw(sm).ellipse((100 - r, 100 - r, 100 + r, 100 + r), fill=(190, 185, 180, a))
            im.alpha_composite(sm, (int(330 + 30 * ph), int(-40 - 120 * ph + 60)))
    pill(d, 480, 560, "ROTTERDAM · MEI 2025", back_out(prog(t, R.T(S(17, 0.4)), 0.4)), fill=INK, size=42, h=96)
    for k, (n, x, r) in enumerate((("whey_0.png", 130, -8), ("oats_1.png", 830, 8))):
        p = back_out(prog(t, R.T(S(17, 0.55 + 0.15 * k)), 0.45))
        if p > 0.05:
            paste_layer(im, prod(n, 250), x, 330, p, r)
    return im


def ill_twist(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = back_out(prog(t, R.T(S(19)), 0.5))
    if q > 0.05:
        paste_layer(im, prod("bar_0.png", 340), 160, 230, q * 0.9, -14)
    p = back_out(prog(t, R.T(S(20)), 0.55))
    if p > 0.05:
        paste_layer(im, polaroid("supermarkt_0.jpg", 420), 560, 300, p * 0.95, 3)
    st = R.T(S(20, 0.35))
    if t >= st:
        s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("EIGEN SUPERMARKT", col=YEL, size=56), 480, 585, s, -5)
    a = ease_out(prog(t, R.T(S(20, 0.7)), 0.4))
    if a > 0:
        draw_text(d, (480, 700), "Van Nelle Fabriek, Rotterdam · eind 2025", font(XB, 34), mix(DARK_BG, WHITE, a), "mm")
    return im


def ill_goal(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    base, top = 620, 140
    p = ease_out(prog(t, R.T(S(21, 0.4)), 0.9))
    if p > 0:
        hh = (base - top) * p
        for yy in range(int(base - hh), base, 40):
            d.rectangle((180, yy, 420, min(base, yy + 20)), fill=(120, 120, 120))
        draw_text(d, (300, base - hh - 44), "doel: €90 mln", font(BLACK, 42), WHITE, "mm")
    p2 = ease_out(prog(t, R.T(S(22)), 0.9))
    if p2 > 0:
        hh = (base - top) * 70 / 90 * p2
        rrect(d, (540, base - hh, 780, base), 16, fill=ORANGE)
        draw_text(d, (660, base - hh - 44), "echt: ~€70 mln", font(BLACK, 42), WHITE, "mm")
    d.line([(120, base), (840, base)], fill=WHITE, width=6)
    draw_text(d, (300, base + 40), "2025", font(XB, 34), (200, 200, 200), "mm")
    draw_text(d, (660, base + 40), "2025", font(XB, 34), (200, 200, 200), "mm")
    pill(d, 480, 730, "−€20 MLN", back_out(prog(t, R.T(S(22, 0.6)), 0.4)), fill=RED, size=48, h=100)
    return im


def ill_vote(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p1 = back_out(prog(t, R.T(S(23, 0.3)), 0.45))
    p2 = back_out(prog(t, R.T(S(24)), 0.45))
    if p1 > 0:
        rrect(d, (60, 120 + 80 * (1 - p1), 450, 560), 40, fill=GRN)
        draw_text(d, (255, 270), "DE NIEUWE", font(BLACK, 60), WHITE, "mm")
        draw_text(d, (255, 345), "AH", font(BLACK, 100), WHITE, "mm")
        draw_text(d, (255, 450), "eigen winkels", font(XB, 36), WHITE, "mm")
    if p2 > 0:
        rrect(d, (510, 120 + 80 * (1 - p2), 900, 560), 40, fill=RED)
        draw_text(d, (705, 300), "TE SNEL", font(BLACK, 80), WHITE, "mm")
        draw_text(d, (705, 420), "doel gemist,", font(XB, 36), WHITE, "mm")
        draw_text(d, (705, 465), "toch uitbreiden", font(XB, 36), WHITE, "mm")
    if p1 > 0 and p2 > 0:
        r = 60 * p2
        d.ellipse((480 - r, 340 - r, 480 + r, 340 + r), fill=INK)
        draw_text(d, (480, 340), "OF", font(BLACK, int(44 * max(p2, 0.1))), WHITE, "mm")
    q = ease_out(prog(t, R.T(S(24, 0.6)), 0.4))
    if q > 0:
        draw_text(d, (480, 660), "Wat vind jij? Zeg het in de reacties.", font(XB, 40), mix(BG, INK, q), "mm")
    return im


ILL = [ill_hook, ill_title, ill_founders, ill_kitchen, ill_name, ill_shelf, ill_revenue, ill_factory, ill_twist,
       ill_goal, ill_vote]


def stage(R, i, t, t0):
    lay = ILL[i](R, t0, t)
    q = ease_out(prog(t, t0, 0.35))
    return [(lay, 540, STAGE_Y + 75 + (1 - q) * 40, 1.0, 0)]


def cover(R):
    img = R.cover_base("AH ZEI NEE", ["AH wilde", "deze reep", "niet."], "Nu hebben ze een eigen supermarkt")
    paste_layer(img, prod("bar_0.png", 640), 420, 1150, 1.0, -8)
    paste_layer(img, prod("pindakaas_1.png", 330), 800, 1280, 1.0, 6)
    paste_layer(img, stamp("NEE", size=110), 470, 1250, 1.0, -12)
    return img


SFX = [("thud", S(0, 0.55), 0.8), ("pop", S(1), 0.3, 700), ("pop", S(3, 0.18), 0.3, 660),
       ("pop", S(3, 0.45), 0.3, 780), ("pop", S(3, 0.75), 0.3, 900), ("pop", S(5, 0.0), 0.3, 620),
       ("pop", S(5, 0.33), 0.3, 740), ("pop", S(5, 0.66), 0.3, 860), ("thud", S(8), 0.7),
       ("thud", S(9, 0.4), 0.4), ("pop", S(10), 0.3, 760), ("pop", S(11, 0.3), 0.35, 990),
       ("pop", S(13), 0.25, 600), ("pop", S(14), 0.25, 720), ("pop", S(15), 0.3, 880),
       ("pop", S(16, 0.2), 0.3, 990), ("pop", S(17, 0.4), 0.3, 700), ("scene", 8, 0.8),
       ("thud", S(20, 0.35), 0.7), ("pop", S(22, 0.6), 0.3, 520), ("pop", S(23, 0.3), 0.3, 740),
       ("pop", S(24), 0.3, 520)]

R = Reel(HERE, "Upfront", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=TIM[-1][1], sfx_cues=SFX,
         board=BOARD, twist_scene=8, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
