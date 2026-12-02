"""De Zolderkamer – Reel renderer: Tony's Chocolonely.

Rendert een 1080x1920 / 30 fps motion-graphics video met PIL en ffmpeg.
Gebruik:
    python3 render.py frames   # rendert de beelden naar Assets/video_noaudio.mp4
    python3 render.py audio    # mixt voice-over, muziek en geluidseffecten
    python3 render.py mux      # maakt Final_Video.mp4
    python3 render.py cover    # maakt Cover.png
    python3 render.py board    # maakt Storyboard.pdf
    python3 render.py all
"""
import math
import os
import subprocess
import sys
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "Assets")
W, H, FPS = 1080, 1920, 30
TEMPO = 1.08                       # voice-over versnelling
SC = 1.0 / TEMPO                   # schaal: originele VO-tijd -> videotijd
VO_LEN = 80.72
TAIL = 1.4
DUR = VO_LEN * SC + TAIL

# ---------------------------------------------------------------- huisstijl
BG = (244, 236, 224)
GRID = (230, 220, 205)
INK = (26, 22, 20)
CHOC = (82, 48, 30)
CHOC_D = (58, 33, 20)
CHOC_L = (124, 78, 50)
RED = (222, 52, 44)
YEL = (247, 196, 64)
GRN = (46, 150, 90)
GREY = (128, 118, 108)
WHITE = (255, 255, 255)
PAPER = (255, 251, 243)

FD = "/usr/share/fonts/opentype/inter/"
_fc = {}


def font(name, size):
    key = (name, size)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(FD + name + ".otf", size)
    return _fc[key]


BLACK = "InterDisplay-Black"
XB = "InterDisplay-ExtraBold"
BOLD = "InterDisplay-Bold"
SEMI = "Inter-SemiBold"
MED = "Inter-Medium"

# ---------------------------------------------------------------- easing


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, start, dur):
    return clamp((t - start) / dur) if dur > 0 else float(t >= start)


def ease_out(x):
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def back_out(x, s=1.70158):
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def lerp(a, b, x):
    return a + (b - a) * x


def mix(c1, c2, x):
    return tuple(int(lerp(a, b, x)) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- tijdlijn
# Zinnen met begin/eind in de ORIGINELE voice-over (gemeten met silencedetect)
SENT = [
    (0.00, 2.78, "Deze man gaf zichzelf aan bij de politie."),
    (3.31, 4.00, "Zijn misdaad?"),
    (4.56, 5.52, "Hij at chocola."),
    (6.68, 11.03, "Teun van de Keuken, journalist bij de Keuringsdienst van Waarde, duikt in de cacao."),
    (11.57, 14.08, "Het grootste deel komt uit Ivoorkust en Ghana."),
    (14.86, 20.11, "En daar werken volgens onderzoek zo'n 1,56 miljoen kinderen in de cacaoteelt."),
    (20.84, 21.73, "Teuns redenering:"),
    (22.28, 24.45, "wie die chocola koopt, is medeplichtig."),
    (24.82, 27.05, "Dus meldt hij zich als chocoladecrimineel."),
    (27.76, 29.09, "Vervolgd wordt hij nooit."),
    (29.39, 30.72, "Dus pakt hij het zelf aan."),
    (31.38, 34.24, "In 2005 laat hij 5.000 repen maken."),
    (34.65, 36.62, "Er worden er 15.000 besteld."),
    (37.21, 37.66, "De naam?"),
    (38.24, 39.35, "Teun wordt Tony."),
    (39.78, 43.54, "En lonely, omdat hij zich de enige voelt die dit probleem aanpakt."),
    (44.26, 45.92, "Zelfs de reep vertelt het verhaal."),
    (46.36, 48.69, "De stukken zijn expres ongelijk verdeeld."),
    (49.01, 50.87, "Net als de winst in de chocoladeketen."),
    (51.53, 52.41, "Twintig jaar later:"),
    (52.89, 55.60, "zo'n €240 miljoen omzet."),
    (55.86, 57.83, "En Amerika is nu de grootste markt."),
    (58.52, 59.76, "Maar dan de twist."),
    (60.31, 64.83, "In 2021 wordt Tony's van een lijst met slaafvrije chocolade gehaald."),
    (65.31, 65.78, "De reden?"),
    (66.29, 68.60, "Hun chocola wordt gemaakt door Barry Callebaut."),
    (68.88, 71.11, "Een van de reuzen die ze juist willen veranderen."),
    (71.75, 72.44, "Tony's zegt:"),
    (72.79, 75.59, "zo bewijzen we dat het óók op grote schaal kan."),
    (76.14, 78.67, "Slim, het systeem van binnenuit veranderen?"),
    (79.05, 80.72, "Of verraad aan je eigen missie?"),
]
SENT = [(a * SC, b * SC, s) for a, b, s in SENT]

SCENE_START_ORIG = [0, 6.0, 14.4, 20.5, 27.4, 31.0, 36.9, 43.9, 51.2, 58.2, 71.4, 75.9]
SCENES = [s * SC for s in SCENE_START_ORIG] + [DUR]
CHAPTERS = ["Misdaad", "Cacao", "Aangifte", "De reep", "Groei", "Twist"]
SCENE_CH = [0, 1, 1, 2, 2, 3, 3, 3, 4, 5, 5, 5]


def T(orig):
    """Originele VO-tijd -> videotijd."""
    return orig * SC


def chunks():
    """Ondertitels: max 4 woorden per regel, tijd verdeeld naar lengte."""
    out = []
    for a, b, s in SENT:
        words = s.split()
        groups, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) >= 4 or w[-1] in ",:?." and len(cur) >= 2:
                groups.append(cur)
                cur = []
        if cur:
            if groups and len(cur) == 1:
                groups[-1] += cur
            else:
                groups.append(cur)
        total = sum(len(" ".join(g)) for g in groups)
        t = a
        for g in groups:
            d = (b - a) * len(" ".join(g)) / total
            out.append((t, t + d, " ".join(g)))
            t += d
    return out


SUBS = chunks()

# ---------------------------------------------------------------- tekenhulpen


def text_size(txt, f):
    l, t, r, b = f.getbbox(txt)
    return r - l, b - t


def draw_text(d, xy, txt, f, fill, anchor="la"):
    d.text(xy, txt, font=f, fill=fill, anchor=anchor)


def wrap(txt, f, maxw):
    words, lines, cur = txt.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if text_size(test, f)[0] <= maxw:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def paste_layer(base, layer, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if alpha <= 0.01 or scale <= 0.01:
        return
    lay = layer
    if scale != 1.0:
        lay = lay.resize((max(1, int(lay.width * scale)), max(1, int(lay.height * scale))), Image.BICUBIC)
    if rot:
        lay = lay.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        a = lay.getchannel("A").point(lambda v: int(v * alpha))
        lay = lay.copy()
        lay.putalpha(a)
    base.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))


def shadow_card(w, h, r, fill, shadow=18):
    pad = shadow * 2
    im = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 10, pad + w, pad + h + 10), r, fill=(60, 35, 20, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow / 1.5))
    im.alpha_composite(sh)
    ImageDraw.Draw(im).rounded_rectangle((pad, pad, pad + w, pad + h), r, fill=fill)
    return im, pad


def check(d, cx, cy, s, fill, width=6):
    d.line([(cx - s * 0.45, cy), (cx - s * 0.12, cy + s * 0.33), (cx + s * 0.5, cy - s * 0.35)],
           fill=fill, width=width, joint="curve")


# ---------------------------------------------------------------- achtergrond
_bg_cache = {}


def background(dark=0.0):
    key = round(dark, 2)
    if key in _bg_cache:
        return _bg_cache[key]
    base = mix(BG, (24, 18, 16), dark)
    g = mix(GRID, (44, 34, 30), dark)
    im = Image.new("RGB", (W + 120, H + 120), base)
    d = ImageDraw.Draw(im)
    for x in range(0, W + 120, 60):
        d.line([(x, 0), (x, H + 120)], fill=g, width=2)
    for y in range(0, H + 120, 60):
        d.line([(0, y), (W + 120, y)], fill=g, width=2)
    # vignet
    v = Image.new("L", (W + 120, H + 120), 0)
    ImageDraw.Draw(v).ellipse((-300, -200, W + 420, H + 320), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(220))
    dim = Image.new("RGB", im.size, mix(base, (0, 0, 0), 0.18))
    im = Image.composite(im, dim, v)
    _bg_cache[key] = im
    return im


# ---------------------------------------------------------------- HUD


def draw_header(img, t, label, title, t0, dark=False):
    d = ImageDraw.Draw(img)
    fg = WHITE if dark else INK
    # merk
    draw_text(d, (60, 92), "DE ZOLDERKAMER", font(XB, 30), mix(fg, GREY, 0.35))
    d.ellipse((330, 100, 344, 114), fill=RED)
    # label pil
    p = ease_out(prog(t, t0 + 0.05, 0.35))
    if p > 0:
        f = font(XB, 30)
        tw, _ = text_size(label, f)
        x1 = 60 + (tw + 44) * p
        rrect(d, (60, 160, x1, 212), 26, fill=RED)
        if p > 0.6:
            draw_text(d, (82, 170), label, f, WHITE)
    # titel per woord
    f = font(BLACK, 92)
    lines = wrap(title, f, 960)
    y = 236
    k = 0
    for line in lines:
        x = 60
        for w in line.split():
            pw = ease_out(prog(t, t0 + 0.12 + k * 0.06, 0.4))
            if pw > 0:
                col = mix(mix(BG, INK, 0) if not dark else (24, 18, 16), fg, pw)
                draw_text(d, (x, y + (1 - pw) * 40), w, f, col)
            x += text_size(w + " ", f)[0] + 4
            k += 1
        y += 104


def draw_chapters(img, t, ci, dark=False):
    d = ImageDraw.Draw(img)
    n = len(CHAPTERS)
    x0, x1, y = 60, 940, 1440
    seg = (x1 - x0) / n
    base = (52, 42, 38) if dark else (225, 214, 198)
    rrect(d, (x0 - 10, y - 14, x1 + 10, y + 96), 26, fill=base)
    for i, name in enumerate(CHAPTERS):
        cx = x0 + seg * i + seg / 2
        done = i < ci or (ci == n - 1 and i == ci and t > SCENES[-2] + 0.5)
        cur = i == ci and not done
        r = 22
        if done:
            d.ellipse((cx - r, y + 6 - 0, cx + r, y + 6 + 2 * r), fill=GRN)
            check(d, cx, y + 6 + r, 26, WHITE, 6)
        elif cur:
            pulse = 1 + 0.08 * math.sin(t * 6)
            rr = r * pulse
            d.ellipse((cx - rr, y + 6 + r - rr, cx + rr, y + 6 + r + rr), fill=RED)
            draw_text(d, (cx, y + 6 + r), "?", font(BLACK, 30), WHITE, "mm")
        else:
            d.ellipse((cx - r, y + 6, cx + r, y + 6 + 2 * r), outline=GREY, width=4)
            draw_text(d, (cx, y + 6 + r), "?", font(BLACK, 28), GREY, "mm")
        col = (WHITE if dark else INK) if (cur or done) else GREY
        draw_text(d, (cx, y + 74), name.upper(), font(XB, 21), col, "mm")
        if i < n - 1:
            lx = cx + r + 8
            d.line([(lx, y + 6 + r), (lx + seg - 2 * r - 16, y + 6 + r)], fill=GRN if i < ci else GREY, width=3)


def draw_sub(img, t):
    cur = None
    for a, b, s in SUBS:
        if a - 0.05 <= t < b + 0.12:
            cur = (a, b, s)
    if not cur:
        return
    a, b, s = cur
    d = ImageDraw.Draw(img)
    f = font(XB, 58)
    tw, th = text_size(s, f)
    if tw > 940:
        f = font(XB, int(58 * 940 / tw))
        tw, th = text_size(s, f)
    p = ease_out(prog(t, a - 0.05, 0.14))
    cx, cy = W / 2, 1290 + (1 - p) * 14
    rrect(d, (cx - tw / 2 - 26, cy - 46, cx + tw / 2 + 26, cy + 46), 18, fill=INK)
    draw_text(d, (cx, cy), s, f, mix(INK, WHITE, p), "mm")


def draw_source(img, t, src, dark=False):
    if not src:
        return
    d = ImageDraw.Draw(img)
    draw_text(d, (60, 1588), "Bron: " + src, font(MED, 26), (170, 160, 150) if dark else GREY)


# ---------------------------------------------------------------- illustraties
STAGE_Y = 820


def ill_poster(t0, t):
    """Gezocht-poster + reep (hook)."""
    w, h = 560, 700
    card, pad = shadow_card(w, h, 26, PAPER)
    d = ImageDraw.Draw(card)
    ox, oy = pad, pad
    rrect(d, (ox + 24, oy + 24, ox + w - 24, oy + h - 24), 16, outline=INK, width=6)
    draw_text(d, (ox + w / 2, oy + 100), "GEZOCHT", font(BLACK, 96), RED, "mm")
    # silhouet
    cx, cy = ox + w / 2, oy + 330
    d.ellipse((cx - 70, cy - 140, cx + 70, cy + 0), fill=INK)
    d.pieslice((cx - 140, cy + 20, cx + 140, cy + 250), 180, 360, fill=INK)
    d.rectangle((ox + 60, oy + 470, ox + w - 60, oy + 476), fill=INK)
    draw_text(d, (ox + w / 2, oy + 530), "MISDAAD:", font(XB, 40), GREY, "mm")
    p = prog(t, T(4.56), 0.5)
    txt = "CHOCOLA ETEN" if p > 0 else "? ? ?"
    draw_text(d, (ox + w / 2, oy + 595), txt, font(BLACK, 58), INK, "mm")
    return card


def choc_bar(w, h, uneven=False, split=0.0, wrapper=True):
    """Platte reep; uneven=True tekent ongelijke stukken."""
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40
    rrect(d, (ox, oy + 12, ox + w, oy + h + 12), 22, fill=CHOC_D)
    rrect(d, (ox, oy, ox + w, oy + h), 22, fill=CHOC)
    if not uneven:
        cols, rows = 4, 3
        gw, gh = w / cols, h / rows
        for i in range(cols):
            for j in range(rows):
                x, y = ox + i * gw, oy + j * gh
                rrect(d, (x + 10, y + 10, x + gw - 10, y + gh - 10), 12, fill=CHOC_L)
                rrect(d, (x + 18, y + 18, x + gw - 18, y + gh - 18), 10, fill=CHOC)
    else:
        # vaste, bewust ongelijke verdeling (eigen ontwerp)
        xs = [0, 0.18, 0.46, 0.58, 1.0]
        ys_by_col = [[0, 0.55, 1], [0, 0.3, 1], [0, 0.72, 1], [0, 0.42, 0.62, 1]]
        k = 0
        for i in range(4):
            for j in range(len(ys_by_col[i]) - 1):
                x1, x2 = ox + xs[i] * w, ox + xs[i + 1] * w
                y1, y2 = oy + ys_by_col[i][j] * h, oy + ys_by_col[i][j + 1] * h
                dx = (k % 3 - 1) * 26 * split
                dy = ((k * 7) % 3 - 1) * 22 * split
                rrect(d, (x1 + 8 + dx, y1 + 8 + dy, x2 - 8 + dx, y2 - 8 + dy), 12, fill=CHOC_L)
                rrect(d, (x1 + 16 + dx, y1 + 16 + dy, x2 - 16 + dx, y2 - 16 + dy), 10, fill=CHOC)
                k += 1
    if wrapper:
        d.rectangle((ox + w * 0.62, oy - 6, ox + w + 6, oy + h + 18), fill=RED)
        d.rectangle((ox + w * 0.62, oy - 6, ox + w * 0.62 + 10, oy + h + 18), fill=(190, 36, 30))
    return im


def ill_tv(t0, t):
    w, h = 720, 520
    im, pad = shadow_card(w, h, 40, INK)
    d = ImageDraw.Draw(im)
    ox, oy = pad, pad
    rrect(d, (ox + 36, oy + 36, ox + w - 160, oy + h - 36), 28, fill=(58, 92, 120))
    # scanlines
    for y in range(oy + 50, oy + h - 40, 10):
        d.line([(ox + 46, y), (ox + w - 170, y)], fill=(66, 102, 132), width=2)
    sx = (ox + 36 + ox + w - 160) / 2
    draw_text(d, (sx, oy + 190), "KEURINGSDIENST", font(BLACK, 44), YEL, "mm")
    draw_text(d, (sx, oy + 245), "VAN WAARDE", font(BLACK, 44), YEL, "mm")
    rrect(d, (sx - 120, oy + 300, sx + 120, oy + 344), 22, fill=RED)
    draw_text(d, (sx, oy + 322), "TV-JOURNALIST", font(XB, 24), WHITE, "mm")
    for i in range(2):
        d.ellipse((ox + w - 110, oy + 90 + i * 110, ox + w - 50, oy + 150 + i * 110), fill=(70, 60, 56))
    for i in range(4):
        d.rectangle((ox + w - 116, oy + 330 + i * 30, ox + w - 44, oy + 338 + i * 30), fill=(70, 60, 56))
    # antenne
    out = Image.new("RGBA", (im.width, im.height + 120), (0, 0, 0, 0))
    od = ImageDraw.Draw(out)
    cx = ox + w / 2 - 60
    od.line([(cx, 130), (cx - 110, 10)], fill=INK, width=10)
    od.line([(cx, 130), (cx + 120, 20)], fill=INK, width=10)
    out.alpha_composite(im, (0, 120))
    return out


def cocoa_pod(s):
    im = Image.new("RGBA", (int(s * 1.2), int(s * 1.9)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w, h = im.size
    d.ellipse((w * 0.08, h * 0.08, w * 0.92, h * 0.98), fill=(208, 140, 52))
    for k in (-0.22, 0, 0.22):
        x = w / 2 + k * w
        d.line([(x, h * 0.18), (x, h * 0.9)], fill=(176, 108, 36), width=max(3, int(s * 0.05)))
    d.rectangle((w / 2 - s * 0.06, 0, w / 2 + s * 0.06, h * 0.12), fill=(90, 120, 50))
    return im


def ill_map(t0, t):
    """Twee gestileerde landen met pins (geen exacte kaart)."""
    im = Image.new("RGBA", (900, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # zee + kust
    rrect(d, (0, 420, 900, 640), 40, fill=(196, 216, 226))
    civ = [(80, 120), (380, 80), (430, 160), (420, 430), (300, 470), (150, 450), (60, 300)]
    gha = [(440, 150), (640, 110), (690, 220), (670, 420), (560, 470), (430, 430), (440, 300)]
    p1 = ease_out(prog(t, T(11.57), 0.5))
    p2 = ease_out(prog(t, T(12.6), 0.5))
    d.polygon(civ, fill=mix((235, 225, 210), (226, 160, 66), p1), outline=INK)
    d.polygon(gha, fill=mix((235, 225, 210), (214, 120, 60), p2), outline=INK)
    d.line(civ + [civ[0]], fill=INK, width=5)
    d.line(gha + [gha[0]], fill=INK, width=5)
    if p1 > 0:
        draw_text(d, (245, 300), "IVOORKUST", font(BLACK, 40), mix((235, 225, 210), INK, p1), "mm")
    if p2 > 0:
        draw_text(d, (560, 300), "GHANA", font(BLACK, 40), mix((235, 225, 210), INK, p2), "mm")
    for (px, py, ts) in ((245, 210, T(11.57)), (560, 210, T(12.6))):
        q = back_out(prog(t, ts + 0.1, 0.45))
        if q > 0:
            yy = py - 60 * (1 - q)
            d.ellipse((px - 26, yy - 60, px + 26, yy - 8), fill=RED)
            d.polygon([(px - 18, yy - 24), (px + 18, yy - 24), (px, yy + 8)], fill=RED)
            d.ellipse((px - 10, yy - 44, px + 10, yy - 24), fill=WHITE)
    draw_text(d, (450, 560), "GOLF VAN GUINEE", font(XB, 28), (110, 140, 160), "mm")
    return im


def kid_icon(s, col):
    im = Image.new("RGBA", (s, int(s * 1.5)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((s * 0.28, 0, s * 0.72, s * 0.44), fill=col)
    d.rounded_rectangle((s * 0.15, s * 0.5, s * 0.85, s * 1.45), int(s * 0.22), fill=col)
    return im


_kid = {}


def ill_counter(t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = ease_in_out(prog(t, t0 + 0.4, T(4.8)))
    val = int(1_560_000 * p)
    s = f"{val:,}".replace(",", ".")
    draw_text(d, (480, 90), s, font(BLACK, 150), RED if p >= 1 else INK, "mm")
    draw_text(d, (480, 200), "KINDEREN IN DE CACAOTEELT", font(XB, 40), INK, "mm")
    draw_text(d, (480, 248), "Ivoorkust + Ghana, seizoen 2018/19", font(MED, 30), GREY, "mm")
    if "on" not in _kid:
        _kid["on"] = kid_icon(44, CHOC)
        _kid["off"] = kid_icon(44, (222, 210, 194))
    cols, rows = 13, 6
    lit = int(cols * rows * p)
    for j in range(rows):
        for i in range(cols):
            k = j * cols + i
            icon = _kid["on"] if k < lit else _kid["off"]
            im.alpha_composite(icon, (int(480 - cols * 66 / 2 + i * 66 + 11), 300 + j * 74))
    return im


def ill_aangifte(t0, t):
    w, h = 600, 720
    card, pad = shadow_card(w, h, 14, PAPER)
    d = ImageDraw.Draw(card)
    ox, oy = pad, pad
    d.rectangle((ox, oy, ox + w, oy + 110), fill=(56, 84, 140))
    draw_text(d, (ox + 40, oy + 55), "PROCES-VERBAAL", font(BLACK, 46), WHITE, "lm")
    rows = [("Aangever", "T. van de Keuken"), ("Verdachte", "T. van de Keuken"),
            ("Feit", "chocola gekocht"), ("Waarom", "medeplichtig aan"), ("", "kinderarbeid")]
    for i, (k, v) in enumerate(rows):
        y = oy + 170 + i * 76
        q = ease_out(prog(t, t0 + 0.3 + i * 0.25, 0.3))
        if q <= 0:
            continue
        draw_text(d, (ox + 40, y), k, font(SEMI, 30), mix(PAPER, GREY, q))
        draw_text(d, (ox + 230, y), v, font(XB, 34), mix(PAPER, INK, q))
        d.line([(ox + 230, y + 46), (ox + w - 40, y + 46)], fill=mix(PAPER, (210, 200, 188), q), width=2)
    return card


def stamp(text, col=RED):
    f = font(BLACK, 64)
    tw, th = text_size(text, f)
    im = Image.new("RGBA", (tw + 90, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, (8, 8, im.width - 8, im.height - 8), 18, outline=col, width=10)
    draw_text(d, (im.width / 2, im.height / 2), text, f, col, "mm")
    return im


def ill_gavel(t0, t):
    im = Image.new("RGBA", (900, 720), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # blok
    rrect(d, (250, 520, 650, 600), 18, fill=CHOC_D)
    rrect(d, (290, 480, 610, 530), 14, fill=CHOC_L)
    # hamer zwaait
    hit = T(27.9)
    a = prog(t, t0, hit - t0 + 0.0001)
    ang = lerp(-50, 0, ease_in_out(a)) if t < hit else 0
    if t >= hit:
        ang = -6 * math.exp(-(t - hit) * 8) * math.cos((t - hit) * 30)
    ham = Image.new("RGBA", (560, 560), (0, 0, 0, 0))
    hd = ImageDraw.Draw(ham)
    hd.rounded_rectangle((260, 120, 300, 520), 16, fill=CHOC)          # steel
    hd.rounded_rectangle((140, 60, 420, 170), 30, fill=CHOC_L)          # kop
    hd.rectangle((170, 60, 190, 170), fill=YEL)
    hd.rectangle((370, 60, 390, 170), fill=YEL)
    ham = ham.rotate(ang + 90 - 90, resample=Image.BICUBIC, center=(280, 520))
    im.alpha_composite(ham.rotate(-40, resample=Image.BICUBIC, center=(280, 115)), (180, 20))
    if t >= hit:
        q = prog(t, hit, 0.3)
        for k in range(6):
            angk = math.radians(200 + k * 28)
            r1, r2 = 140 + 40 * q, 190 + 60 * q
            d.line([(450 + r1 * math.cos(angk), 500 + r1 * math.sin(angk)),
                    (450 + r2 * math.cos(angk), 500 + r2 * math.sin(angk))], fill=mix(RED, BG, q), width=8)
    q = back_out(prog(t, hit + 0.1, 0.4))
    if q > 0.05:
        rrect(d, (450 - 260 * q, 630, 450 + 260 * q, 700), 35, fill=INK)
        if q > 0.8:
            draw_text(d, (450, 665), "RECHTER 2007: GEEN VERVOLGING", font(XB, 26), WHITE, "mm")
    return im


def ill_bars(t0, t):
    im = Image.new("RGBA", (900, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, (330, 0, 570, 70), 35, fill=INK)
    draw_text(d, (450, 35), "2005", font(BLACK, 46), YEL, "mm")
    base = 640
    p1 = ease_out(prog(t, T(32.3), 0.8))
    p2 = ease_out(prog(t, T(34.9), 1.0))
    maxh = 470
    for (x, p, val, lab, col) in ((150, p1, 5000, "GEMAAKT", CHOC_L), (520, p2, 15000, "BESTELD", RED)):
        hh = maxh * val / 15000 * p
        rrect(d, (x, base - hh, x + 230, base), 18, fill=col)
        if p > 0:
            v = int(val * p)
            draw_text(d, (x + 115, base - hh - 50), f"{v:,}".replace(",", "."), font(BLACK, 64), INK, "mm")
        draw_text(d, (x + 115, base + 40), lab, font(XB, 34), INK, "mm")
    d.line([(100, base), (800, base)], fill=INK, width=6)
    if p2 >= 1:
        q = back_out(prog(t, T(34.9) + 1.0, 0.4))
        rrect(d, (120, 300 - 40 * q, 410, 380 - 40 * q), 40, fill=YEL)
        draw_text(d, (265, 340 - 40 * q), "3× ZOVEEL", font(BLACK, 40), INK, "mm")
    return im


def ill_name(t0, t):
    im = Image.new("RGBA", (960, 720), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(BLACK, 150)
    p1 = ease_out(prog(t, T(38.2), 0.4))
    # TEUN -> TONY
    draw_text(d, (480, 140), "TEUN", f, mix(BG, GREY if p1 > 0 else INK, 1), "mm")
    if p1 > 0:
        tw, _ = text_size("TEUN", f)
        d.line([(480 - tw / 2 - 10, 145), (480 - tw / 2 - 10 + (tw + 20) * p1, 145)], fill=RED, width=14)
        draw_text(d, (480, 300 + (1 - p1) * 30), "TONY", f, mix(BG, INK, p1), "mm")
    p2 = ease_out(prog(t, T(39.8), 0.4))
    if p2 > 0:
        f2 = font(BLACK, 108)
        draw_text(d, (480, 500), "LONELY", f2, mix(BG, RED, p2), "mm")
    p3 = ease_out(prog(t, T(41.2), 0.5))
    if p3 > 0:
        f3 = font(BLACK, 86)
        w1, _ = text_size("CHOCO", f3)
        w2, _ = text_size("LONELY", f3)
        x = 480 - (w1 + w2) / 2
        rrect(d, (x - 24, 600, x + w1 + w2 + 24, 700), 24, fill=mix(BG, INK, p3))
        draw_text(d, (x, 650), "CHOCO", f3, mix(BG, YEL, p3), "lm")
        draw_text(d, (x + w1, 650), "LONELY", f3, mix(BG, WHITE, p3), "lm")
    return im


def ill_uneven(t0, t):
    split = ease_in_out(prog(t, T(46.4), 1.0))
    bar = choc_bar(820, 520, uneven=True, split=split, wrapper=False)
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    im.alpha_composite(bar, (30, 20))
    d = ImageDraw.Draw(im)
    q = back_out(prog(t, T(49.0), 0.4))
    if q > 0.05:
        rrect(d, (480 - 330 * q, 640, 480 + 330 * q, 720), 40, fill=RED)
        if q > 0.8:
            draw_text(d, (480, 680), "ONGELIJK = DE KETEN", font(BLACK, 40), WHITE, "mm")
    return im


def ill_growth(t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # twee meetpunten, geen verzonnen tussenwaarden
    p = ease_out(prog(t, T(51.6), 1.2))
    ax, ay, bx, by = 140, 520, 800, 150
    for k in range(0, 40):
        f0, f1 = k / 40, (k + 0.5) / 40
        if f0 > p:
            break
        f1 = min(f1, p)
        d.line([(lerp(ax, bx, f0), lerp(ay, by, f0)), (lerp(ax, bx, f1), lerp(ay, by, f1))], fill=GREY, width=8)
    d.ellipse((ax - 22, ay - 22, ax + 22, ay + 22), fill=CHOC_L)
    draw_text(d, (ax, ay + 60), "2005", font(BLACK, 44), INK, "mm")
    draw_text(d, (ax, ay + 106), "5.000 repen", font(SEMI, 30), GREY, "mm")
    if p >= 1:
        q = back_out(prog(t, T(51.6) + 1.2, 0.4))
        r = 30 * q
        d.ellipse((bx - r, by - r, bx + r, by + r), fill=RED)
    pv = ease_out(prog(t, T(52.9), 2.0))
    if pv > 0:
        draw_text(d, (80, 90), f"€{int(240 * pv)} mln", font(BLACK, 110), INK, "lm")
        draw_text(d, (84, 170), "omzet, boekjaar 2024/25", font(SEMI, 32), GREY, "lm")
    q = back_out(prog(t, T(55.9), 0.45))
    if q > 0.05:
        rrect(d, (480 - 300 * q, 640, 480 + 300 * q, 730), 45, fill=INK)
        if q > 0.8:
            draw_text(d, (480, 685), "GROOTSTE MARKT: VS", font(BLACK, 44), YEL, "mm")
    return im


def ill_list(t0, t):
    w, h = 700, 640
    card, pad = shadow_card(w, h, 22, PAPER, shadow=24)
    d = ImageDraw.Draw(card)
    ox, oy = pad, pad
    d.rectangle((ox, oy, ox + w, oy + 100), fill=GRN)
    draw_text(d, (ox + 40, oy + 50), "SLAAFVRIJE CHOCOLA", font(BLACK, 44), WHITE, "lm")
    items = ["", "", "Tony's Chocolonely", "", ""]
    for i, it in enumerate(items):
        y = oy + 150 + i * 92
        hl = i == 2
        d.ellipse((ox + 40, y, ox + 84, y + 44), fill=GRN if not hl else GRN)
        check(d, ox + 62, y + 22, 26, WHITE, 5)
        if hl:
            draw_text(d, (ox + 110, y + 22), it, font(XB, 42), INK, "lm")
        else:
            rrect(d, (ox + 110, y + 10, ox + 110 + 220 + (i * 53) % 160, y + 34), 12, fill=(222, 212, 198))
    cut = T(63.0)
    p = ease_out(prog(t, cut, 0.35))
    if p > 0:
        y = oy + 150 + 2 * 92 + 22
        d.line([(ox + 30, y), (ox + 30 + (w - 60) * p, y)], fill=RED, width=12)
        d.ellipse((ox + 40, y - 22, ox + 84, y + 22), fill=RED)
        d.line([(ox + 50, y - 12), (ox + 74, y + 12)], fill=WHITE, width=6)
        d.line([(ox + 74, y - 12), (ox + 50, y + 12)], fill=WHITE, width=6)
    return card


def ill_factory(t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    base = 520
    d.rectangle((160, 300, 800, base), fill=(70, 60, 56))
    for i in range(4):
        x = 160 + i * 160
        d.polygon([(x, 300), (x + 160, 300), (x + 160, 220)], fill=(90, 78, 72))
    for x in (230, 330):
        d.rectangle((x, 90, x + 60, 300), fill=(90, 78, 72))
        for k in range(3):
            r = 30 + k * 14 + 6 * math.sin(t * 2 + k)
            yy = 60 - k * 55 - (t * 30 % 55)
            d.ellipse((x + 30 - r, yy - r, x + 30 + r, yy + r), fill=(120, 110, 104))
    for i in range(5):
        d.rectangle((200 + i * 120, 380, 260 + i * 120, 440), fill=YEL)
    draw_text(d, (480, 590), "BARRY CALLEBAUT", font(BLACK, 64), WHITE, "mm")
    draw_text(d, (480, 650), "industriereus, maakt de chocola van Tony's", font(SEMI, 30), (200, 190, 180), "mm")
    return im


def ill_quote(t0, t):
    w, h = 880, 560
    card, pad = shadow_card(w, h, 30, PAPER, shadow=24)
    d = ImageDraw.Draw(card)
    ox, oy = pad, pad
    draw_text(d, (ox + 50, oy + 20), "“", font(BLACK, 220), RED)
    lines = ["Zo bewijzen we dat", "volledige traceerbaarheid", "óók op grote schaal kan."]
    for i, l in enumerate(lines):
        q = ease_out(prog(t, t0 + 0.2 + i * 0.3, 0.4))
        draw_text(d, (ox + 60, oy + 210 + i * 78), l, font(BLACK, 56), mix(PAPER, INK, q))
    draw_text(d, (ox + 60, oy + h - 70), "— Tony's Chocolonely (vrij vertaald)", font(SEMI, 30), GREY)
    return card


def ill_vote(t0, t):
    im = Image.new("RGBA", (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p1 = back_out(prog(t, T(76.14), 0.45))
    p2 = back_out(prog(t, T(79.05), 0.45))
    if p1 > 0:
        rrect(d, (60, 120 + 80 * (1 - p1), 450, 560), 40, fill=GRN)
        draw_text(d, (255, 270), "SLIM", font(BLACK, 96), WHITE, "mm")
        draw_text(d, (255, 380), "van binnenuit", font(XB, 36), WHITE, "mm")
        draw_text(d, (255, 425), "veranderen", font(XB, 36), WHITE, "mm")
    if p2 > 0:
        rrect(d, (510, 120 + 80 * (1 - p2), 900, 560), 40, fill=RED)
        draw_text(d, (705, 270), "VERRAAD", font(BLACK, 66), WHITE, "mm")
        draw_text(d, (705, 380), "aan de eigen", font(XB, 36), WHITE, "mm")
        draw_text(d, (705, 425), "missie", font(XB, 36), WHITE, "mm")
    if p1 > 0 and p2 > 0:
        r = 60 * p2
        d.ellipse((480 - r, 340 - r, 480 + r, 340 + r), fill=INK)
        draw_text(d, (480, 340), "OF", font(BLACK, int(44 * max(p2, 0.1))), WHITE, "mm")
    q = ease_out(prog(t, T(80.2), 0.5))
    if q > 0:
        draw_text(d, (480, 660), "Wat vind jij? Zeg het in de reacties.", font(XB, 40), mix(BG, INK, q), "mm")
    return im


# ---------------------------------------------------------------- scènes
SCN = [
    dict(label="WAARGEBEURD", title="Hij gaf zichzelf aan bij de politie.", src="Tony's Chocolonely; DutchNews (2007)"),
    dict(label="01 · DE JOURNALIST", title="Een tv-man duikt in de cacao", src="ICCO; Tony's Chocolonely"),
    dict(label="02 · DE CIJFERS", title="Wie plukt jouw cacao?", src="NORC / Univ. of Chicago, okt. 2020"),
    dict(label="03 · DE AANGIFTE", title="Ik ben een chocolade-crimineel", src="Tony's Chocolonely"),
    dict(label="03 · DE AANGIFTE", title="Vervolgd? Nooit.", src="DutchNews, feb. 2007"),
    dict(label="04 · DE REEP", title="Dan maakt hij 'm zelf", src="Tony's Chocolonely (eigen opgave)"),
    dict(label="04 · DE REEP", title="Waar komt die naam vandaan?", src="Tony's Chocolonely"),
    dict(label="04 · DE REEP", title="Waarom die rare stukken?", src="Tony's Chocolonely; Fortune"),
    dict(label="05 · DE GROEI", title="Van 5.000 repen naar een miljoenenbedrijf", src="Tony's FAIR-jaarverslag 24/25, via Grocery Gazette (feb. 2026)"),
    dict(label="06 · DE TWIST", title="Van de lijst geschrapt", src="FoodNavigator, 16 feb. 2021", dark=True),
    dict(label="06 · DE TWIST", title="Het antwoord van Tony's", src="Tony's Chocolonely; FoodNavigator (2021)", dark=True),
    dict(label="JOUW OORDEEL", title="Slimme zet of verraad?", src=""),
]


def stage(i, t):
    """Geeft (laag, cx, cy, scale, rot) lijst voor scène i op tijd t."""
    t0 = SCENES[i]
    lt = t - t0
    items = []
    if i == 0:
        s = lerp(1.25, 1.0, ease_out(prog(lt, 0, 0.6)))
        items.append((ill_poster(t0, t), 540, STAGE_Y + 20, s * 0.92, -3 + 2 * math.sin(t)))
        q = back_out(prog(t, T(4.56), 0.45))
        if q > 0:
            items.append((choc_bar(420, 230), 760, STAGE_Y + 330, q * 0.9, -14))
    elif i == 1:
        sw = T(11.4)
        if t < sw:
            q = back_out(prog(lt, 0.1, 0.5))
            items.append((ill_tv(t0, t), 540, STAGE_Y, 0.95 * q, 0))
        else:
            q = ease_out(prog(t, sw, 0.4))
            items.append((ill_map(t0, t), 540 + (1 - q) * 300, STAGE_Y + 20, 1.0, 0))
            items.append((cocoa_pod(120), 900 - (1 - q) * 100, STAGE_Y - 280, 0.9, 18 + 4 * math.sin(t * 2)))
    elif i == 2:
        items.append((ill_counter(t0, t), 540, STAGE_Y + 40, 1.0, 0))
    elif i == 3:
        q = back_out(prog(lt, 0.1, 0.5))
        items.append((ill_aangifte(t0, t), 540, STAGE_Y + 20, 0.95 * q, 2))
        st = T(25.4)
        if t >= st:
            sp = prog(t, st, 0.25)
            s = lerp(2.2, 1.0, ease_out(sp))
            items.append((stamp("CHOCOLADECRIMINEEL"), 540, STAGE_Y + 200, s * 0.9, -12))
    elif i == 4:
        items.append((ill_gavel(t0, t), 540, STAGE_Y + 30, 1.0, 0))
    elif i == 5:
        items.append((ill_bars(t0, t), 540, STAGE_Y + 30, 1.0, 0))
    elif i == 6:
        items.append((ill_name(t0, t), 540, STAGE_Y + 20, 1.0, 0))
    elif i == 7:
        items.append((ill_uneven(t0, t), 540, STAGE_Y + 30, 1.0, 0))
    elif i == 8:
        items.append((ill_growth(t0, t), 540, STAGE_Y + 30, 1.0, 0))
    elif i == 9:
        sw = T(65.9)
        if t < sw:
            q = back_out(prog(lt, 0.15, 0.5))
            sh = 0
            if T(63.0) < t < T(63.0) + 0.4:
                sh = 10 * math.sin((t - T(63.0)) * 80)
            items.append((ill_list(t0, t), 540 + sh, STAGE_Y + 20, 0.92 * q, -2))
        else:
            q = ease_out(prog(t, sw, 0.4))
            items.append((ill_factory(t0, t), 540, STAGE_Y + 40 + (1 - q) * 200, 1.0, 0))
    elif i == 10:
        q = back_out(prog(lt, 0.1, 0.5))
        items.append((ill_quote(t0, t), 540, STAGE_Y + 20, 0.95 * q, 0))
    elif i == 11:
        items.append((ill_vote(t0, t), 540, STAGE_Y + 30, 1.0, 0))
    return items


def scene_index(t):
    for i in range(len(SCENES) - 1):
        if SCENES[i] <= t < SCENES[i + 1]:
            return i
    return len(SCENES) - 2


def render_scene(i, t, with_hud=True):
    sc = SCN[i]
    dark = 1.0 if sc.get("dark") else 0.0
    if i == 9:
        dark = ease_out(prog(t, SCENES[9], 0.35))
    bg = background(round(dark * 10) / 10)
    off = int((t * 18) % 60)
    img = bg.crop((off, off, off + W, off + H)).convert("RGBA")
    # langzame camera-zoom op het podium
    lt = t - SCENES[i]
    zoom = 1.0 + 0.03 * lt / max(1, SCENES[i + 1] - SCENES[i])
    for lay, cx, cy, s, rot in stage(i, t):
        paste_layer(img, lay, cx, cy, s * zoom, rot)
    if with_hud:
        draw_header(img, t, sc["label"], sc["title"], SCENES[i], dark=dark > 0.5)
        draw_source(img, t, sc["src"], dark=dark > 0.5)
    return img


def frame(t):
    i = scene_index(t)
    img = render_scene(i, t)
    # overgang: nieuwe scène schuift in (whip) over 0.3 s
    tr = 0.3
    if i > 0 and t - SCENES[i] < tr:
        p = ease_in_out((t - SCENES[i]) / tr)
        prev = render_scene(i - 1, t)
        shift = int(W * p)
        comp = Image.new("RGBA", (W, H))
        comp.alpha_composite(prev.crop((shift, 0, W, H)), (0, 0))
        comp.alpha_composite(img.crop((0, 0, shift if shift > 0 else 1, H)), (W - shift if shift > 0 else W - 1, 0))
        img = comp.filter(ImageFilter.BoxBlur(int(10 * math.sin(math.pi * p)))) if 0 < p < 1 else img
    # flits bij de twist
    if SCENES[9] <= t < SCENES[9] + 0.25:
        q = 1 - (t - SCENES[9]) / 0.25
        img = Image.blend(img, Image.new("RGBA", (W, H), RED + (255,)), 0.55 * q)
    dark = SCN[i].get("dark", False)
    draw_chapters(img, t, SCENE_CH[i], dark=dark)
    draw_sub(img, t)
    # eindkaart-fade in de laatste 0.5s niet nodig; korte fade-in aan het begin
    if t < 0.12:
        img = Image.blend(Image.new("RGBA", (W, H), INK + (255,)), img, t / 0.12)
    return img.convert("RGB")


# ---------------------------------------------------------------- render


def render_chunk(args):
    k, f0, f1 = args
    out = os.path.join(ASSETS, f"_part{k}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(f0, f1):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close()
    p.wait()
    return out


def do_frames():
    total = int(DUR * FPS)
    nproc = os.cpu_count() or 2
    step = math.ceil(total / nproc)
    jobs = [(k, k * step, min(total, (k + 1) * step)) for k in range(nproc)]
    with Pool(nproc) as pool:
        parts = pool.map(render_chunk, jobs)
    lst = os.path.join(ASSETS, "_parts.txt")
    with open(lst, "w") as fh:
        for p in parts:
            fh.write(f"file '{p}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", os.path.join(ASSETS, "video_noaudio.mp4")], check=True)
    for p in parts:
        os.remove(p)
    os.remove(lst)


# ---------------------------------------------------------------- audio
SR = 44100


def sfx_track():
    n = int(DUR * SR) + SR
    trk = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(7)

    def add(sig, t, gain):
        i = int(t * SR)
        e = min(n, i + len(sig))
        trk[i:e] += sig[: e - i] * gain

    def whoosh(d=0.45):
        m = int(d * SR)
        noise = rng.standard_normal(m).astype(np.float32)
        # eenvoudige band-sweep met een lopend gemiddelde
        out = np.zeros(m, dtype=np.float32)
        acc = 0.0
        for j in range(m):
            a = 0.02 + 0.25 * (j / m)
            acc += a * (noise[j] - acc)
            out[j] = acc
        env = np.sin(np.linspace(0, np.pi, m)) ** 2
        return out * env * 3.0

    def pop(f=880, d=0.12):
        m = int(d * SR)
        tt = np.arange(m) / SR
        return (np.sin(2 * np.pi * f * tt * (1 + 2 * tt)) * np.exp(-tt * 40)).astype(np.float32)

    def thud(d=0.35):
        m = int(d * SR)
        tt = np.arange(m) / SR
        s = np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 12)
        s += 0.4 * rng.standard_normal(m) * np.exp(-tt * 40)
        return s.astype(np.float32)

    w = whoosh()
    for s in SCENES[1:-1]:
        add(w, s - 0.12, 0.10)
    add(thud(), T(4.56), 0.6)            # reep valt in beeld
    add(thud(), T(25.4), 0.8)            # stempel
    add(thud(), T(27.9), 0.9)            # hamer
    add(pop(660), T(32.3), 0.35)
    add(pop(990), T(34.9), 0.35)
    add(pop(1200), T(34.9) + 1.0, 0.3)
    add(pop(700), T(38.2), 0.3)
    add(pop(880), T(41.2), 0.3)
    add(thud(), T(63.0), 0.7)            # doorgestreept
    add(thud(0.6), SCENES[9], 0.9)       # twist
    add(pop(740), T(76.14), 0.3)
    add(pop(520), T(79.05), 0.3)
    return trk


def do_audio():
    sfx = sfx_track()
    path = os.path.join(ASSETS, "sfx.wav")
    pcm = np.clip(sfx, -1, 1)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((pcm * 32767).astype(np.int16).tobytes())
    vo = os.path.join(ASSETS, "voiceover.mp3")
    mu = os.path.join(ASSETS, "music.mp3")
    out = os.path.join(ASSETS, "mix.wav")
    fc = (
        f"[0:a]atempo={TEMPO},loudnorm=I=-16:TP=-1.5:LRA=9,asplit=2[vo][vosc];"
        f"[1:a]atrim=0:{DUR:.2f},volume=0.20,afade=t=in:d=0.4,afade=t=out:st={DUR-1.6:.2f}:d=1.6[mu];"
        f"[mu][vosc]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=350[duck];"
        f"[2:a]volume=0.9[fx];"
        f"[vo][duck][fx]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR:.2f},"
        f"alimiter=limit=0.95[out]"
    )
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vo, "-i", mu, "-i", path,
                    "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", out], check=True)


def do_mux():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(ASSETS, "video_noaudio.mp4"),
                    "-i", os.path.join(ASSETS, "mix.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", os.path.join(HERE, "Final_Video.mp4")], check=True)


# ---------------------------------------------------------------- cover


def do_cover():
    img = background(0).crop((0, 0, W, H)).convert("RGBA")
    d = ImageDraw.Draw(img)
    draw_text(d, (60, 92), "DE ZOLDERKAMER", font(XB, 30), mix(INK, GREY, 0.35))
    d.ellipse((330, 100, 344, 114), fill=RED)
    poster = ill_poster(0, 99)
    paste_layer(img, poster, 540, 1000, 0.95, -4)
    paste_layer(img, choc_bar(420, 230), 790, 1330, 0.95, -14)
    rrect(d, (60, 190, 470, 256), 33, fill=RED)
    draw_text(d, (265, 223), "WAARGEBEURD", font(BLACK, 40), WHITE, "mm")
    f = font(BLACK, 118)
    y = 300
    for line in ["Hij gaf zichzelf", "aan. Voor", "chocola."]:
        draw_text(d, (60, y), line, f, INK)
        y += 128
    rrect(d, (60, 1600, 1020, 1700), 50, fill=INK)
    draw_text(d, (540, 1650), "Het verhaal achter Tony's Chocolonely", font(XB, 42), YEL, "mm")
    img.convert("RGB").save(os.path.join(HERE, "Cover.png"))


# ---------------------------------------------------------------- storyboard
BOARD = [
    "HOOK — 'Gezocht'-poster zoomt in, reep valt in beeld bij 'Hij at chocola' (thud). Titel woord-voor-woord.",
    "CONTEXT — Retro tv 'Keuringsdienst van Waarde'; whip naar gestileerde kaart, pins vallen op Ivoorkust en Ghana.",
    "CIJFER — Teller loopt naar 1.560.000; raster van kind-iconen kleurt in. Bron NORC 2020.",
    "AANGIFTE — Proces-verbaal schrijft zichzelf vol; rode stempel 'CHOCOLADECRIMINEEL' slaat neer.",
    "RECHTER — Hamer slaat, impactlijnen, pil 'Rechter 2007: geen vervolging'.",
    "EERSTE REEP — Staafgrafiek 5.000 gemaakt vs 15.000 besteld + badge '3× zoveel'.",
    "NAAM — TEUN doorgestreept → TONY; LONELY → CHOCO+LONELY.",
    "ONGELIJKE STUKKEN — Reep met ongelijke stukken valt uiteen; pil 'Ongelijk = de keten'.",
    "GROEI — Twee meetpunten (2005 → 2024/25), teller naar €240 mln, badge 'Grootste markt: VS'.",
    "TWIST — Rode flits, achtergrond wordt donker; lijst 'Slaafvrije chocola', Tony's wordt doorgestreept; fabriek Barry Callebaut.",
    "STANDPUNT — Quotekaart (vrij vertaald) over traceerbaarheid op schaal.",
    "AFSLUITING — Twee kaarten SLIM vs VERRAAD + 'Wat vind jij?'. Alle hoofdstukken afgevinkt.",
]


def do_board():
    pages = []
    per = 4
    thumbs = []
    for i in range(len(SCN)):
        t = min(SCENES[i + 1] - 0.15, SCENES[i] + max(1.4, (SCENES[i + 1] - SCENES[i]) * 0.8))
        thumbs.append((i, t, frame(t)))
    for k in range(0, len(thumbs), per):
        page = Image.new("RGB", (1754, 2480), WHITE)   # A4 @150dpi
        d = ImageDraw.Draw(page)
        draw_text(d, (100, 80), "Storyboard — Tony's Chocolonely  |  De Zolderkamer", font(BLACK, 48), INK)
        draw_text(d, (100, 145), f"Pagina {k // per + 1}/{math.ceil(len(thumbs) / per)}  ·  9:16  ·  {DUR:.1f} s  ·  30 fps",
                  font(MED, 30), GREY)
        for j, (i, t, im) in enumerate(thumbs[k:k + per]):
            y = 240 + j * 550
            th = im.resize((288, 512))
            page.paste(th, (100, y))
            d.rectangle((100, y, 388, y + 512), outline=GREY, width=2)
            a, b = SCENES[i], SCENES[i + 1]
            draw_text(d, (440, y + 10), f"Scène {i + 1:02d}  ·  {a:05.2f}s – {b:05.2f}s", font(BLACK, 38), INK)
            draw_text(d, (440, y + 64), "Hoofdstuk: " + CHAPTERS[SCENE_CH[i]], font(SEMI, 28), RED)
            yy = y + 110
            for line in wrap(BOARD[i], font(MED, 28), 1180):
                draw_text(d, (440, yy), line, font(MED, 28), INK)
                yy += 40
            vo = " ".join(s for a2, b2, s in SENT if a <= a2 < b)
            yy += 14
            draw_text(d, (440, yy), "VO:", font(XB, 26), GREY)
            yy += 36
            for line in wrap("“" + vo + "”", font(MED, 26), 1180)[:6]:
                draw_text(d, (440, yy), line, font(MED, 26), GREY)
                yy += 36
            draw_text(d, (440, y + 470), "Bron in beeld: " + (SCN[i]["src"] or "—"), font(MED, 24), GREY)
        pages.append(page)
    pages[0].save(os.path.join(HERE, "Storyboard.pdf"), save_all=True, append_images=pages[1:], resolution=150)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd == "still":
        t = float(sys.argv[2])
        frame(t).save(sys.argv[3])
    if cmd in ("frames", "all"):
        do_frames()
    if cmd in ("audio", "all"):
        do_audio()
    if cmd in ("mux", "all"):
        do_mux()
    if cmd in ("cover", "all"):
        do_cover()
    if cmd in ("board", "all"):
        do_board()
