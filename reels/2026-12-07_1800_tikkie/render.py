"""De Zolderkamer – Reel: Tikkie (bank-experiment → werkwoord → €7,4 miljard). Gebruik: python3 render.py all"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from zkphoto import *  # noqa: E402,F401,F403
from zkgen import make_ill, auto_sfx  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, "Assets", "products", n)  # noqa: E731
TK = (80, 40, 160)
WA = (37, 211, 102)

TEXT = [
    'Je hebt het vast deze week nog gezegd: ik stuur je een tikkie.',  # 0
    'Maar Tikkie is gemaakt door een bank.',  # 1
    'Dit is Tikkie.',  # 2
    '2016. Een klein team binnen ABN AMRO.',  # 3
    'Het probleem: geld terugvragen van vrienden is ongemakkelijk.',  # 4
    'De oplossing: een betaalverzoek via WhatsApp.',  # 5
    'Een jaar later: een miljoen gebruikers.',  # 6
    'Vijf jaar later: zeven miljoen.',  # 7
    'En Tikkie wordt een werkwoord.',  # 8
    'Maar dan de twist.',  # 9
    'In 2024 gaat er zeven komma vier miljard euro via Tikkie.',  # 10
    'In één jaar.',  # 11
    'Honderdzevenenvijftig miljoen betaalverzoeken.',  # 12
    'Dus: ben jij degene die tikkies stuurt? Of degene die ze vergeet te betalen?',  # 13
    'Stuur dit naar iemand die jou nog een tikkie schuldig is.',  # 14
]
TIM = load_timings(HERE, TEXT)
SENT = [(a, b, s) for (a, b), s in zip(TIM, TEXT)]


def S(i, f=0.0):
    a, b = TIM[i]
    return a + (b - a) * f


SCENE_SENT = [0, 2, 3, 5, 6, 9, 13]
STARTS = [0] + [max(0, S(i) - 0.3) for i in SCENE_SENT[1:]]
CHAPTERS = ["Begin", "Het idee", "Groei", "Twist"]
SCENE_CH = [0, 0, 0, 1, 2, 3, 3]
SP = "Foto's: Wikimedia Commons (zie Sources.txt)"
SCENES = [
    dict(label="VAN BANK-EXPERIMENT NAAR WERKWOORD", title="Ik stuur je een tikkie", src="iloveyourbrand; Tikkie"),
    dict(label="HET VERHAAL VAN", title="Tikkie", src=SP),
    dict(label="01 · HET BEGIN", title="Een team binnen de bank", src="Tikkie, 'Over Tikkie'; " + SP),
    dict(label="02 · HET IDEE", title="Via WhatsApp", src="Tikkie; iloveyourbrand"),
    dict(label="03 · DE GROEI", title="Een werkwoord", src="Computable; Foodclicks; iloveyourbrand"),
    dict(label="04 · DE TWIST", title="€7,4 miljard", src="ABN AMRO (2025)", dark=True),
    dict(label="JOUW OORDEEL", title="Sturen of vergeten?", src=""),
]
BOARD = [
    "HOOK — Chatballon 'Ik stuur je een tikkie'; daarna pill 'GEMAAKT DOOR EEN BANK' + foto ABN AMRO.",
    "TITEL — Foto Tikkie in het echt; naam 'Tikkie'.",
    "BEGIN — Pill '2016'; foto ABN AMRO-kantoor; kaart 'klein team binnen ABN AMRO'.",
    "IDEE — Stempel 'ONGEMAKKELIJK'; chatballonnen WhatsApp met betaalverzoek.",
    "GROEI — Tellers 1 mln (na 1 jaar) en 7 mln (na 5 jaar); kaart 'tikkie (ww.)'.",
    "TWIST — Donker; teller €7,4 mld in 2024; pill 'IN ÉÉN JAAR'; teller 157 mln betaalverzoeken.",
    "AFSLUITING — Kaarten STUREN vs VERGETEN + 'Stuur naar wie je nog een tikkie schuldig is'.",
]
SPEC = [
    ([dict(k="name", t="Ik stuur je een tikkie", sub="WhatsApp · zojuist", w=620, x=520, y=180, size=46, fill=WA,
           fg=WHITE, rot=-2),
      dict(k="name", t="Haha oké…", sub="", w=320, x=300, y=330, size=40, at=(0, 0.6), rot=2),
      dict(k="pill", t="GEMAAKT DOOR EEN BANK", x=480, y=520, at=(1, 0.3), fill=TK, size=46, h=100)], False),
    ([dict(k="photo", f="tk_0.jpg", w=460, h=540, x=480, y=280, crop=(0.5, 0.5)),
      dict(k="text", t="Tikkie", x=480, y=620, size=130, at=(2, 0.3), col=TK),
      dict(k="text", t="sinds 2016", x=480, y=715, size=38, font=XB, col=GREY, at=(2, 0.5))], False),
    ([dict(k="pill", t="2016", x=480, y=60, fill=INK, size=46, h=96),
      dict(k="photo", f="tk_1.jpg", w=560, h=380, x=480, y=300, rot=-2, at=(3, 0.2)),
      dict(k="name", t="Klein team binnen ABN AMRO", sub="een experiment", w=620, x=480, y=560, size=42,
           at=(3, 0.5), fill=(0, 133, 125), fg=WHITE)], False),
    ([dict(k="stamp", t="ONGEMAKKELIJK", x=480, y=110, at=(4, 0.5), size=60, till=(5, 0.0)),
      dict(k="name", t="Eh… je moet me nog €12,50", sub="", w=600, x=430, y=110, size=38, at=(4, 0.1), till=(5, 0.0)),
      dict(k="name", t="Betaalverzoek · €12,50", sub="tik om te betalen", w=600, x=520, y=260, size=44, fill=WA,
           fg=WHITE, at=(5, 0.3), rot=-2),
      dict(k="pill", t="VIA WHATSAPP", x=480, y=470, at=(5, 0.6), fill=TK, size=46, h=100)], False),
    ([dict(k="count", to=1, fmt="{:.0f}", suf=" mln", x=260, y=170, size=120, at=(6, 0.2), dur=0.8,
           label="NA 1 JAAR"),
      dict(k="count", to=7, fmt="{:.0f}", suf=" mln", x=700, y=170, size=120, at=(7, 0.2), dur=1.0,
           label="NA 5 JAAR", col=TK),
      dict(k="name", t="tikkie (ww.)", sub="ik tikkie je, jij tikkiet mij", w=560, x=480, y=500, size=56,
           at=(8, 0.3), fill=INK, fg=WHITE, rot=-2)], False),
    ([dict(k="pill", t="2024", x=480, y=60, at=(10, 0.0), fill=WHITE, fg=INK, size=46, h=96),
      dict(k="count", to=7.4, fmt="{:.1f}", pre="€", suf=" mld", x=480, y=220, size=150, at=(10, 0.3), dur=1.2,
           label="VIA TIKKIE", col=WHITE, lcol=(200, 200, 200)),
      dict(k="pill", t="IN ÉÉN JAAR", x=480, y=410, at=(11, 0.1), fill=YEL, fg=INK, size=44, h=96),
      dict(k="count", to=157, fmt="{:.0f}", suf=" mln", x=480, y=560, size=110, at=(12, 0.1), dur=1.0,
           label="BETAALVERZOEKEN", col=(190, 160, 255), lcol=(200, 200, 200))], True),
    ([dict(k="vote", at=(13, 0.2), at2=(13, 0.6), left=(["STUREN"], ["ik stuur", "de tikkies"]),
           right=(["VERGETEN"], ["ik vergeet", "te betalen"])),
      dict(k="pill", t="STUUR NAAR JE SCHULDENAAR", x=480, y=50, at=(14, 0.1), fill=TK, size=38, h=88)], False),
]
ILL = make_ill(SPEC, S, P)


def cover(R):
    img = R.cover_base("€7,4 MILJARD", ["Ik stuur je", "een tikkie."], "Het verhaal achter Tikkie")
    paste_layer(img, photo_card(P("tk_0.jpg"), 520, 640), 400, 1130, 1.0, -4)
    paste_layer(img, photo_card(P("tk_1.jpg"), 340, 260), 820, 1340, 1.0, 6)
    return img


SFX = auto_sfx(SPEC, S, 5)


def stage(R, i, t, t0):
    return _STAGE(R, i, t, t0)


_STAGE = stage_from(ILL)
R = Reel(HERE, "Tikkie", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=TIM[-1][1], sfx_cues=SFX,
         board=BOARD, twist_scene=5, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
