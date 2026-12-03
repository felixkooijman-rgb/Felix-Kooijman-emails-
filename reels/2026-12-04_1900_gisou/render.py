"""De Zolderkamer – Reel: Gisou (imkersdochter → haarolie met honing → Sephora). Gebruik: python3 render.py all"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from zkphoto import *  # noqa: E402,F401,F403
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, "Assets", "products", n)  # noqa: E731
HONEY = (232, 170, 40)
HONEY_D = (190, 120, 20)

TEXT = [
    "Haar vader was imker.",                                                  # 0
    "Zij maakte er een beautymerk van dat bij Sephora ligt.",                 # 1
    "Dit is Gisou.",                                                          # 2
    "Negin Mirsalehi is een bekende influencer uit Nederland.",               # 3
    "Haar vader is imker. Dat brengt haar op een idee: haarverzorging met honing.",  # 4
    "Samen met haar partner Maurits Stibbe lanceert ze Gisou.",               # 5
    "Het eerste product: een haarolie met honing, via haar eigen webshop.",   # 6
    "De honing komt uit de bijentuin van de familie.",                        # 7
    "Die haarolie is nog steeds hun bestseller.",                             # 8
    "In 2020 verkopen ze een vijfde van de aandelen.",                        # 9
    "Het hele bedrijf is dan 28,5 miljoen euro waard.",                       # 10
    "En ze houden de meerderheid.",                                           # 11
    "Maar dan de twist.",                                                     # 12
    "Een merk dat begon met honing van papa,",                                # 13
    "ligt nu bij Sephora in Amerika en Canada.",                              # 14
    "En bij Galeries Lafayette in Parijs.",                                   # 15
    "Dus: is Gisou het succesvolste Nederlandse beautymerk?",                 # 16
    "Of valt dat mee?",                                                       # 17
]
TIM = load_timings(HERE, TEXT)
SENT = [(a, b, s) for (a, b), s in zip(TIM, TEXT)]


def S(i, f=0.0):
    a, b = TIM[i]
    return a + (b - a) * f


SCENE_SENT = [0, 2, 3, 6, 9, 12, 16]
STARTS = [0] + [max(0, S(i) - 0.3) for i in SCENE_SENT[1:]]
CHAPTERS = ["Begin", "Product", "Geld", "Twist"]
SCENE_CH = [0, 0, 0, 1, 2, 3, 3]
SP = "Productfoto's: gisou.com"
SCENES = [
    dict(label="VAN BIJENKAST NAAR SEPHORA", title="De imkersdochter", src="Quote; Pure Luxe · " + SP),
    dict(label="HET VERHAAL VAN", title="Gisou", src=SP),
    dict(label="01 · HET BEGIN", title="Honing voor je haar", src="Quote; Pure Luxe"),
    dict(label="02 · HET PRODUCT", title="De haarolie", src="Quote; Pure Luxe · " + SP),
    dict(label="03 · HET GELD", title="Een vijfde verkocht", src="Quote"),
    dict(label="04 · DE TWIST", title="Wereldwijd", src="Quote · " + SP, dark=True),
    dict(label="JOUW OORDEEL", title="Topmerk of valt mee?", src=""),
]
BOARD = [
    "HOOK — Getekende bijenkast + bijtjes, pill 'IMKER'; daarna productfoto haarolie + pill 'SEPHORA'.",
    "TITEL — Foto haarolie op honingraat; naam 'Gisou'.",
    "OPRICHTERS — Naamkaart Negin Mirsalehi (influencer); honingdruppel + 'honing × haar'; naamkaart Maurits Stibbe.",
    "HAAROLIE — Vrijstaande fles; pill 'EIGEN WEBSHOP'; honingraat vult zich 'bijentuin van de familie'; stempel 'BESTSELLER'.",
    "GELD — Taartdiagram 20% uitgelicht; teller €28,5 mln waardering; pill 'MEERDERHEID BLIJFT'.",
    "TWIST — Rode flits, donker; productfoto's (haarolie, lipolie, haarparfum); labels 'Sephora · VS & Canada' en 'Galeries Lafayette · Parijs'.",
    "AFSLUITING — Kaarten TOPMERK vs VALT MEE + 'Wat vind jij?'.",
]


def bee(d, x, y, s=1.0):
    d.ellipse((x - 26 * s, y - 16 * s, x + 26 * s, y + 16 * s), fill=YEL)
    for k in (-8, 6):
        d.rectangle((x + k * s, y - 15 * s, x + (k + 7) * s, y + 15 * s), fill=INK)
    d.ellipse((x - 16 * s, y - 36 * s, x + 6 * s, y - 12 * s), fill=(230, 240, 250))
    d.ellipse((x - 2 * s, y - 38 * s, x + 20 * s, y - 14 * s), fill=(230, 240, 250))


def hive(d, cx, cy, s=1.0):
    for k in range(4):
        w = (150 - abs(k - 1.5) * 25) * s
        rrect(d, (cx - w, cy - 160 * s + k * 75 * s, cx + w, cy - 90 * s + k * 75 * s), int(35 * s), fill=HONEY)
    d.ellipse((cx - 30 * s, cy + 60 * s, cx + 30 * s, cy + 110 * s), fill=HONEY_D)


def ill_hook(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sw = fade(t, R.T(S(1)), 0.5)
    q = pop_q(t, t0 + 0.05, 0.5)
    if q > 0.05 and sw < 1:
        cx = 480 - 420 * sw
        hive(d, cx, 330, q)
        for k in range(4):
            a = t * 2 + k * 1.6
            bee(d, cx + 220 * math.cos(a), 300 + 120 * math.sin(a * 1.3), 0.9)
        pill(d, cx, 600, "IMKER", pop_q(t, R.T(S(0, 0.5)), 0.4), fill=INK, size=50, h=106)
    if sw > 0:
        paste_layer(im, photo_card(P("hairoil_0.png"), 420, zoom=1.35), 480 + 420 * (1 - sw), 300, 0.95, 3)
        pill(d, 480 + 420 * (1 - sw), 600, "SEPHORA", pop_q(t, R.T(S(1, 0.6)), 0.4), fill=INK, size=50, h=106)
    return im


def ill_title(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = pop_q(t, t0 + 0.05, 0.5)
    if q > 0.05:
        paste_layer(im, photo_card(P("hairoil_2.jpg"), 460, 470, zoom=1.2, crop=(0.5, 0.55)), 480, 270, q,
                    2 * math.sin(t * 2))
    p = fade(t, t0 + 0.4)
    if p > 0:
        draw_text(d, (480, 610), "Gisou", font(BLACK, 130), mix(BG, INK, p), "mm")
        draw_text(d, (480, 700), "haarverzorging met honing", font(XB, 36), mix(BG, GREY, p), "mm")
    return im


def ill_founders(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = pop_q(t, t0 + 0.1, 0.45)
    if q > 0.05:
        paste_layer(im, person(0.8, HONEY_D), 230, 200, q)
        paste_layer(im, name_card("Negin Mirsalehi", "influencer · oprichter", 380, size=36), 230, 390, q)
    h = fade(t, R.T(S(4, 0.4)), 0.5)
    if h > 0:
        d.ellipse((680 - 70, 240 - 40 * h, 680 + 70, 380), fill=HONEY)
        d.polygon([(680 - 60, 300), (680, 120 + 80 * (1 - h)), (680 + 60, 300)], fill=HONEY)
        draw_text(d, (680, 440), "honing × haar", font(BLACK, 46), mix(BG, INK, h), "mm")
    p = pop_q(t, R.T(S(5, 0.3)), 0.45)
    if p > 0.05:
        paste_layer(im, name_card("Maurits Stibbe", "partner · medeoprichter", 400, size=36), 480, 600, p, -2)
    return im


def ill_oil(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = pop_q(t, t0 + 0.1, 0.5)
    if q > 0.05:
        paste_layer(im, photo_card(P("hairoil_7.png"), 360, 460, zoom=1.5, crop=(0.5, 0.5)), 220, 320, q, -3)
    pill(d, 690, 110, "EIGEN WEBSHOP", pop_q(t, R.T(S(6, 0.6)), 0.4), fill=INK, size=40, h=90)
    n = int(14 * ease_out(prog(t, R.T(S(7)), 1.4)))
    if n:
        hexagons(d, 700, 320, 38, 3, 5, HONEY, n_vis=n, outline=HONEY_D)
        draw_text(d, (690, 450), "bijentuin van de familie", font(XB, 34), INK, "mm")
    st = R.T(S(8, 0.4))
    if t >= st:
        s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("BESTSELLER", col=HONEY_D, size=62), 620, 610, s, -6)
    return im


def ill_money(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy, r = 260, 300, 190
    p = ease_out(prog(t, t0 + 0.2, 0.6))
    if p > 0:
        d.ellipse((cx - r * p, cy - r * p, cx + r * p, cy + r * p), fill=HONEY)
        cut = ease_out(prog(t, R.T(S(9, 0.5)), 0.6))
        if cut > 0:
            off = 30 * cut
            a0, a1 = -90, -90 + 72
            mx = math.cos(math.radians(-54)) * off
            my = math.sin(math.radians(-54)) * off
            d.pieslice((cx - r + mx, cy - r + my, cx + r + mx, cy + r + my), a0, a1, fill=RED)
            draw_text(d, (cx + 90 + mx, cy - 120 + my), "20%", font(BLACK, 44), WHITE, "mm")
            draw_text(d, (cx, cy + 40), "80%", font(BLACK, 56), INK, "mm")
    c = ease_out(prog(t, R.T(S(10, 0.3)), 1.4))
    if c > 0:
        draw_text(d, (690, 230), f"€{28.5 * c:.1f}".replace(".", ",") + " mln", font(BLACK, 76), INK, "mm")
        draw_text(d, (690, 310), "waardering (2020)", font(XB, 34), GREY, "mm")
    pill(d, 690, 430, "MEERDERHEID BLIJFT", pop_q(t, R.T(S(11, 0.3)), 0.4), fill=GRN, size=38, h=90)
    return im


def ill_twist(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    items = [("hairoil_0.png", 300, 480, 210, 0, S(13)), ("lipoil_0.png", 230, 200, 260, -8, S(14)),
             ("perfume_0.png", 230, 760, 260, 8, S(15))]
    for n, w, x, y, r, ts in items:
        q = pop_q(t, R.T(ts), 0.5)
        if q > 0.05:
            paste_layer(im, photo_card(P(n), w, int(w * 1.15), zoom=1.3), x, y, q, r)
    a = pop_q(t, R.T(S(14, 0.3)), 0.45)
    if a > 0.05:
        paste_layer(im, name_card("Sephora", "VS & Canada", 360, fill=WHITE), 270, 540, a, -3)
    b = pop_q(t, R.T(S(15, 0.3)), 0.45)
    if b > 0.05:
        paste_layer(im, name_card("Galeries Lafayette", "Parijs", 400, fill=WHITE, size=34), 690, 620, b, 3)
    return im


def ill_vote(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    vote(d, pop_q(t, R.T(S(16, 0.5))), pop_q(t, R.T(S(17))), fade(t, R.T(S(17, 0.6))),
         (["TOP", "MERK"], ["het grootste", "van NL"]), (["VALT", "MEE"], ["er zijn", "grotere"]), BG,
         lcol=HONEY_D)
    return im


ILL = [ill_hook, ill_title, ill_founders, ill_oil, ill_money, ill_twist, ill_vote]


def cover(R):
    img = R.cover_base("VAN IMKER NAAR SEPHORA", ["Haar vader", "was imker."], "Het verhaal achter Gisou")
    paste_layer(img, photo_card(P("hairoil_2.jpg"), 560, 620, zoom=1.2, crop=(0.5, 0.55)), 470, 1110, 1.0, -3)
    paste_layer(img, photo_card(P("hairoil_0.png"), 300, zoom=1.35), 830, 1360, 1.0, 6)
    return img


SFX = [("pop", S(0, 0.5), 0.3, 660), ("pop", S(1, 0.6), 0.35, 880), ("pop", S(3), 0.3, 700),
       ("pop", S(4, 0.4), 0.3, 820), ("pop", S(5, 0.3), 0.3, 940), ("pop", S(6, 0.6), 0.3, 700),
       ("thud", S(8, 0.4), 0.7), ("pop", S(9, 0.5), 0.35, 520), ("pop", S(10, 0.3), 0.3, 880),
       ("pop", S(11, 0.3), 0.3, 990), ("scene", 5, 0.8), ("pop", S(14, 0.3), 0.3, 740),
       ("pop", S(15, 0.3), 0.3, 860), ("pop", S(16, 0.5), 0.3, 740), ("pop", S(17), 0.3, 520)]

def stage(R, i, t, t0):
    return _STAGE(R, i, t, t0)


_STAGE = stage_from(ILL)
R = Reel(HERE, "Gisou", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=TIM[-1][1], sfx_cues=SFX,
         board=BOARD, twist_scene=5, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
