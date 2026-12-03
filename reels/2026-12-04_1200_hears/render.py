"""De Zolderkamer – Reel: Hears (gehoorschade → oordoppen → Saint Laurent). Gebruik: python3 render.py all"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from zkphoto import *  # noqa: E402,F401,F403
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, "Assets", "products", n)  # noqa: E731
NAVY = (40, 60, 100)

TEXT = [
    "Twee vrienden kregen gehoorschade op festivals.",                     # 0
    "Nu verkopen ze oordoppen voor miljoenen.",                            # 1
    "Dit is Hears.",                                                       # 2
    "Bob Verlaat en Nick Nijhof, jeugdvrienden.",                          # 3
    "Allebei schade aan hun gehoor, na harde muziek zonder bescherming.",  # 4
    "Het probleem met oordoppen?",                                         # 5
    "Ze dempen de muziek, vallen eruit, of zien eruit als iets uit het ziekenhuis.",  # 6
    "Dus maken ze het zelf, vanuit een woonkamer in Amsterdam.",           # 7
    "Anderhalf jaar lang. Honderden prototypes.",                          # 8
    "Het resultaat: een gepatenteerd filter dat de muziek helder houdt.",  # 9
    "In 2024 gaan ze live.",                                               # 10
    "In 2025: 22 miljoen dollar omzet.",                                   # 11
    "En een plek in de Forbes 30 under 30.",                               # 12
    "Maar dan de twist.",                                                  # 13
    "Oordoppen, het minst sexy product ter wereld?",                       # 14
    "Saint Laurent brengt er een eigen versie van uit, samen met Hears.",  # 15
    "En die is keer op keer uitverkocht.",                                 # 16
    "Dus: zijn oordoppen het nieuwe modeaccessoire?",                      # 17
    "Of is het een hype?",                                                 # 18
]
TIM = load_timings(HERE, TEXT)
SENT = [(a, b, s) for (a, b), s in zip(TIM, TEXT)]


def S(i, f=0.0):
    a, b = TIM[i]
    return a + (b - a) * f


SCENE_SENT = [0, 2, 3, 5, 7, 9, 10, 13, 17]
STARTS = [0] + [max(0, S(i) - 0.3) for i in SCENE_SENT[1:]]
CHAPTERS = ["Begin", "Probleem", "Bouwen", "Groei", "Twist"]
SCENE_CH = [0, 0, 0, 1, 2, 2, 3, 4, 4]
SP = "Productfoto's: hears.com"
SCENES = [
    dict(label="VAN GEHOORSCHADE NAAR MILJOENEN", title="Kapotte oren", src="Business Insider; Inside Retail"),
    dict(label="HET VERHAAL VAN", title="Hears", src=SP),
    dict(label="01 · HET BEGIN", title="Twee jeugdvrienden", src="Business Insider; Hearing Health Foundation"),
    dict(label="02 · HET PROBLEEM", title="Oordoppen zijn stom", src="Business Insider"),
    dict(label="03 · ZELF BOUWEN", title="De woonkamer", src="Business Insider; Inside Retail"),
    dict(label="03 · ZELF BOUWEN", title="Gepatenteerd", src="Honest Ecommerce; 1800DTC · " + SP),
    dict(label="04 · DE GROEI", title="Live in 2024", src="Inside Retail; Forbes 30 Under 30 (via Quote)"),
    dict(label="05 · DE TWIST", title="Saint Laurent belt", src="hears.com; Cultr; Inside Retail", dark=True),
    dict(label="JOUW OORDEEL", title="Mode of hype?", src=""),
]
BOARD = [
    "HOOK — Foto model met oordop; rode geluidsgolven + stempel 'GEHOORSCHADE'; daarna productfoto + pill 'MILJOENEN'.",
    "TITEL — Grote productfoto Hears-oordoppen; naam 'Hears'.",
    "OPRICHTERS — Twee silhouetten met naamkaartjes Bob Verlaat & Nick Nijhof; pill 'GEHOORSCHADE'.",
    "PROBLEEM — Drie kaarten met rood kruis: 'Dempt de muziek', 'Valt eruit', 'Ziekenhuis-look'.",
    "WOONKAMER — Bank + pill 'AMSTERDAM'; prototypes vermenigvuldigen; teller 'honderden'; pill '1,5 JAAR'.",
    "FILTER — Productfoto (oordop tussen vingers) + pill 'GEPATENTEERD FILTER'.",
    "GROEI — Pill 'LIVE · 2024'; teller $22 mln omzet 2025; kaart 'Forbes 30 Under 30'.",
    "TWIST — Rode flits, donker; kaart 'SAINT LAURENT × HEARS'; productfoto; stempel 'UITVERKOCHT'.",
    "AFSLUITING — Kaarten MODE vs HYPE + 'Wat vind jij?'.",
]


def ill_hook(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sw = fade(t, R.T(S(1)), 0.5)
    q = pop_q(t, t0 + 0.05, 0.5)
    if q > 0.05 and sw < 1:
        paste_layer(im, photo_card(P("hears_7.png"), 460, 560, crop=(0.5, 0.3)), 480 - 420 * sw, 330, q * (1 - 0.3 * sw), -3)
        if sw < 0.5:
            sound_waves(d, 560, 300, t, RED, 3, 60, 45)
        st = R.T(S(0, 0.5))
        if t >= st:
            s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
            paste_layer(im, stamp("GEHOORSCHADE", size=62), 480 - 420 * sw, 560, s, -8)
    if sw > 0:
        paste_layer(im, photo_card(P("hears_0.jpg"), 460), 480 + 420 * (1 - sw), 310, 0.95, 3)
        pill(d, 480 + 420 * (1 - sw), 620, "MILJOENEN OMZET", pop_q(t, R.T(S(1, 0.5)), 0.4), fill=GRN, size=46, h=100)
    return im


def ill_title(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = pop_q(t, t0 + 0.05, 0.5)
    if q > 0.05:
        paste_layer(im, photo_card(P("hears_0.jpg"), 470), 480, 290, q, 2 * math.sin(t * 2))
    p = fade(t, t0 + 0.4)
    if p > 0:
        draw_text(d, (480, 620), "Hears", font(BLACK, 130), mix(BG, INK, p), "mm")
        draw_text(d, (480, 715), "oordoppen uit Amsterdam", font(XB, 38), mix(BG, GREY, p), "mm")
    return im


def ill_founders(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for cx, nm, col, f in ((270, "Bob Verlaat", BLUE, 0.0), (690, "Nick Nijhof", NAVY, 0.35)):
        q = pop_q(t, R.T(S(3, f)), 0.45)
        if q > 0.05:
            paste_layer(im, person(0.85, col), cx, 230, q)
            paste_layer(im, name_card(nm, "medeoprichter", 360), cx, 430, q)
    p = pop_q(t, R.T(S(3, 0.75)), 0.4)
    if p > 0.05:
        pill(d, 480, 80, "JEUGDVRIENDEN", p, fill=INK, size=42, h=92)
    g = fade(t, R.T(S(4)), 0.5)
    if g > 0:
        sound_waves(d, 480, 560, t, RED, 3, 30, 30, 8)
        pill(d, 480, 650, "GEHOORSCHADE", pop_q(t, R.T(S(4, 0.2)), 0.4), fill=RED, size=46, h=100)
    return im


def prob_card(kind, label, xq):
    card, pad = shadow_card(270, 300, 28, WHITE, shadow=12)
    d = ImageDraw.Draw(card)
    cx, cy = pad + 135, pad + 120
    if kind == "mute":
        d.polygon([(cx - 70, cy - 25), (cx - 30, cy - 25), (cx + 10, cy - 65), (cx + 10, cy + 65), (cx - 30, cy + 25),
                   (cx - 70, cy + 25)], fill=INK)
        d.line([(cx + 35, cy - 35), (cx + 85, cy + 35)], fill=GREY, width=10)
        d.line([(cx + 85, cy - 35), (cx + 35, cy + 35)], fill=GREY, width=10)
    elif kind == "fall":
        d.ellipse((cx - 40, cy - 70, cx + 20, cy - 10), fill=(250, 170, 60))
        for k in range(3):
            d.line([(cx + 30 + k * 18, cy - 30 + k * 30), (cx + 50 + k * 18, cy + k * 30)], fill=GREY, width=6)
        d.ellipse((cx - 10, cy + 20, cx + 50, cy + 80), fill=(250, 170, 60))
    else:
        d.rounded_rectangle((cx - 70, cy - 70, cx + 70, cy + 70), 20, fill=(230, 240, 245))
        d.rectangle((cx - 15, cy - 50, cx + 15, cy + 50), fill=RED)
        d.rectangle((cx - 50, cy - 15, cx + 50, cy + 15), fill=RED)
    draw_text(d, (cx, pad + 250), label, font(XB, 30), INK, "mm")
    if xq > 0:
        cross(d, cx, cy, 90 * xq, RED, 18)
    return card


def ill_problem(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    items = [("mute", "Dempt de muziek", 0.0), ("fall", "Valt eruit", 0.33), ("hosp", "Ziekenhuis-look", 0.66)]
    for k, (kind, lab, f) in enumerate(items):
        ts = R.T(S(6, f))
        q = pop_q(t, ts, 0.45)
        if q > 0.05:
            paste_layer(im, prob_card(kind, lab, fade(t, ts + 0.4, 0.3)), 170 + k * 310, 300 + (k % 2) * 60, q,
                        (-4, 3, -2)[k])
    return im


def ill_build(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = pop_q(t, t0 + 0.1, 0.5)
    if q > 0.05:  # bank
        s = q
        rrect(d, (480 - 260 * s, 120, 480 + 260 * s, 220), 30, fill=(190, 120, 90))
        rrect(d, (480 - 300 * s, 200, 480 + 300 * s, 290), 30, fill=(170, 100, 75))
        d.rectangle((480 - 270 * s, 290, 480 - 250 * s, 320), fill=INK)
        d.rectangle((480 + 250 * s, 290, 480 + 270 * s, 320), fill=INK)
    pill(d, 480, 60, "WOONKAMER · AMSTERDAM", pop_q(t, R.T(S(7, 0.5)), 0.4), fill=INK, size=40, h=88)
    p = prog(t, R.T(S(8, 0.3)), 2.2)
    n = int(40 * ease_out(p))
    for k in range(n):
        row, col = divmod(k, 10)
        x, y = 120 + col * 80, 380 + row * 60
        shade = 150 + (k * 37) % 80
        d.ellipse((x - 22, y - 18, x + 22, y + 18), fill=(shade, shade, shade + 10))
    if t >= R.T(S(8, 0.3)):
        pill(d, 300, 640, "HONDERDEN PROTOTYPES", pop_q(t, R.T(S(8, 0.5)), 0.4), fill=BLUE, size=36, h=84)
    pill(d, 760, 640, "1,5 JAAR", pop_q(t, R.T(S(8)), 0.4), fill=RED, size=40, h=84)
    return im


def ill_filter(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = pop_q(t, t0 + 0.05, 0.5)
    if q > 0.05:
        paste_layer(im, photo_card(P("hears_2.png"), 420, 440, crop=(0.5, 0.4)), 480, 260, q, -2)
    pill(d, 480, 560, "GEPATENTEERD FILTER", pop_q(t, R.T(S(9, 0.35)), 0.4), fill=INK, size=46, h=100)
    pill(d, 480, 655, "muziek blijft helder", pop_q(t, R.T(S(9, 0.7)), 0.4), fill=GRN, size=34, h=76)
    return im


def ill_growth(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, 480, 60, "LIVE · 2024", pop_q(t, t0 + 0.1, 0.4), fill=INK, size=46, h=100)
    c = ease_out(prog(t, R.T(S(11, 0.3)), 1.6))
    if c > 0:
        draw_text(d, (480, 250), f"${22 * c:.0f} mln", font(BLACK, 170), INK, "mm")
        draw_text(d, (480, 370), "OMZET IN 2025", font(XB, 42), GREY, "mm")
    q = pop_q(t, R.T(S(12, 0.3)), 0.5)
    if q > 0.05:
        paste_layer(im, name_card("Forbes 30 Under 30", "Bob Verlaat & Nick Nijhof", 560, fill=INK, fg=WHITE,
                                  sub_fg=(200, 200, 200), size=44), 480, 560, q, -2)
    return im


def ill_twist(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = pop_q(t, R.T(S(14)), 0.5)
    if q > 0.05:
        paste_layer(im, photo_card(P("hears_0.jpg"), 300), 230, 230, q * 0.95, -6)
        draw_text(d, (720, 170), "het minst sexy", font(XB, 40), mix(DARK_BG, WHITE, min(q, 1)), "mm")
        draw_text(d, (720, 220), "product ter wereld?", font(XB, 40), mix(DARK_BG, WHITE, min(q, 1)), "mm")
    p = pop_q(t, R.T(S(15)), 0.5)
    if p > 0.05:
        card, pad = shadow_card(640, 170, 20, INK, shadow=10)
        cd = ImageDraw.Draw(card)
        rrect(cd, (pad, pad, pad + 640, pad + 170), 20, outline=WHITE, width=4)
        draw_text(cd, (pad + 320, pad + 85), "SAINT LAURENT × HEARS", font(BLACK, 50), WHITE, "mm")
        paste_layer(im, card, 520, 430, p, 0)
    st = R.T(S(16, 0.3))
    if t >= st:
        s = lerp(2.0, 1.0, ease_out(prog(t, st, 0.25)))
        paste_layer(im, stamp("UITVERKOCHT", col=YEL, size=60), 480, 610, s, -6)
    return im


def ill_vote(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    vote(d, pop_q(t, R.T(S(17, 0.3))), pop_q(t, R.T(S(18))), fade(t, R.T(S(18, 0.6))),
         (["MODE"], ["het nieuwe", "accessoire"]), (["HYPE"], ["over een jaar", "vergeten"]), BG)
    return im


ILL = [ill_hook, ill_title, ill_founders, ill_problem, ill_build, ill_filter, ill_growth, ill_twist, ill_vote]


def cover(R):
    img = R.cover_base("GEHOORSCHADE", ["Kapotte oren.", "Nu verdienen", "ze miljoenen."], "Het verhaal achter Hears")
    paste_layer(img, photo_card(P("hears_7.png"), 520, 640, crop=(0.5, 0.3)), 400, 1180, 1.0, -4)
    paste_layer(img, photo_card(P("hears_0.jpg"), 300), 820, 1330, 1.0, 6)
    return img


SFX = [("thud", S(0, 0.5), 0.8), ("pop", S(1, 0.5), 0.3, 880), ("pop", S(3), 0.3, 660), ("pop", S(3, 0.35), 0.3, 780),
       ("pop", S(4, 0.2), 0.35, 520), ("pop", S(6), 0.3, 700), ("pop", S(6, 0.33), 0.3, 820),
       ("pop", S(6, 0.66), 0.3, 940), ("pop", S(7, 0.5), 0.3, 700), ("pop", S(8), 0.3, 600),
       ("pop", S(9, 0.35), 0.3, 880), ("pop", S(10), 0.3, 700), ("pop", S(12, 0.3), 0.35, 990),
       ("scene", 7, 0.8), ("pop", S(15), 0.3, 740), ("thud", S(16, 0.3), 0.8), ("pop", S(17, 0.3), 0.3, 740),
       ("pop", S(18), 0.3, 520)]

def stage(R, i, t, t0):
    return _STAGE(R, i, t, t0)


_STAGE = stage_from(ILL)
R = Reel(HERE, "Hears", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=TIM[-1][1], sfx_cues=SFX,
         board=BOARD, twist_scene=7, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
