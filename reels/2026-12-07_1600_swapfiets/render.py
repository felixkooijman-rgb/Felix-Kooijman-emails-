"""De Zolderkamer – Reel: Swapfiets (studenten uit Delft → fietsabonnement → nooit winst). Gebruik: python3 render.py all"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from zkphoto import *  # noqa: E402,F401,F403
from zkgen import make_ill, auto_sfx  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, "Assets", "products", n)  # noqa: E731
SWAP = (0, 150, 220)

TEXT = [
    "Drie studenten ergerden zich aan hun brakke fietsen.",                          # 0
    "Dus begonnen ze een fietsabonnement.",                                          # 1
    "Dit is Swapfiets.",                                                             # 2
    "Martijn Obers, Dirk de Bruijn en Richard Burger studeren in Delft.",            # 3
    "Eind 2014 kopen ze hun eerste veertig fietsen.",                                # 4
    "Het idee: je betaalt per maand. Fiets kapot? Dan krijg je een andere.",         # 5
    "Herkenbaar aan die blauwe voorband.",                                           # 6
    "In één jaar groeien ze van honderdvijftig naar vijftigduizend klanten.",        # 7
    "In 2019 neemt Pon, het bedrijf achter Gazelle, de meerderheid over.",           # 8
    "Inmiddels meer dan tweehonderdtachtigduizend leden, in acht landen.",           # 9
    "Maar dan de twist.",                                                            # 10
    "Het doel was een miljoen klanten in 2025.",                                     # 11
    "Dat doel is losgelaten.",                                                       # 12
    "En Swapfiets heeft nog nooit winst gemaakt.",                                   # 13
    "Dus: is een fietsabonnement de toekomst? Of een dure hobby?",                   # 14
    "Tag iemand die op een Swapfiets rijdt.",                                        # 15
]
TIM = load_timings(HERE, TEXT)
SENT = [(a, b, s) for (a, b), s in zip(TIM, TEXT)]


def S(i, f=0.0):
    a, b = TIM[i]
    return a + (b - a) * f


SCENE_SENT = [0, 2, 3, 5, 7, 8, 10, 14]
STARTS = [0] + [max(0, S(i) - 0.3) for i in SCENE_SENT[1:]]
CHAPTERS = ["Begin", "Het idee", "Groei", "Twist"]
SCENE_CH = [0, 0, 0, 1, 2, 2, 3, 3]
SP = "Foto's: Wikimedia Commons (zie Sources.txt)"
SCENES = [
    dict(label="VAN BRAKKE FIETS NAAR ABONNEMENT", title="Brakke fietsen", src="Delta (TU Delft); Swapfiets"),
    dict(label="HET VERHAAL VAN", title="Swapfiets", src=SP),
    dict(label="01 · HET BEGIN", title="Drie Delftse studenten", src="Delta (TU Delft); Sprout"),
    dict(label="02 · HET IDEE", title="Kapot? Nieuwe fiets", src="Swapfiets; " + SP),
    dict(label="03 · DE GROEI", title="150 → 50.000", src="Sprout; Delta (TU Delft)"),
    dict(label="03 · DE GROEI", title="Pon stapt in", src="Pon Holdings; Swapfiets"),
    dict(label="04 · DE TWIST", title="Nooit winst", src="FD; Sprout; jaarcijfers Swapfiets", dark=True),
    dict(label="JOUW OORDEEL", title="Toekomst of hobby?", src=""),
]
BOARD = [
    "HOOK — Foto Swapfiets-vlag (Groningen), daarna Swapfiets met blauwe voorband; stempel 'BRAKKE FIETS'; pill 'FIETSABONNEMENT'.",
    "TITEL — Foto rij Swapfietsen; naam 'Swapfiets'.",
    "OPRICHTERS — Drie silhouetten + naamkaartjes Obers, De Bruijn, Burger; pill 'TU DELFT'; teller 40 fietsen (eind 2014).",
    "IDEE — Foto Swapfiets; pill 'PER MAAND'; pill 'KAPOT? NIEUWE FIETS'; pill 'BLAUWE VOORBAND'.",
    "GROEI — Teller 150 → 50.000 klanten in één jaar.",
    "PON — Naamkaart 'Pon (achter Gazelle)' + pill 'MEERDERHEID · 2019'; teller 280.000+ leden, pill '8 LANDEN'.",
    "TWIST — Donker; doel 1.000.000 in 2025; stempel 'LOSGELATEN'; stempel 'NOOIT WINST'.",
    "AFSLUITING — Kaarten SLIM vs HOBBY + 'Tag een Swapfietser'.",
]

SPEC = [
    ([dict(k="photo", f="swap_1.jpg", w=420, h=560, x=480, y=300, rot=-3, crop=(0.5, 0.45), till=(1, 0.0)),
      dict(k="stamp", t="BRAKKE FIETS", x=480, y=560, at=(0, 0.6), till=(1, 0.0)),
      dict(k="photo", f="swap_2.jpg", w=560, h=420, x=480, y=260, rot=2, at=(1, 0.0)),
      dict(k="pill", t="FIETSABONNEMENT", x=480, y=560, at=(1, 0.5), fill=SWAP, size=50, h=106)], False),
    ([dict(k="photo", f="swap_4.jpg", w=600, h=400, x=480, y=250),
      dict(k="text", t="Swapfiets", x=480, y=590, size=130, at=(2, 0.3)),
      dict(k="text", t="fietsabonnement uit Delft", x=480, y=690, size=38, font=XB, col=GREY, at=(2, 0.5))], False),
    ([dict(k="person", x=170, y=200, col=SWAP, at=(3, 0.0)),
      dict(k="name", t="Martijn Obers", sub="TU Delft", w=290, x=170, y=390, size=32, at=(3, 0.0)),
      dict(k="person", x=480, y=200, col=INK, at=(3, 0.3)),
      dict(k="name", t="Dirk de Bruijn", sub="TU Delft", w=290, x=480, y=390, size=32, at=(3, 0.3)),
      dict(k="person", x=790, y=200, col=BLUE, at=(3, 0.6)),
      dict(k="name", t="Richard Burger", sub="TU Delft", w=290, x=790, y=390, size=32, at=(3, 0.6)),
      dict(k="pill", t="EIND 2014", x=260, y=580, at=(4, 0.0), fill=INK, size=40, h=88),
      dict(k="count", to=40, x=660, y=560, size=120, at=(4, 0.4), dur=1.0, label="EERSTE FIETSEN")], False),
    ([dict(k="photo", f="swap_2.jpg", w=520, h=340, x=480, y=180, rot=-2),
      dict(k="pill", t="VAST BEDRAG PER MAAND", x=480, y=420, at=(5, 0.15), fill=INK, size=40, h=86),
      dict(k="pill", t="KAPOT? NIEUWE FIETS", x=480, y=520, at=(5, 0.6), fill=GRN, size=40, h=86),
      dict(k="pill", t="BLAUWE VOORBAND", x=480, y=620, at=(6, 0.2), fill=SWAP, size=42, h=90)], False),
    ([dict(k="text", t="IN ÉÉN JAAR", x=480, y=90, size=50, font=XB, col=GREY),
      dict(k="count", to=150, x=480, y=230, size=120, at=(7, 0.2), dur=0.8, label="KLANTEN"),
      dict(k="text", t="↓", x=480, y=380, size=80, at=(7, 0.5)),
      dict(k="count", to=50000, fmt="{:,.0f}", x=480, y=520, size=150, at=(7, 0.55), dur=1.4, label="KLANTEN",
           col=SWAP)], False),
    ([dict(k="name", t="Pon", sub="het bedrijf achter Gazelle", w=520, x=480, y=110, size=52, at=(8, 0.15)),
      dict(k="pill", t="MEERDERHEID · 2019", x=480, y=240, at=(8, 0.6), fill=INK, size=42, h=92),
      dict(k="count", to=280000, fmt="{:,.0f}", pre="", suf="+", x=480, y=440, size=130, at=(9, 0.1), dur=1.4,
           label="LEDEN", col=SWAP),
      dict(k="pill", t="8 LANDEN", x=480, y=650, at=(9, 0.7), fill=GRN, size=44, h=96)], False),
    ([dict(k="text", t="DOEL VOOR 2025", x=480, y=90, size=46, font=XB, col=(200, 200, 200), at=(11, 0.0)),
      dict(k="count", to=1000000, fmt="{:,.0f}", x=480, y=230, size=130, at=(11, 0.2), dur=1.2, label="KLANTEN",
           col=WHITE, lcol=(200, 200, 200)),
      dict(k="stamp", t="LOSGELATEN", x=480, y=260, at=(12, 0.2), col=YEL),
      dict(k="stamp", t="NOOIT WINST", x=480, y=560, at=(13, 0.4), size=78)], True),
    ([dict(k="vote", at=(14, 0.25), at2=(14, 0.65), left=(["SLIM"], ["de fiets van", "de toekomst"]),
           right=(["HOBBY"], ["te duur voor", "een fiets"])),
      dict(k="pill", t="TAG EEN SWAPFIETSER", x=480, y=50, at=(15, 0.1), fill=SWAP, size=42, h=92)], False),
]
ILL = make_ill(SPEC, S, P)


def cover(R):
    img = R.cover_base("FIETSABONNEMENT", ["Drie studenten.", "Brakke fietsen.", "Nooit winst."],
                       "Het verhaal achter Swapfiets")
    paste_layer(img, photo_card(P("swap_2.jpg"), 600, 520, crop=(0.4, 0.6)), 400, 1180, 1.0, -4)
    paste_layer(img, photo_card(P("swap_0.jpg"), 300, 400), 840, 1360, 1.0, 6)
    return img


SFX = auto_sfx(SPEC, S, 6)


def stage(R, i, t, t0):
    return _STAGE(R, i, t, t0)


_STAGE = stage_from(ILL)
R = Reel(HERE, "Swapfiets", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=TIM[-1][1], sfx_cues=SFX,
         board=BOARD, twist_scene=6, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
