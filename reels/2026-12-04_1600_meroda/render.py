"""De Zolderkamer – Reel: Meroda (kleurveranderende foundation, geen investeerders). Gebruik: python3 render.py all"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from zkphoto import *  # noqa: E402,F401,F403
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, "Assets", "products", n)  # noqa: E731
GOLD = (196, 160, 90)
SKIN = [(250, 225, 205), (236, 200, 170), (214, 170, 130), (180, 130, 90), (140, 95, 60), (95, 62, 40)]

TEXT = [
    "Een witte crème die zich aanpast aan elke huidskleur.",                 # 0
    "Daarmee bouwde een twintiger een merk van tientallen miljoenen.",       # 1
    "Zonder één investeerder.",                                              # 2
    "Dit is Meroda.",                                                        # 3
    "2021. Melvin van Bueren ziet dat zijn vriendin een foundation heeft die van kleur verandert.",  # 4
    "Hij ziet er een merk in.",                                              # 5
    "Eén foundation voor iedereen.",                                         # 6
    "Wit uit de fles, met kleine pigmentkorrels die openbreken op je huid.",  # 7
    "Geen investeerders. Alles uit eigen zak.",                              # 8
    "2024: 25 miljoen euro omzet.",                                          # 9
    "Daarvan blijft zo'n 2 miljoen winst over.",                             # 10
    "Een jaar later: op weg naar 60 à 70 miljoen.",                          # 11
    "Meroda wint de Oryx-prijs.",                                            # 12
    "Maar dan de twist.",                                                    # 13
    "Het doel?",                                                             # 14
    "500 miljoen omzet. In 2028.",                                           # 15
    "Dus: wordt Meroda het eerste Nederlandse beautymerk van een half miljard?",  # 16
    "Of is dat doel te gek?",                                                # 17
]
TIM = load_timings(HERE, TEXT)
SENT = [(a, b, s) for (a, b), s in zip(TIM, TEXT)]


def S(i, f=0.0):
    a, b = TIM[i]
    return a + (b - a) * f


SCENE_SENT = [0, 3, 4, 6, 8, 12, 13, 16]
STARTS = [0] + [max(0, S(i) - 0.3) for i in SCENE_SENT[1:]]
CHAPTERS = ["Begin", "Product", "Groei", "Twist"]
SCENE_CH = [0, 0, 0, 1, 2, 2, 3, 3]
SP = "Productfoto's: merodacosmetics.com"
SCENES = [
    dict(label="ZONDER INVESTEERDERS", title="Eén crème, elke huid", src="Meroda; Quote (juli 2025) · " + SP),
    dict(label="HET VERHAAL VAN", title="Meroda", src=SP),
    dict(label="01 · HET BEGIN", title="Het idee", src="Meroda (Our Story); Crunchbase"),
    dict(label="02 · HET PRODUCT", title="Wit wordt huidskleur", src="Mirror Mirror; Meroda · " + SP),
    dict(label="03 · DE GROEI", title="Alles uit eigen zak", src="Quote (juli 2025); FD"),
    dict(label="03 · DE GROEI", title="Prijs gewonnen", src="FD"),
    dict(label="04 · DE TWIST", title="Het doel", src="FD", dark=True),
    dict(label="JOUW OORDEEL", title="Half miljard of te gek?", src=""),
]
BOARD = [
    "HOOK — Foto witte crème-swipe; rij huidskleur-bolletjes kleurt in; teller 'tientallen miljoenen'; stempel '0 INVESTEERDERS'.",
    "TITEL — Productfoto Changing Foundation-fles; naam 'Meroda'.",
    "IDEE — Pill '2021'; silhouet + naamkaart Melvin van Bueren; tekstballon 'foundation die van kleur verandert'; pill 'EEN MERK!'.",
    "PRODUCT — Foto crème; pigmentkorrels springen open en de swipe kleurt naar zes huidskleuren.",
    "GROEI — Stempel 'EIGEN GELD'; staven 2024 €25 mln (winst ~€2 mln) → 2025 op weg naar €60–70 mln.",
    "PRIJS — Getekende trofee 'Oryx-prijs'.",
    "TWIST — Rode flits, donker; teller naar 500; 'MILJOEN OMZET · 2028'.",
    "AFSLUITING — Kaarten HALF MILJARD vs TE GEK + 'Wat vind jij?'.",
]


def skin_row(d, cx, y, q, r=34, gap=90):
    n = len(SKIN)
    for k, c in enumerate(SKIN):
        p = clamp(q * n - k)
        if p <= 0:
            continue
        x = cx + (k - (n - 1) / 2) * gap
        rr = r * back_out(min(p, 1))
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c, outline=WHITE, width=4)


def ill_hook(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = pop_q(t, t0 + 0.05, 0.5)
    if q > 0.05:
        paste_layer(im, photo_card(P("set_2.jpg"), 520, 340, zoom=1.15), 480, 190, q, -2)
    skin_row(d, 480, 420, prog(t, R.T(S(0, 0.5)), 1.2))
    c = ease_out(prog(t, R.T(S(1, 0.4)), 1.0))
    if c > 0:
        draw_text(d, (480, 515), "TIENTALLEN MILJOENEN", font(BLACK, 66), mix(BG, INK, c), "mm")
    st = R.T(S(2, 0.2))
    if t >= st:
        s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("0 INVESTEERDERS", size=56), 480, 630, s, -6)
    return im


def ill_title(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = pop_q(t, t0 + 0.05, 0.5)
    if q > 0.05:
        paste_layer(im, photo_card(P("foundation_0.png"), 440, zoom=1.25, crop=(0.5, 0.45)), 480, 270, q,
                    2 * math.sin(t * 2))
    p = fade(t, t0 + 0.4)
    if p > 0:
        draw_text(d, (480, 600), "Meroda", font(BLACK, 130), mix(BG, INK, p), "mm")
        draw_text(d, (480, 690), "cosmetica uit Nederland · sinds 2021", font(XB, 36), mix(BG, GREY, p), "mm")
    return im


def ill_idea(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, 160, 60, "2021", pop_q(t, t0 + 0.1, 0.4), fill=INK, size=48, h=100)
    q = pop_q(t, R.T(S(4, 0.15)), 0.45)
    if q > 0.05:
        paste_layer(im, person(0.9, GOLD), 260, 300, q)
        paste_layer(im, name_card("Melvin van Bueren", "oprichter · toen begin twintig", 420, size=36), 260, 520, q)
    b = pop_q(t, R.T(S(4, 0.55)), 0.45)
    if b > 0.05:
        card, pad = shadow_card(400, 220, 30, WHITE, shadow=12)
        cd = ImageDraw.Draw(card)
        draw_text(cd, (pad + 200, pad + 70), "zijn vriendin heeft", font(XB, 32), GREY, "mm")
        draw_text(cd, (pad + 200, pad + 120), "een foundation die", font(BLACK, 34), INK, "mm")
        draw_text(cd, (pad + 200, pad + 165), "van kleur verandert", font(BLACK, 34), INK, "mm")
        paste_layer(im, card, 690, 230, b, 3)
    pill(d, 690, 470, "DAT WORDT EEN MERK", pop_q(t, R.T(S(5)), 0.4), fill=RED, size=38, h=90)
    return im


def ill_product(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, 480, 50, "ÉÉN FOUNDATION VOOR IEDEREEN", pop_q(t, t0 + 0.1, 0.4), fill=INK, size=40, h=90)
    q = pop_q(t, R.T(S(7)), 0.5)
    if q > 0.05:
        paste_layer(im, photo_card(P("foundation_6.png"), 300, 380, zoom=1.3, crop=(0.5, 0.45)), 200, 330, q, -3)
    # swipe die van wit naar huidskleur gaat
    p = prog(t, R.T(S(7, 0.45)), 1.6)
    for k in range(6):
        y = 160 + k * 80
        col = mix(WHITE, SKIN[k], ease_in_out(clamp(p * 1.4 - k * 0.08)))
        rrect(d, (420, y, 880, y + 60), 30, fill=col)
        # pigmentkorrels die openspringen
        for j in range(5):
            x = 470 + j * 90
            burst = clamp(p * 2 - k * 0.15 - j * 0.05)
            if burst < 1:
                r = 9 * (1 - burst) + 3
                d.ellipse((x - r, y + 30 - r, x + r, y + 30 + r), fill=mix(SKIN[k], INK, 0.3))
    return im


def ill_money(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    st = t0 + 0.15
    if t >= st:
        s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("EIGEN GELD", col=GRN, size=56), 480, 60, s, -4)
    base, top = 600, 200
    bars = [("2024", 25, 25, "€25 mln", S(9)), ("2025", 60, 70, "€60–70 mln*", S(11, 0.3))]
    for k, (yr, lo, hi, lab, ts) in enumerate(bars):
        p = ease_out(prog(t, R.T(ts), 1.0))
        if p <= 0:
            continue
        x = 220 + k * 340
        h_lo = (base - top) * lo / 70 * p
        rrect(d, (x, base - h_lo, x + 180, base), 16, fill=[GOLD, RED][k])
        if hi > lo:
            h_hi = (base - top) * hi / 70 * p
            for yy in range(int(base - h_hi), int(base - h_lo), 24):
                d.rectangle((x, yy, x + 180, min(base - h_lo, yy + 12)), fill=mix(RED, BG, 0.4))
        draw_text(d, (x + 90, base - (base - top) * hi / 70 * p - 40), lab, font(BLACK, 44), INK, "mm")
        draw_text(d, (x + 90, base + 40), yr, font(XB, 36), INK, "mm")
    d.line([(150, base), (810, base)], fill=INK, width=6)
    pill(d, 310, 300, "≈ €2 MLN WINST", pop_q(t, R.T(S(10, 0.3)), 0.4), fill=GRN, size=34, h=78)
    if t >= R.T(S(11, 0.3)):
        draw_text(d, (480, 690), "* verwachting", font(SEMI, 28), GREY, "mm")
    return im


def ill_prize(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = pop_q(t, R.T(S(12, 0.3)), 0.55)
    if q > 0.05:
        s = q
        cx, cy = 480, 330
        d.pieslice((cx - 150 * s, cy - 200 * s, cx + 150 * s, cy + 100 * s), 0, 180, fill=GOLD)
        d.rectangle((cx - 150 * s, cy - 200 * s, cx + 150 * s, cy - 50 * s), fill=GOLD)
        d.arc((cx - 230 * s, cy - 170 * s, cx - 110 * s, cy - 30 * s), 90, 270, fill=GOLD, width=int(22 * s) + 1)
        d.arc((cx + 110 * s, cy - 170 * s, cx + 230 * s, cy - 30 * s), 270, 90, fill=GOLD, width=int(22 * s) + 1)
        d.rectangle((cx - 30 * s, cy + 90 * s, cx + 30 * s, cy + 170 * s), fill=GOLD)
        rrect(d, (cx - 130 * s, cy + 160 * s, cx + 130 * s, cy + 220 * s), 12, fill=INK)
    pill(d, 480, 640, "ORYX-PRIJS", pop_q(t, R.T(S(12, 0.5)), 0.4), fill=INK, size=50, h=106)
    return im


def ill_twist(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = ease_in_out(prog(t, R.T(S(15)), 1.4))
    if t >= R.T(S(14)):
        v = int(lerp(65, 500, p))
        draw_text(d, (480, 230), f"€{v}", font(BLACK, 210), WHITE, "mm")
        draw_text(d, (480, 380), "MILJOEN OMZET", font(XB, 48), (210, 210, 210), "mm")
    pill(d, 480, 500, "DOEL: 2028", pop_q(t, R.T(S(15, 0.6)), 0.4), fill=YEL, fg=INK, size=52, h=110)
    a = fade(t, R.T(S(15, 0.8)))
    if a > 0:
        draw_text(d, (480, 630), "vandaag: zo'n €60–70 mln", font(XB, 36), mix(DARK_BG, WHITE, a), "mm")
    return im


def ill_vote(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    vote(d, pop_q(t, R.T(S(16, 0.5))), pop_q(t, R.T(S(17))), fade(t, R.T(S(17, 0.6))),
         (["HALF", "MILJARD"], ["het lukt"]), (["TE GEK"], ["onhaalbaar", "doel"]), BG)
    return im


ILL = [ill_hook, ill_title, ill_idea, ill_product, ill_money, ill_prize, ill_twist, ill_vote]


def cover(R):
    img = R.cover_base("0 INVESTEERDERS", ["Een witte crème.", "Tientallen", "miljoenen."], "Het verhaal achter Meroda")
    paste_layer(img, photo_card(P("foundation_0.png"), 520, zoom=1.25, crop=(0.5, 0.45)), 380, 1180, 1.0, -4)
    paste_layer(img, photo_card(P("set_2.jpg"), 360, 260, zoom=1.15), 790, 1380, 1.0, 6)
    return img


SFX = [("pop", S(0, 0.5), 0.3, 660), ("pop", S(1, 0.4), 0.3, 880), ("thud", S(2, 0.2), 0.8), ("pop", S(4, 0.15), 0.3, 700),
       ("pop", S(4, 0.55), 0.3, 820), ("pop", S(5), 0.35, 990), ("pop", S(7), 0.3, 700), ("thud", S(8), 0.6),
       ("pop", S(9), 0.3, 700), ("pop", S(10, 0.3), 0.3, 880), ("pop", S(11, 0.3), 0.3, 990),
       ("pop", S(12, 0.3), 0.4, 990), ("scene", 6, 0.8), ("thud", S(15, 0.6), 0.7), ("pop", S(16, 0.5), 0.3, 740),
       ("pop", S(17), 0.3, 520)]

def stage(R, i, t, t0):
    return _STAGE(R, i, t, t0)


_STAGE = stage_from(ILL)
R = Reel(HERE, "Meroda", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=TIM[-1][1], sfx_cues=SFX,
         board=BOARD, twist_scene=6, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
