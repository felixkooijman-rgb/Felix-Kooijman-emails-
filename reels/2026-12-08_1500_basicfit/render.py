"""De Zolderkamer – Reel: Basic-Fit (tennisprof → sportschool → grootste van Europa). Gebruik: python3 render.py all"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from zkphoto import *  # noqa: E402,F401,F403
from zkgen import make_ill, auto_sfx  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, "Assets", "products", n)  # noqa: E731
ORA = (255, 120, 0)

TEXT = [
    'Een tennisprof stopte met tennis en opende een sportschool.',  # 0
    'Nu heeft hij de grootste fitnessketen van Europa.',  # 1
    'Dit is Basic-Fit.',  # 2
    '1984. René Moos stopt als professioneel tennisser.',  # 3
    'Hij opent zijn eerste sportscholen.',  # 4
    'In 2004 voegt hij zijn clubs samen met die van Eric Wilborts.',  # 5
    '2016: meer dan een miljoen leden. En Basic-Fit gaat naar de beurs.',  # 6
    'Daarna gaat het hard. De duizendste club opent in Tilburg.',  # 7
    'Maar dan de twist.',  # 8
    "Inmiddels zijn het zo'n tweeduizendhonderdvijftig clubs.",  # 9
    'Met zes miljoen leden.',  # 10
    'Van een paar sportscholen naar heel Europa.',  # 11
    'Dus: is Basic-Fit jouw sportschool? Of train je liever ergens anders?',  # 12
    'Tag je gymmaatje.',  # 13
]
TIM = load_timings(HERE, TEXT)
SENT = [(a, b, s) for (a, b), s in zip(TIM, TEXT)]


def S(i, f=0.0):
    a, b = TIM[i]
    return a + (b - a) * f


SCENE_SENT = [0, 2, 3, 5, 8, 12]
STARTS = [0] + [max(0, S(i) - 0.3) for i in SCENE_SENT[1:]]
CHAPTERS = ["Begin", "Groei", "Twist"]
SCENE_CH = [0, 0, 0, 1, 2, 2]
SP = "Foto's: Wikimedia Commons (zie Sources.txt)"
SCENES = [
    dict(label="VAN TENNISBAAN NAAR SPORTSCHOOL", title="Een tennisprof", src="Basic-Fit factsheet; Wikipedia"),
    dict(label="HET VERHAAL VAN", title="Basic-Fit", src=SP),
    dict(label="01 · HET BEGIN", title="René Moos, 1984", src="Basic-Fit factsheet; Wikipedia"),
    dict(label="02 · DE GROEI", title="Naar de beurs", src="Basic-Fit factsheet; ANP · " + SP),
    dict(label="03 · DE TWIST", title="Heel Europa", src="Quote; ANP (2026)", dark=True),
    dict(label="JOUW OORDEEL", title="Jouw sportschool?", src=""),
]
BOARD = [
    "HOOK — Tennisbal + pill 'TENNISPROF'; foto Basic-Fit-gym; pill 'GROOTSTE VAN EUROPA'.",
    "TITEL — Foto gevel Basic-Fit; naam 'Basic-Fit'.",
    "BEGIN — Silhouet + naamkaart René Moos; pill '1984'; foto gym; 2004 naamkaart Eric Wilborts + pill 'FUSIE'.",
    "GROEI — Teller 1.000.000+ leden; pill 'BEURSGANG · 2016'; kaart '1000e club · Tilburg'.",
    "TWIST — Donker; teller ±2.150 clubs; teller 6 mln leden.",
    "AFSLUITING — Kaarten BASIC-FIT vs ERGENS ANDERS + 'Tag je gymmaatje'.",
]
SPEC = [
    ([dict(k="pill", t="EX-TENNISPROF", x=480, y=250, at=(0, 0.1), fill=GRN, size=56, h=120, till=(1, 0.0)),
      dict(k="stamp", t="GESTOPT", x=480, y=450, at=(0, 0.45), till=(1, 0.0)),
      dict(k="photo", f="bf_0.jpg", w=580, h=440, x=480, y=260, rot=2, at=(1, 0.0)),
      dict(k="pill", t="GROOTSTE VAN EUROPA", x=480, y=590, at=(1, 0.4), fill=ORA, size=46, h=100)], False),
    ([dict(k="photo", f="bf_3.jpg", w=560, h=440, x=480, y=250),
      dict(k="text", t="Basic-Fit", x=480, y=590, size=130, at=(2, 0.3)),
      dict(k="text", t="begonnen in 1984", x=480, y=690, size=38, font=XB, col=GREY, at=(2, 0.5))], False),
    ([dict(k="person", x=250, y=180, col=GRN, at=(3, 0.1)),
      dict(k="name", t="René Moos", sub="ex-tennisprof", w=320, x=250, y=370, size=38, at=(3, 0.2)),
      dict(k="pill", t="1984", x=250, y=490, at=(3, 0.0), fill=INK, size=46, h=96),
      dict(k="pill", t="EERSTE SPORTSCHOLEN", x=250, y=600, at=(4, 0.2), fill=ORA, size=32, h=78),
      dict(k="person", x=710, y=180, col=BLUE, at=(5, 0.3)),
      dict(k="name", t="Eric Wilborts", sub="eigen clubs", w=320, x=710, y=370, size=38, at=(5, 0.4)),
      dict(k="pill", t="2004 · SAMEN", x=710, y=490, at=(5, 0.1), fill=INK, size=42, h=92)], False),
    ([dict(k="pill", t="2016", x=480, y=60, fill=INK, size=46, h=96),
      dict(k="count", to=1000000, fmt="{:,.0f}", suf="+", x=480, y=190, size=120, at=(6, 0.15), dur=1.2,
           label="LEDEN", col=ORA),
      dict(k="pill", t="NAAR DE BEURS", x=480, y=370, at=(6, 0.65), fill=GRN, size=42, h=92),
      dict(k="photo", f="bf_1.jpg", w=300, h=300, x=230, y=560, rot=-4, at=(7, 0.2)),
      dict(k="name", t="1000e club", sub="Tilburg", w=380, x=660, y=560, size=50, at=(7, 0.5), fill=ORA,
           fg=WHITE, )], False),
    ([dict(k="count", to=2150, fmt="{:,.0f}", pre="±", x=480, y=150, size=140, at=(9, 0.2), dur=1.4, label="CLUBS",
           col=WHITE, lcol=(200, 200, 200)),
      dict(k="count", to=6, fmt="{:.0f}", suf=" mln", x=480, y=430, size=140, at=(10, 0.1), dur=1.0, label="LEDEN",
           col=ORA, lcol=(200, 200, 200)),
      dict(k="pill", t="HEEL EUROPA", x=480, y=650, at=(11, 0.4), fill=WHITE, fg=INK, size=44, h=96)], True),
    ([dict(k="vote", at=(12, 0.2), at2=(12, 0.6), left=(["JA"], ["Basic-Fit", "all the way"]),
           right=(["NEE"], ["ik train", "ergens anders"])),
      dict(k="pill", t="TAG JE GYMMAATJE", x=480, y=50, at=(13, 0.0), fill=ORA, size=42, h=92)], False),
]
ILL = make_ill(SPEC, S, P)


def cover(R):
    img = R.cover_base("6 MILJOEN LEDEN", ["Een tennisprof", "opende een", "sportschool."], "Het verhaal achter Basic-Fit")
    paste_layer(img, photo_card(P("bf_0.jpg"), 600, 640), 420, 1190, 1.0, -4)
    paste_layer(img, photo_card(P("bf_2.jpg"), 320, 260), 830, 1370, 1.0, 6)
    return img


SFX = auto_sfx(SPEC, S, 4)


def stage(R, i, t, t0):
    return _STAGE(R, i, t, t0)


_STAGE = stage_from(ILL)
R = Reel(HERE, "Basic-Fit", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=TIM[-1][1], sfx_cues=SFX,
         board=BOARD, twist_scene=4, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
