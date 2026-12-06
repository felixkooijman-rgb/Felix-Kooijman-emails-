"""De Zolderkamer – Reel: Fernandes (winkeltje in Paramaribo → Cherry Bouquet → ouder dan Fanta). Gebruik: python3 render.py all"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from zkphoto import *  # noqa: E402,F401,F403
from zkgen import make_ill, auto_sfx  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, "Assets", "products", n)  # noqa: E731
CHERRY = (200, 20, 50)
GP = (40, 170, 60)

TEXT = [
    'Dit felrode frisdrankje begon in een winkeltje in Paramaribo.',  # 0
    'En het is ouder dan Fanta.',  # 1
    'Dit is Fernandes.',  # 2
    '1901. Isaak Fernandes opent een winkeltje in Paramaribo.',  # 3
    'Zijn zoon Jule krijgt de rechten om Coca-Cola te bottelen in Suriname.',  # 4
    'Maar in 1939 lanceert hij ook zijn eigen frisdrank.',  # 5
    'De eerste smaak: Cherry Bouquet. Nog steeds de populairste.',  # 6
    'In de jaren vijftig volgt Green Punch.',  # 7
    'In de jaren zeventig komt Fernandes officieel naar Nederland.',  # 8
    'Maar dan de twist.',  # 9
    'Fernandes bestaat sinds 1939.',  # 10
    'Fanta pas sinds 1940.',  # 11
    'Een familiemerk uit Suriname, ouder dan een wereldmerk.',  # 12
    'Dus: Cherry Bouquet of Green Punch?',  # 13
    'Stuur dit naar iemand die altijd Fernandes drinkt.',  # 14
]
TIM = load_timings(HERE, TEXT)
SENT = [(a, b, s) for (a, b), s in zip(TIM, TEXT)]


def S(i, f=0.0):
    a, b = TIM[i]
    return a + (b - a) * f


SCENE_SENT = [0, 2, 3, 5, 8, 9, 13]
STARTS = [0] + [max(0, S(i) - 0.3) for i in SCENE_SENT[1:]]
CHAPTERS = ["Begin", "Eigen drank", "Twist"]
SCENE_CH = [0, 0, 0, 1, 1, 2, 2]
SP = "Foto's: Wikimedia Commons (zie Sources.txt)"
SCENES = [
    dict(label="VAN WINKELTJE NAAR ICOON", title="Felrood", src="Fernandes, 'Ons verhaal'"),
    dict(label="HET VERHAAL VAN", title="Fernandes", src=SP),
    dict(label="01 · HET BEGIN", title="Paramaribo, 1901", src="Fernandes, 'Ons verhaal'; Wikipedia · " + SP),
    dict(label="02 · EIGEN DRANK", title="1939: Cherry Bouquet", src="Fernandes, 'Ons verhaal'; Surinaams koken met Jen"),
    dict(label="02 · EIGEN DRANK", title="Naar Nederland", src="Fernandes, 'Ons verhaal'"),
    dict(label="03 · DE TWIST", title="Ouder dan Fanta", src="Fernandes; Wikipedia (Fanta)", dark=True),
    dict(label="JOUW OORDEEL", title="Welke smaak?", src=""),
]
BOARD = [
    "HOOK — Foto Fernandes-flesje; pill 'WINKELTJE IN PARAMARIBO'; stempel 'OUDER DAN FANTA'.",
    "TITEL — Productfoto; naam 'Fernandes'.",
    "BEGIN — Pill '1901'; foto Paramaribo; naamkaart Isaak Fernandes; kaart 'Jule · bottelt Coca-Cola'.",
    "EIGEN DRANK — Pill '1939'; kaart 'Cherry Bouquet' (rood) + pill 'NOG STEEDS #1'; kaart 'Green Punch · jaren 50'.",
    "NEDERLAND — Pill 'JAREN 70'; kaart 'Suriname → Nederland'.",
    "TWIST — Donker; jaartallen 1939 (Fernandes) vs 1940 (Fanta); stempel 'OUDER'.",
    "AFSLUITING — Kaarten CHERRY vs GREEN PUNCH + 'Stuur naar een Fernandes-fan'.",
]
SPEC = [
    ([dict(k="photo", f="fe_0.jpg", w=440, h=560, x=480, y=290, rot=-3),
      dict(k="pill", t="WINKELTJE IN PARAMARIBO", x=480, y=590, at=(0, 0.5), fill=CHERRY, size=40, h=90,
           till=(1, 0.0)),
      dict(k="stamp", t="OUDER DAN FANTA", x=480, y=590, at=(1, 0.4), size=60)], False),
    ([dict(k="photo", f="fe_1.jpg", w=520, h=440, x=480, y=250),
      dict(k="text", t="Fernandes", x=480, y=590, size=130, at=(2, 0.3), col=CHERRY),
      dict(k="text", t="uit Suriname", x=480, y=690, size=38, font=XB, col=GREY, at=(2, 0.5))], False),
    ([dict(k="pill", t="1901", x=480, y=50, fill=INK, size=46, h=96),
      dict(k="photo", f="fe_2.jpg", w=520, h=320, x=480, y=240, rot=-2, at=(3, 0.2)),
      dict(k="name", t="Isaak Fernandes", sub="winkeltje in Paramaribo", w=460, x=480, y=450, size=42, at=(3, 0.4)),
      dict(k="name", t="Zoon Jule", sub="bottelt Coca-Cola in Suriname", w=520, x=480, y=600, size=42, at=(4, 0.3),
           fill=INK, fg=WHITE, rot=-2)], False),
    ([dict(k="pill", t="1939 · EIGEN FRISDRANK", x=480, y=60, fill=INK, size=42, h=92),
      dict(k="name", t="Cherry Bouquet", sub="de eerste smaak", w=440, x=270, y=250, size=46, at=(6, 0.1),
           fill=CHERRY, fg=WHITE, rot=-3),
      dict(k="pill", t="NOG STEEDS #1", x=270, y=400, at=(6, 0.6), fill=YEL, fg=INK, size=38, h=86),
      dict(k="name", t="Green Punch", sub="jaren vijftig", w=400, x=700, y=250, size=46, at=(7, 0.2), fill=GP,
           fg=WHITE, rot=3)], False),
    ([dict(k="pill", t="JAREN ZEVENTIG", x=480, y=80, fill=INK, size=46, h=96),
      dict(k="name", t="Suriname → Nederland", sub="officieel in de schappen", w=640, x=480, y=300, size=52,
           at=(8, 0.4), fill=CHERRY, fg=WHITE)], False),
    ([dict(k="name", t="Fernandes", sub="", w=360, x=250, y=140, size=48, at=(10, 0.0), fill=CHERRY, fg=WHITE),
      dict(k="count", to=1939, start=1900, fmt="{:.0f}", nl=False, x=250, y=320, size=120, at=(10, 0.2), dur=0.9, col=WHITE),
      dict(k="name", t="Fanta", sub="", w=360, x=710, y=140, size=48, at=(11, 0.0), fill=(255, 140, 0), fg=WHITE),
      dict(k="count", to=1940, start=1900, fmt="{:.0f}", nl=False, x=710, y=320, size=120, at=(11, 0.2), dur=0.9, col=WHITE),
      dict(k="stamp", t="OUDER", x=250, y=500, at=(12, 0.2), col=YEL, size=72),
      dict(k="text", t="familiemerk vs wereldmerk", x=480, y=650, size=40, font=XB, at=(12, 0.5))], True),
    ([dict(k="vote", at=(13, 0.15), at2=(13, 0.55), left=(["CHERRY"], ["Cherry", "Bouquet"]),
           right=(["GREEN"], ["Green", "Punch"]), lcol=CHERRY, rcol=GP),
      dict(k="pill", t="STUUR NAAR EEN FERNANDES-FAN", x=480, y=50, at=(14, 0.1), fill=CHERRY, size=36, h=86)],
     False),
]
ILL = make_ill(SPEC, S, P)


def cover(R):
    img = R.cover_base("OUDER DAN FANTA", ["Een winkeltje", "in Paramaribo."], "Het verhaal achter Fernandes")
    paste_layer(img, photo_card(P("fe_0.jpg"), 520, 680), 400, 1140, 1.0, -4)
    paste_layer(img, photo_card(P("fe_2.jpg"), 340, 260), 820, 1360, 1.0, 6)
    return img


SFX = auto_sfx(SPEC, S, 5)


def stage(R, i, t, t0):
    return _STAGE(R, i, t, t0)


_STAGE = stage_from(ILL)
R = Reel(HERE, "Fernandes", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=TIM[-1][1], sfx_cues=SFX,
         board=BOARD, twist_scene=5, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
