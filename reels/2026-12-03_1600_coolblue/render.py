"""De Zolderkamer – Reel: Coolblue (honderden webshops weggegooid). Gebruik: python3 render.py all"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_engine"))
from zk import *  # noqa: E402,F401,F403
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CB = (0, 144, 227)        # helder blauw (eigen keuze, geen logo)
CB_D = (0, 98, 170)

SENT = [
    (0.00, 3.50, "Dit bedrijf had ooit meer dan 300 webwinkels."),
    (3.94, 5.30, "En gooide ze allemaal weg."),
    (6.05, 8.15, "Rotterdam, 1999."),
    (8.82, 11.13, "Pieter Zwart begint met twee vrienden een webshop."),
    (11.51, 12.78, "Vanuit zijn studentenkamer."),
    (13.47, 14.02, "De eerste:"),
    (14.49, 16.15, "mp3man.nl."),
    (16.52, 18.16, "Alleen maar mp3-spelers."),
    (18.87, 19.40, "Het werkt."),
    (19.71, 21.15, "Dus komt er nog een winkel."),
    (21.54, 22.29, "PDAshop."),
    (22.74, 23.29, "En nog één."),
    (23.70, 24.42, "En nog één."),
    (24.99, 27.27, "Voor bijna elk product een eigen webshop."),
    (27.70, 30.24, "Uiteindelijk zijn het er meer dan 300."),
    (30.86, 32.48, "Allemaal met dezelfde belofte:"),
    (33.03, 34.35, "alles voor een glimlach."),
    (35.21, 35.69, "Maar dan,"),
    (36.03, 37.12, "in 2018:"),
    (37.67, 38.60, "alles gaat dicht."),
    (39.24, 41.29, "Alle winkels verhuizen naar één adres:"),
    (41.72, 42.85, "coolblue.nl."),
    (43.54, 43.98, "De reden?"),
    (44.50, 47.61, "Klanten moeten alles makkelijker kunnen vinden, onder één naam."),
    (48.29, 49.77, "En Coolblue blijft groeien."),
    (50.17, 52.85, "In 2025 haalt het een recordomzet:"),
    (53.12, 55.52, "ruim €2,5 miljard."),
    (56.22, 57.52, "Maar er is een addertje."),
    (57.95, 61.49, "Het bedrijfsresultaat daalde juist, met bijna 12 procent."),
    (62.27, 63.95, "Honderden webshops weggooien."),
    (64.37, 65.23, "Geniale zet?"),
    (65.66, 67.12, "Of had jij ze gehouden?"),
]
STARTS = [0, 5.7, 12.9, 18.5, 24.7, 30.6, 34.8, 43.2, 47.9, 55.9, 61.9]
CHAPTERS = ["Begin", "Webshops", "300+", "2018", "Omzet", "Addertje"]
SCENE_CH = [0, 0, 1, 1, 2, 2, 3, 3, 4, 5, 5]
SCENES = [
    dict(label="WAARGEBEURD", title="300 webshops. Allemaal weg.", src="AVROTROS Radar; RetailDetail (2018)"),
    dict(label="01 · HET BEGIN", title="Rotterdam, 1999", src="aboutcoolblue.com (geschiedenis)"),
    dict(label="02 · DE EERSTE SHOP", title="Alleen maar mp3-spelers", src="aboutcoolblue.com; Wikipedia"),
    dict(label="02 · DE WEBSHOPS", title="En nog één. En nog één.", src="aboutcoolblue.com"),
    dict(label="03 · 300+", title="Voor elk product een eigen winkel", src="Emerce; mtsprout (2018)"),
    dict(label="03 · 300+", title="Eén belofte", src="Coolblue"),
    dict(label="04 · 2018", title="Alles gaat dicht", src="RetailDetail, juni 2018", dark=True),
    dict(label="04 · 2018", title="De reden", src="RetailDetail, juni 2018", dark=True),
    dict(label="05 · DE OMZET", title="Record na record", src="Coolblue; Dutch IT Channel (feb. 2025)"),
    dict(label="06 · HET ADDERTJE", title="Maar de winst?", src="nieuws.nl / ANP, feb. 2026"),
    dict(label="JOUW OORDEEL", title="Geniale zet of fout?", src=""),
]
BOARD = [
    "HOOK — Raster van 300 mini-webshops vult het beeld; bij 'gooide ze allemaal weg' worden ze in een prullenbak geveegd.",
    "BEGIN — Getekende studentenkamer: bureau, oude monitor, raam; kalenderblad '1999' en drie poppetjes.",
    "EERSTE SHOP — Browservenster 'mp3man.nl' schuift in; getekende mp3-speler met oortjes.",
    "MEER SHOPS — Vensters stapelen: pdashop.nl, dan steeds meer kopieën (pop-geluidjes).",
    "300+ — Teller 0 → 300+ en raster van mini-webshops dat volloopt.",
    "BELOFTE — Grote glimlach-icoon met de slogan 'Alles voor een glimlach'.",
    "2018 — Rode flits, donker beeld; alle vensters schuiven samen tot één groot venster 'coolblue.nl'.",
    "REDEN — Eén zoekbalk 'Zoek in alles…' met vergrootglas; pil 'Eén naam'.",
    "OMZET — Staafgrafiek 2024 (€2,46 mld) vs 2025 (€2,56 mld), teller loopt op.",
    "ADDERTJE — Resultaat (ebitda) €97,8 mln → €86,5 mln, rode pijl −11,6%.",
    "AFSLUITING — Kaarten GENIAAL vs HAD IK GEHOUDEN + 'Wat vind jij?'.",
]


# ---------------------------------------------------------------- illustraties
def browser(w, h, url, body=None, accent=CB):
    card, pad = shadow_card(w, h, 22, WHITE, shadow=14)
    d = ImageDraw.Draw(card)
    ox, oy = pad, pad
    d.rounded_rectangle((ox, oy, ox + w, oy + 64), 22, fill=(232, 226, 218))
    d.rectangle((ox, oy + 40, ox + w, oy + 64), fill=(232, 226, 218))
    for k, c in enumerate([(236, 96, 86), (245, 190, 80), (98, 196, 98)]):
        d.ellipse((ox + 22 + k * 32, oy + 20, ox + 44 + k * 32, oy + 42), fill=c)
    rrect(d, (ox + 130, oy + 14, ox + w - 24, oy + 50), 18, fill=WHITE)
    fs = 30 if w > 500 else 20
    draw_text(d, (ox + 150, oy + 32), url, font(SEMI, fs), INK, "lm")
    d.rectangle((ox, oy + 64, ox + w, oy + 64 + 50), fill=accent)
    if body:
        body(d, ox, oy + 114, w, h - 114)
    return card


_mini = {}


def mini_shop(k):
    key = k % 6
    if key not in _mini:
        im = Image.new("RGBA", (56, 46), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 55, 45), 7, fill=WHITE, outline=(200, 190, 180), width=2)
        d.rectangle((2, 2, 53, 12), fill=[CB, CB_D, (0, 120, 200), CB, (0, 160, 230), CB_D][key])
        d.rectangle((8, 20, 26, 38), fill=(214, 206, 196))
        d.rectangle((32, 22, 48, 26), fill=(214, 206, 196))
        d.rectangle((32, 31, 44, 35), fill=(214, 206, 196))
        _mini[key] = im
    return _mini[key]


def grid_shops(n_lit, cols=13, rows=10, sweep=0.0, size=(56, 46), gap=10):
    W2 = cols * (size[0] + gap)
    H2 = rows * (size[1] + gap)
    im = Image.new("RGBA", (W2 + 40, H2 + 400), (0, 0, 0, 0))
    for k in range(min(n_lit, cols * rows)):
        i, j = k % cols, k // cols
        x, y = 20 + i * (size[0] + gap), j * (size[1] + gap)
        if sweep > 0:
            delay = (i + j) / (cols + rows)
            q = ease_in_out(clamp((sweep - delay * 0.5) / 0.5))
            x = lerp(x, W2 / 2, q)
            y = lerp(y, H2 + 260, q)
            if q >= 0.98:
                continue
        im.alpha_composite(mini_shop(k), (int(x), int(y)))
    return im


def trash_bin():
    im = Image.new("RGBA", (220, 240), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 40, 200, 236), 18, fill=INK)
    d.rounded_rectangle((0, 10, 220, 46), 12, fill=(60, 52, 48))
    d.rectangle((90, 0, 130, 16), fill=(60, 52, 48))
    for x in (65, 110, 155):
        d.line([(x, 70), (x, 210)], fill=(80, 70, 66), width=10)
    return im


def ill_hook(R, t0, t):
    T = R.T
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    n = int(104 * ease_out(prog(t, t0 + 0.1, 2.6)))
    sw = prog(t, T(3.94), 1.2)
    g = grid_shops(n, rows=8, sweep=sw)
    im.alpha_composite(g, (int(480 - g.width / 2), 0))
    if sw > 0:
        b = trash_bin()
        q = back_out(prog(t, T(3.6), 0.4))
        if q > 0:
            bb = b.resize((max(1, int(b.width * q)), max(1, int(b.height * q))))
            im.alpha_composite(bb, (int(480 - bb.width / 2), int(750 - bb.height)))
    return im


def person(d, cx, cy, col, s=1.0):
    d.ellipse((cx - 34 * s, cy - 150 * s, cx + 34 * s, cy - 82 * s), fill=col)
    d.rounded_rectangle((cx - 52 * s, cy - 74 * s, cx + 52 * s, cy + 40 * s), int(30 * s), fill=col)


def ill_room(R, t0, t):
    im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # muur + vloer
    d.rounded_rectangle((40, 0, 920, 640), 36, fill=(232, 214, 190))
    d.rectangle((40, 520, 920, 640), fill=(196, 160, 120))
    # raam met skyline
    d.rounded_rectangle((90, 60, 380, 300), 16, fill=(150, 196, 226))
    for k, (x, h) in enumerate([(110, 120), (160, 170), (215, 90), (260, 150), (320, 110)]):
        d.rectangle((x, 300 - h, x + 40, 300), fill=(90, 120, 150))
    d.line([(235, 60), (235, 300)], fill=(232, 214, 190), width=10)
    d.line([(90, 180), (380, 180)], fill=(232, 214, 190), width=10)
    # kalender
    p = back_out(prog(t, R.T(6.05), 0.4))
    if p > 0:
        rrect(d, (720, 70 - 30 * (1 - p), 880, 250 - 30 * (1 - p)), 14, fill=WHITE)
        d.rectangle((720, 70 - 30 * (1 - p), 880, 116 - 30 * (1 - p)), fill=RED)
        draw_text(d, (800, 190 - 30 * (1 - p)), "1999", font(BLACK, 50), INK, "mm")
    # bureau + monitor
    d.rectangle((430, 400, 900, 430), fill=(120, 80, 50))
    d.rectangle((450, 430, 470, 600), fill=(120, 80, 50))
    d.rectangle((860, 430, 880, 600), fill=(120, 80, 50))
    d.rounded_rectangle((540, 230, 790, 400), 14, fill=(214, 206, 190))
    d.rounded_rectangle((560, 248, 770, 370), 8, fill=(30, 60, 90))
    if t > R.T(8.9):
        draw_text(d, (665, 309), "webshop.nl", font(XB, 26), (140, 220, 255), "mm")
    # drie vrienden
    for k, (x, c) in enumerate([(180, CB), (300, INK), (420, RED)]):
        q = back_out(prog(t, R.T(8.9) + k * 0.25, 0.4))
        if q > 0:
            person(d, x, 620 - 40 * (1 - q), c, 0.9)
    return im


def mp3_player():
    im = Image.new("RGBA", (300, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 20, 260, 400), 40, fill=(210, 214, 220))
    d.rounded_rectangle((70, 50, 230, 190), 12, fill=(30, 60, 90))
    draw_text(d, (150, 120), "♪ 128 kbps", font(SEMI, 22), (140, 220, 255), "mm")
    d.ellipse((85, 220, 215, 350), fill=WHITE)
    d.ellipse((125, 260, 175, 310), fill=(210, 214, 220))
    d.line([(150, 20), (150, 0)], fill=INK, width=6)
    return im


def ill_mp3(R, t0, t):
    im = Image.new("RGBA", (960, 800), (0, 0, 0, 0))
    q = back_out(prog(t, R.T(14.49), 0.45))

    def body(d, x, y, w, h):
        draw_text(d, (x + 40, y + 40), "MP3-SPELERS", font(BLACK, 48), INK)
        for k in range(3):
            rrect(d, (x + 40 + k * 190, y + 120, x + 200 + k * 190, y + 300), 14, fill=(236, 230, 222))
            rrect(d, (x + 70 + k * 190, y + 318, x + 170 + k * 190, y + 342), 12, fill=(214, 206, 196))
    if q > 0:
        b = browser(680, 560, "mp3man.nl", body)
        im.alpha_composite(b.resize((max(1, int(b.width * min(q, 1.05))), max(1, int(b.height * min(q, 1.05))))),
                           (int(440 - b.width * min(q, 1.05) / 2), 20))
    p = back_out(prog(t, R.T(16.52), 0.45))
    if p > 0:
        m = mp3_player()
        m = m.rotate(-12 + 4 * math.sin(t * 2), expand=True, resample=Image.BICUBIC)
        im.alpha_composite(m.resize((int(m.width * p * 0.9) or 1, int(m.height * p * 0.9) or 1)), (640, 330))
    return im


def ill_multiply(R, t0, t):
    im = Image.new("RGBA", (960, 820), (0, 0, 0, 0))
    urls = [("mp3shop.nl", 0), ("pdashop.nl", R.T(21.54)), ("…shop.nl", R.T(22.74)), ("…shop.nl", R.T(23.70)),
            ("…shop.nl", R.T(24.0)), ("…shop.nl", R.T(24.2))]
    for k, (u, ts) in enumerate(urls):
        q = back_out(prog(t, max(t0, ts), 0.35))
        if q <= 0:
            continue
        b = browser(520, 330, u, None, accent=[CB, CB_D, (0, 120, 200)][k % 3])
        b = b.resize((int(b.width * 0.8 * q) or 1, int(b.height * 0.8 * q) or 1))
        x = 40 + (k % 3) * 120 + (k // 3) * 260
        y = 20 + k * 95
        im.alpha_composite(b, (int(x), int(y)))
    return im


def ill_count(R, t0, t):
    im = Image.new("RGBA", (960, 820), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = ease_in_out(prog(t, R.T(25.2), R.T(4.8)))
    v = int(300 * p)
    draw_text(d, (480, 70), f"{v}{'+' if p >= 1 else ''}", font(BLACK, 170), RED if p >= 1 else INK, "mm")
    draw_text(d, (480, 180), "LOSSE WEBSHOPS", font(XB, 42), INK, "mm")
    g = grid_shops(int(91 * p), cols=13, rows=7)
    im.alpha_composite(g, (int(480 - g.width / 2), 250))
    return im


def ill_smile(R, t0, t):
    im = Image.new("RGBA", (960, 800), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = back_out(prog(t, t0 + 0.1, 0.5))
    r = 230 * q
    cx, cy = 480, 300
    if r > 2:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=CB)
        e = 30 * q
        d.ellipse((cx - 80 * q - e, cy - 70 * q - e, cx - 80 * q + e, cy - 70 * q + e), fill=WHITE)
        d.ellipse((cx + 80 * q - e, cy - 70 * q - e, cx + 80 * q + e, cy - 70 * q + e), fill=WHITE)
        sm = ease_out(prog(t, R.T(33.03), 0.5))
        d.arc((cx - 130 * q, cy - 90 * q - 40 * sm, cx + 130 * q, cy + 130 * q), 20, 160, fill=WHITE, width=int(26 * q))
    p = ease_out(prog(t, R.T(33.03), 0.4))
    if p > 0:
        draw_text(d, (480, 650), "“Alles voor een glimlach”", font(BLACK, 64), mix(BG, INK, p), "mm")
    return im


def ill_merge(R, t0, t):
    im = Image.new("RGBA", (960, 840), (0, 0, 0, 0))
    m = ease_in_out(prog(t, R.T(37.67), 1.6))
    # veel kleine vensters trekken naar het midden en worden één
    if m < 1:
        for k in range(36):
            ang = k * 2.4
            rad = 360 * (1 - m) + 20
            x = 480 + rad * math.cos(ang) - 28
            y = 380 + rad * 0.9 * math.sin(ang) - 23
            im.alpha_composite(mini_shop(k).resize((84, 69)), (int(x), int(y)))
    q = back_out(prog(t, R.T(39.0), 0.5))
    if q > 0:
        def body(d, x, y, w, h):
            draw_text(d, (x + w / 2, y + 110), "coolblue.nl", font(BLACK, 76), CB, "mm")
            rrect(d, (x + 60, y + 200, x + w - 60, y + 260), 30, fill=(236, 230, 222))
        b = browser(780, 520, "www.coolblue.nl", body)
        b = b.resize((int(b.width * q) or 1, int(b.height * q) or 1))
        im.alpha_composite(b, (int(480 - b.width / 2), int(380 - b.height / 2)))
    if m < 1 and t > R.T(36.03):
        ImageDraw.Draw(im).text((480, 790), "2018", font=font(BLACK, 80), fill=YEL, anchor="mm")
    return im


def ill_search(R, t0, t):
    im = Image.new("RGBA", (960, 800), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = back_out(prog(t, t0 + 0.1, 0.5))
    if q > 0.05:
        w = 820 * min(q, 1.05)
        rrect(d, (480 - w / 2, 180, 480 + w / 2, 300), 60, fill=WHITE)
        if q > 0.8:
            txt = "laptop, wasmachine, tv…"
            n = int(len(txt) * prog(t, t0 + 0.6, 1.4))
            draw_text(d, (150, 240), txt[:n] + ("|" if int(t * 3) % 2 else ""), font(SEMI, 44), INK, "lm")
            d.ellipse((740, 200, 820, 280), outline=CB, width=12)
            d.line([(808, 268), (850, 310)], fill=CB, width=14)
    for k, lab in enumerate(["Laptops", "Wasmachines", "Televisies", "Telefoons"]):
        p = back_out(prog(t, R.T(44.5) + k * 0.25, 0.35))
        if p > 0.05:
            rrect(d, (140, 340 + k * 84, 140 + 680 * min(p, 1), 400 + k * 84), 18, fill=(52, 42, 38))
            if p > 0.8:
                draw_text(d, (170, 370 + k * 84), lab, font(XB, 34), WHITE, "lm")
                draw_text(d, (790, 370 + k * 84), "coolblue.nl", font(SEMI, 26), (150, 200, 240), "rm")
    pill(d, 480, 740, "EÉN NAAM", back_out(prog(t, R.T(46.4), 0.4)), fill=YEL, fg=INK, size=44)
    return im


def ill_revenue(R, t0, t):
    im = Image.new("RGBA", (960, 820), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    base = 700
    data = [("2024", 2.46, (150, 180, 210), R.T(48.5)), ("2025", 2.56, CB, R.T(50.2))]
    for k, (yr, v, col, ts) in enumerate(data):
        p = ease_out(prog(t, ts, 1.0))
        hh = 460 * v / 2.56 * p
        x = 180 + k * 360
        rrect(d, (x, base - hh, x + 240, base), 20, fill=col)
        if p > 0:
            draw_text(d, (x + 120, base - hh - 50), f"€{v * p:.2f} mld".replace(".", ","), font(BLACK, 58), INK, "mm")
        draw_text(d, (x + 120, base + 44), yr, font(BLACK, 40), INK, "mm")
    d.line([(120, base), (840, base)], fill=INK, width=6)
    pill(d, 480, 90, "RECORDOMZET", back_out(prog(t, R.T(53.12), 0.4)), fill=GRN, size=44)
    return im


def ill_profit(R, t0, t):
    im = Image.new("RGBA", (960, 820), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_text(d, (480, 40), "BEDRIJFSRESULTAAT (EBITDA)", font(XB, 36), GREY, "mm")
    base = 640
    data = [("2024", 97.8, (150, 180, 210), t0 + 0.3), ("2025", 86.5, RED, R.T(58.6))]
    for k, (yr, v, col, ts) in enumerate(data):
        p = ease_out(prog(t, ts, 0.9))
        hh = 340 * v / 97.8 * p
        x = 180 + k * 360
        rrect(d, (x, base - hh, x + 240, base), 20, fill=col)
        if p > 0:
            draw_text(d, (x + 120, base - hh - 50), f"€{v * p:.1f} mln".replace(".", ","), font(BLACK, 54), INK, "mm")
        draw_text(d, (x + 120, base + 44), yr, font(BLACK, 40), INK, "mm")
    d.line([(120, base), (840, base)], fill=INK, width=6)
    q = back_out(prog(t, R.T(59.8), 0.4))
    if q > 0.05:
        rrect(d, (560, 120, 560 + 300 * min(q, 1), 210), 45, fill=RED)
        if q > 0.8:
            draw_text(d, (710, 165), "▼ 11,6%", font(BLACK, 52), WHITE, "mm")
    return im


def ill_vote(R, t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p1 = back_out(prog(t, R.T(64.37), 0.45))
    p2 = back_out(prog(t, R.T(65.66), 0.45))
    if p1 > 0:
        rrect(d, (60, 120 + 80 * (1 - p1), 450, 560), 40, fill=GRN)
        draw_text(d, (255, 290), "GENIAAL", font(BLACK, 76), WHITE, "mm")
        draw_text(d, (255, 400), "één merk,", font(XB, 36), WHITE, "mm")
        draw_text(d, (255, 445), "één winkel", font(XB, 36), WHITE, "mm")
    if p2 > 0:
        rrect(d, (510, 120 + 80 * (1 - p2), 900, 560), 40, fill=RED)
        draw_text(d, (705, 270), "HAD IK", font(BLACK, 66), WHITE, "mm")
        draw_text(d, (705, 340), "GEHOUDEN", font(BLACK, 58), WHITE, "mm")
        draw_text(d, (705, 430), "300 shops", font(XB, 36), WHITE, "mm")
    if p1 > 0 and p2 > 0:
        r = 60 * p2
        d.ellipse((480 - r, 340 - r, 480 + r, 340 + r), fill=INK)
        draw_text(d, (480, 340), "OF", font(BLACK, int(44 * max(p2, 0.1))), WHITE, "mm")
    q = ease_out(prog(t, R.T(66.2), 0.5))
    if q > 0:
        draw_text(d, (480, 660), "Wat vind jij? Zeg het in de reacties.", font(XB, 40), mix(BG, INK, q), "mm")
    return im


ILL = [ill_hook, ill_room, ill_mp3, ill_multiply, ill_count, ill_smile, ill_merge, ill_search, ill_revenue,
       ill_profit, ill_vote]


def stage(R, i, t, t0):
    lay = ILL[i](R, t0, t)
    q = ease_out(prog(t, t0, 0.35))
    return [(lay, 540, STAGE_Y + 75 + (1 - q) * 40, 1.0, 0)]


def cover(R):
    img = R.cover_base("WAARGEBEURD", ["300 webshops.", "Allemaal", "weggegooid."], "Het verhaal achter Coolblue")
    g = grid_shops(78, cols=13, rows=6)
    paste_layer(img, g, 540, 1180, 1.05, -3)
    paste_layer(img, trash_bin(), 860, 1420, 0.9, 8)
    return img


SFX = [("thud", 3.94, 0.5), ("pop", 21.54, 0.3, 660), ("pop", 22.74, 0.3, 780), ("pop", 23.70, 0.3, 900),
       ("pop", 30.0, 0.3, 1100), ("pop", 33.03, 0.3, 880), ("scene", 6, 0.8), ("pop", 46.4, 0.25, 700),
       ("pop", 53.12, 0.3, 990), ("thud", 59.8, 0.7), ("pop", 64.37, 0.3, 740), ("pop", 65.66, 0.3, 520)]

R = Reel(HERE, "Coolblue", SENT, STARTS, CHAPTERS, SCENE_CH, SCENES, stage, vo_len=67.12, sfx_cues=SFX,
         board=BOARD, twist_scene=6, cover=cover, music_gain=0.17)

if __name__ == "__main__":
    R.cli()
