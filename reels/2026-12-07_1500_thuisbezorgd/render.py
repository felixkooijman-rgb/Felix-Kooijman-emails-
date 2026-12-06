"""De Zolderkamer – Reel: Thuisbezorgd (student uit Enschede → miljarden → Groen stopt). Gebruik: python3 render.py all"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from zkphoto import *  # noqa: E402,F401,F403
from zkgen import make_ill, auto_sfx  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, "Assets", "products", n)  # noqa: E731
ORA = (255, 128, 0)

TEXT = [
    'Een student van eenentwintig begon een website om eten te bestellen.',  # 0
    'Vijfentwintig jaar later is die miljarden waard.',  # 1
    'Dit is Thuisbezorgd.',  # 2
    '2000, Enschede. Jitse Groen studeert aan de Universiteit Twente.',  # 3
    'Hij registreert de naam thuisbezorgd punt n l.',  # 4
    'Het idee: alle afhaalrestaurants van je stad op één website.',  # 5
    'Hij begint vanuit Enschede, als student.',  # 6
    'Thuisbezorgd groeit uit tot Just Eat Takeaway, een van de grootste bezorgbedrijven ter wereld.',  # 7
    'Maar dan de twist.',  # 8
    'In 2025 wordt het bedrijf overgenomen door een techinvesteerder.',  # 9
    'Voor vier komma één miljard euro.',  # 10
    'En Jitse Groen stopt, na vijfentwintig jaar.',  # 11
    'Dus: bestel jij nog via Thuisbezorgd? Of ben je overgestapt?',  # 12
    'Stuur dit naar die ene vriend die elke avond eten bestelt.',  # 13
]
TIM = load_timings(HERE, TEXT)
SENT = [(a, b, s) for (a, b), s in zip(TIM, TEXT)]


def S(i, f=0.0):
    a, b = TIM[i]
    return a + (b - a) * f


SCENE_SENT = [0, 2, 3, 5, 7, 8, 12]
STARTS = [0] + [max(0, S(i) - 0.3) for i in SCENE_SENT[1:]]
CHAPTERS = ["Begin", "Het idee", "Groei", "Twist"]
SCENE_CH = [0, 0, 0, 1, 2, 3, 3]
SP = "Foto's: Wikimedia Commons (zie Sources.txt)"
SCENES = [
    dict(label="VAN STUDENTENKAMER NAAR MILJARDEN", title="Eén student", src="1Twente; MT/Sprout"),
    dict(label="HET VERHAAL VAN", title="Thuisbezorgd", src=SP),
    dict(label="01 · HET BEGIN", title="Enschede, 2000", src="1Twente; MT/Sprout · " + SP),
    dict(label="02 · HET IDEE", title="Alles op één site", src="MT/Sprout; 1Twente"),
    dict(label="03 · DE GROEI", title="Just Eat Takeaway", src="Oost; " + SP),
    dict(label="04 · DE TWIST", title="€4,1 miljard", src="1Twente (2025)", dark=True),
    dict(label="JOUW OORDEEL", title="Bestel jij nog?", src=""),
]
BOARD = [
    "HOOK — Foto Thuisbezorgd-bezorgfiets; pill '21 JAAR · STUDENT'; teller 'MILJARDEN'.",
    "TITEL — Foto bezorger; naam 'Thuisbezorgd'.",
    "BEGIN — Foto Jitse Groen + naamkaart; pills 'ENSCHEDE · 2000', 'UNIVERSITEIT TWENTE'; kaart 'thuisbezorgd.nl'.",
    "IDEE — Grid van restaurant-kaartjes die op één scherm landen; pill 'ALLES OP ÉÉN WEBSITE'; pill 'NOG STUDENT'.",
    "GROEI — Foto bezorgfiets + kaart 'Just Eat Takeaway'; pill 'EEN VAN DE GROOTSTE TER WERELD'.",
    "TWIST — Donker; pill 'TECHINVESTEERDER · 2025'; teller €4,1 mld; stempel 'GROEN STOPT · NA 25 JAAR'.",
    "AFSLUITING — Kaarten NOG STEEDS vs OVERGESTAPT + 'Stuur naar die ene vriend'.",
]
SPEC = [
    ([dict(k="photo", f="tb_1.jpg", w=580, h=440, x=480, y=280, rot=-3, crop=(0.5, 0.5)),
      dict(k="pill", t="21 JAAR · STUDENT", x=480, y=600, at=(0, 0.2), fill=INK, size=46, h=100, till=(1, 0.0)),
      dict(k="pill", t="NU MILJARDEN WAARD", x=480, y=600, at=(1, 0.3), fill=ORA, size=46, h=100)], False),
    ([dict(k="photo", f="tb_0.jpg", w=420, h=440, x=480, y=240, crop=(0.5, 0.35)),
      dict(k="text", t="Thuisbezorgd", x=480, y=580, size=110, at=(2, 0.3)),
      dict(k="text", t="begonnen in Enschede", x=480, y=680, size=38, font=XB, col=GREY, at=(2, 0.5))], False),
    ([dict(k="photo", f="tb_3.jpg", w=330, h=440, x=250, y=260, rot=-3, crop=(0.5, 0.3)),
      dict(k="name", t="Jitse Groen", sub="oprichter", w=330, x=250, y=520, size=40, at=(3, 0.4)),
      dict(k="pill", t="ENSCHEDE · 2000", x=700, y=150, at=(3, 0.0), fill=INK, size=40, h=88),
      dict(k="pill", t="UNIVERSITEIT TWENTE", x=700, y=260, at=(3, 0.5), fill=BLUE, size=34, h=80),
      dict(k="name", t="thuisbezorgd.nl", sub="domein geregistreerd", w=400, x=700, y=420, size=40, at=(4, 0.3),
           fill=ORA, fg=WHITE)], False),
    ([dict(k="name", t="Pizzeria", sub="", w=260, x=180, y=110, size=34, at=(5, 0.25)),
      dict(k="name", t="Chinees", sub="", w=260, x=480, y=110, size=34, at=(5, 0.35)),
      dict(k="name", t="Shoarma", sub="", w=260, x=780, y=110, size=34, at=(5, 0.45)),
      dict(k="name", t="Sushi", sub="", w=260, x=330, y=250, size=34, at=(5, 0.55)),
      dict(k="name", t="Snackbar", sub="", w=260, x=630, y=250, size=34, at=(5, 0.65)),
      dict(k="pill", t="ALLES OP ÉÉN WEBSITE", x=480, y=420, at=(5, 0.8), fill=ORA, size=46, h=100),
      dict(k="pill", t="NOG GEWOON STUDENT", x=480, y=560, at=(6, 0.3), fill=INK, size=40, h=88)], False),
    ([dict(k="photo", f="tb_2.jpg", w=560, h=400, x=480, y=220, rot=2),
      dict(k="name", t="Just Eat Takeaway", sub="Thuisbezorgd, Lieferando, Just Eat …", w=600, x=480, y=500,
           size=50, at=(7, 0.3), fill=INK, fg=WHITE),
      dict(k="pill", t="EEN VAN DE GROOTSTE TER WERELD", x=480, y=650, at=(7, 0.7), fill=ORA, size=34, h=80)],
     False),
    ([dict(k="pill", t="TECHINVESTEERDER · 2025", x=480, y=80, at=(9, 0.2), fill=WHITE, fg=INK, size=40, h=88),
      dict(k="count", to=4.1, fmt="{:.1f}", pre="€", suf=" mld", x=480, y=270, size=150, at=(10, 0.0), dur=1.2,
           label="OVERNAMESOM", col=WHITE, lcol=(200, 200, 200)),
      dict(k="stamp", t="GROEN STOPT", x=480, y=520, at=(11, 0.25), size=76),
      dict(k="text", t="na 25 jaar", x=480, y=640, size=44, font=XB, at=(11, 0.6))], True),
    ([dict(k="vote", at=(12, 0.2), at2=(12, 0.6), left=(["JA"], ["nog steeds", "Thuisbezorgd"]),
           right=(["NEE"], ["overgestapt"])),
      dict(k="pill", t="STUUR NAAR DIE ENE VRIEND", x=480, y=50, at=(13, 0.1), fill=ORA, size=38, h=88)], False),
]
ILL = make_ill(SPEC, S, P)


def cover(R):
    img = R.cover_base("€4,1 MILJARD", ["Eén student.", "Eén website.", "Miljarden."], "Het verhaal achter Thuisbezorgd")
    paste_layer(img, photo_card(P("tb_1.jpg"), 640, 500), 420, 1180, 1.0, -4)
    paste_layer(img, photo_card(P("tb_3.jpg"), 300, 380, crop=(0.5, 0.3)), 830, 1330, 1.0, 6)
    return img


SFX = auto_sfx(SPEC, S, 5)


def stage(R, i, t, t0):
    return _STAGE(R, i, t, t0)


_STAGE = stage_from(ILL)
R = Reel(HERE, "Thuisbezorgd", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=TIM[-1][1], sfx_cues=SFX,
         board=BOARD, twist_scene=5, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
