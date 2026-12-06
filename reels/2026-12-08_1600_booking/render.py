"""De Zolderkamer – Reel: Booking.com (Twentse student → server onder bureau → Priceline). Gebruik: python3 render.py all"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from zkphoto import *  # noqa: E402,F401,F403
from zkgen import make_ill, auto_sfx  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, "Assets", "products", n)  # noqa: E731
BKB = (0, 53, 128)

TEXT = [
    'Een jongen uit Twente startte een website, met de server onder zijn bureau.',  # 0
    'Nu boeken miljoenen mensen er hun vakantie.',  # 1
    'Dit is Booking punt com.',  # 2
    '1996. Geert-Jan Bruinsma is net afgestudeerd aan de Universiteit Twente.',  # 3
    'Samen met een stagiair bouwt hij Bookings punt n l.',  # 4
    'Hotels boeken via internet.',  # 5
    'Maar in 2005 zit het bedrijf krap bij kas.',  # 6
    'Er ligt een rekening van Google die betaald moet worden.',  # 7
    'Maar dan de twist.',  # 8
    'Het Amerikaanse Priceline koopt het bedrijf.',  # 9
    'Voor honderddrieëndertig miljoen dollar.',  # 10
    'Samen met ActiveHotels wordt het Booking punt com.',  # 11
    'Een website uit Twente, nu wereldwijd bekend.',  # 12
    'Dus: boek jij je vakantie via Booking? Of zoek je liever zelf?',  # 13
    'Tag degene met wie je deze zomer op vakantie gaat.',  # 14
]
TIM = load_timings(HERE, TEXT)
SENT = [(a, b, s) for (a, b), s in zip(TIM, TEXT)]


def S(i, f=0.0):
    a, b = TIM[i]
    return a + (b - a) * f


SCENE_SENT = [0, 2, 3, 6, 8, 13]
STARTS = [0] + [max(0, S(i) - 0.3) for i in SCENE_SENT[1:]]
CHAPTERS = ["Begin", "Krap bij kas", "Twist"]
SCENE_CH = [0, 0, 0, 1, 2, 2]
SP = "Foto's: Wikimedia Commons (zie Sources.txt)"
SCENES = [
    dict(label="VAN TWENTE NAAR DE WERELD", title="Server onder het bureau", src="UT-canon (Universiteit Twente)"),
    dict(label="HET VERHAAL VAN", title="Booking.com", src=SP),
    dict(label="01 · HET BEGIN", title="Twente, 1996", src="UT-canon (Universiteit Twente)"),
    dict(label="02 · KRAP BIJ KAS", title="De Google-rekening", src="UT-canon (Universiteit Twente)"),
    dict(label="03 · DE TWIST", title="Priceline koopt", src="Wikipedia (Booking.com); UT-canon", dark=True),
    dict(label="JOUW OORDEEL", title="Booking of zelf?", src=""),
]
BOARD = [
    "HOOK — Bureau met server eronder (illustratie); daarna foto Booking.com-kantoor Amsterdam; pill 'MILJOENEN BOEKINGEN'.",
    "TITEL — Foto Booking.com-gebouw; naam 'Booking.com'.",
    "BEGIN — Silhouet + naamkaart Geert-Jan Bruinsma; pill '1996 · UNIVERSITEIT TWENTE'; + stagiair; kaart 'Bookings.nl'.",
    "KRAP — Pill '2005'; factuurkaart 'GOOGLE · TE BETALEN'; stempel 'KRAP BIJ KAS'.",
    "TWIST — Donker; kaart 'Priceline'; teller $133 mln; kaart 'Bookings + ActiveHotels = Booking.com'.",
    "AFSLUITING — Kaarten BOOKING vs ZELF ZOEKEN + 'Tag je reismaatje'.",
]
SPEC = [
    ([dict(k="name", t="SERVER", sub="onder het bureau", w=300, x=480, y=420, size=44, fill=INK, fg=WHITE,
           till=(1, 0.0)),
      dict(k="name", t="BUREAU", sub="Twente · 1996", w=640, x=480, y=240, size=50, at=(0, 0.1), till=(1, 0.0)),
      dict(k="photo", f="bk_1.jpg", w=580, h=420, x=480, y=250, rot=2, at=(1, 0.0)),
      dict(k="pill", t="MILJOENEN BOEKINGEN", x=480, y=570, at=(1, 0.4), fill=BKB, size=46, h=100)], False),
    ([dict(k="photo", f="bk_0.jpg", w=470, h=520, x=480, y=270, crop=(0.5, 0.5)),
      dict(k="text", t="Booking.com", x=480, y=610, size=110, at=(2, 0.3), col=BKB),
      dict(k="text", t="begonnen in Twente", x=480, y=705, size=38, font=XB, col=GREY, at=(2, 0.5))], False),
    ([dict(k="person", x=250, y=170, col=BKB, at=(3, 0.15)),
      dict(k="name", t="Geert-Jan Bruinsma", sub="net afgestudeerd · UT", w=380, x=250, y=360, size=34, at=(3, 0.3)),
      dict(k="pill", t="1996", x=250, y=480, at=(3, 0.0), fill=INK, size=46, h=96),
      dict(k="person", x=710, y=170, col=GREY, s=0.7, at=(4, 0.1)),
      dict(k="name", t="+ een stagiair", sub="", w=320, x=710, y=350, size=38, at=(4, 0.2)),
      dict(k="name", t="Bookings.nl", sub="hotels boeken via internet", w=520, x=480, y=590, size=52, at=(4, 0.6),
           fill=BKB, fg=WHITE)], False),
    ([dict(k="pill", t="2005", x=480, y=70, fill=INK, size=46, h=96),
      dict(k="stamp", t="KRAP BIJ KAS", x=480, y=230, at=(6, 0.5), size=70),
      dict(k="name", t="FACTUUR · GOOGLE", sub="moet betaald worden", w=520, x=480, y=480, size=46, at=(7, 0.2),
           rot=-3)], False),
    ([dict(k="name", t="Priceline", sub="Amerikaans", w=440, x=480, y=90, size=56, at=(9, 0.2)),
      dict(k="count", to=133, fmt="{:.0f}", pre="$", suf=" mln", x=480, y=300, size=140, at=(10, 0.0), dur=1.2,
           label="OVERNAMESOM · 2005", col=WHITE, lcol=(200, 200, 200)),
      dict(k="name", t="+ ActiveHotels = Booking.com", sub="", w=700, x=480, y=560, size=44, at=(11, 0.4),
           fill=BKB, fg=WHITE),
      dict(k="pill", t="UIT TWENTE · NU WERELDWIJD", x=480, y=680, at=(12, 0.3), fill=WHITE, fg=INK, size=34, h=80)],
     True),
    ([dict(k="vote", at=(13, 0.25), at2=(13, 0.65), left=(["BOOKING"], ["makkelijk", "en snel"]),
           right=(["ZELF"], ["ik zoek", "liever zelf"])),
      dict(k="pill", t="TAG JE REISMAATJE", x=480, y=50, at=(14, 0.0), fill=BKB, size=42, h=92)], False),
]
ILL = make_ill(SPEC, S, P)


def cover(R):
    img = R.cover_base("$133 MILJOEN", ["Een server", "onder zijn", "bureau."], "Het verhaal achter Booking.com")
    paste_layer(img, photo_card(P("bk_0.jpg"), 560, 660), 400, 1190, 1.0, -4)
    paste_layer(img, photo_card(P("bk_2.jpg"), 260, 460, crop=(0.5, 0.3)), 840, 1310, 1.0, 6)
    return img


SFX = auto_sfx(SPEC, S, 4)


def stage(R, i, t, t0):
    return _STAGE(R, i, t, t0)


_STAGE = stage_from(ILL)
R = Reel(HERE, "Booking.com", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=TIM[-1][1], sfx_cues=SFX,
         board=BOARD, twist_scene=4, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
