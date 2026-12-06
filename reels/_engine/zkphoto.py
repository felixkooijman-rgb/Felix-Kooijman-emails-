"""Hulpjes voor Reels met echte productfoto's en een voice-over die later binnenkomt."""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFilter

from zk import (text_size, BLACK, GREY, GRN, INK, RED, SEMI, WHITE, XB, back_out, draw_text, ease_out, font, mix, prog,
                rrect, shadow_card)


def load_timings(here, text):
    """Assets/timings.json = [[start, eind], ...] per zin; anders een schatting (alleen voor previews)."""
    tf = os.path.join(here, "Assets", "timings.json")
    if os.path.exists(tf):
        tim = json.load(open(tf))
    else:
        tim, t = [], 0.0
        for s in text:
            d = max(0.6, len(s) / 14.0)
            tim.append([t, t + d])
            t += d + 0.45
    assert len(tim) == len(text), (len(tim), len(text))
    return tim


def with_shadow(im, blur=18, off=14, alpha=90):
    pad = blur * 2 + off
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(im.getchannel("A").point(lambda v: v * alpha // 255))
    out.alpha_composite(sh, (pad + off // 2, pad + off))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(im, (pad, pad))
    return out


_cache = {}


def photo_card(path, w, h=None, r=34, crop=(0.5, 0.5), zoom=1.0, border=0):
    """Foto als afgeronde kaart met schaduw (werkt voor foto's met én zonder transparantie)."""
    h = h or w
    key = ("card", path, w, h, r, crop, zoom, border)
    if key in _cache:
        return _cache[key]
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, WHITE + (255,))
    bg.alpha_composite(im)
    im = bg
    sc = max(w / im.width, h / im.height) * zoom
    im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    x = int((im.width - w) * crop[0])
    y = int((im.height - h) * crop[1])
    im = im.crop((x, y, x + w, y + h))
    if border:
        card = Image.new("RGBA", (w + border * 2, h + border * 2), WHITE + (255,))
        card.alpha_composite(im, (border, border))
        im = card
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    im.putalpha(mask)
    out = with_shadow(im, 20, 16, 100)
    _cache[key] = out
    return out


def cutout(path, h):
    """Vrijstaande productfoto (PNG met transparantie), bijgesneden en geschaald op hoogte."""
    key = ("cut", path, h)
    if key in _cache:
        return _cache[key]
    im = Image.open(path).convert("RGBA")
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    w = int(im.width * h / im.height)
    out = with_shadow(im.resize((w, h), Image.LANCZOS))
    _cache[key] = out
    return out


def person(s, col):
    im = Image.new("RGBA", (int(300 * s), int(320 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 150 * s
    d.ellipse((cx - 60 * s, 10 * s, cx + 60 * s, 130 * s), fill=col)
    d.pieslice((cx - 135 * s, 145 * s, cx + 135 * s, 415 * s), 180, 360, fill=col)
    return im


def name_card(title, sub, w=420, fill=WHITE, fg=INK, sub_fg=GREY, size=38):
    card, pad = shadow_card(w, 120, 24, fill, shadow=10)
    d = ImageDraw.Draw(card)
    draw_text(d, (pad + w / 2, pad + 44), title, font(BLACK, size), fg, "mm")
    draw_text(d, (pad + w / 2, pad + 88), sub, font(SEMI, 26), sub_fg, "mm")
    return card


def vote(d, p1, p2, q, left, right, bg, lcol=GRN, rcol=RED):
    """Twee stemkaarten. left/right = (grote regels, kleine regels)."""
    for p, (big, small), x0, col in ((p1, left, 60, lcol), (p2, right, 510, rcol)):
        if p <= 0:
            continue
        rrect(d, (x0, 120 + 80 * (1 - p), x0 + 390, 560), 40, fill=col)
        cx = x0 + 195
        y = 300 - 40 * (len(big) - 1)
        for ln in big:
            sz = 72 if len(ln) > 6 else 92
            while sz > 40 and text_size(ln, font(BLACK, sz))[0] > 350:
                sz -= 4
            draw_text(d, (cx, y), ln, font(BLACK, sz), WHITE, "mm")
            y += 80
        y = 430
        for ln in small:
            draw_text(d, (cx, y), ln, font(XB, 34), WHITE, "mm")
            y += 44
    if p1 > 0 and p2 > 0:
        r = 60 * p2
        d.ellipse((480 - r, 340 - r, 480 + r, 340 + r), fill=INK)
        draw_text(d, (480, 340), "OF", font(BLACK, int(44 * max(p2, 0.1))), WHITE, "mm")
    if q > 0:
        draw_text(d, (480, 660), "Wat vind jij? Zeg het in de reacties.", font(XB, 40), mix(bg, INK, q), "mm")


def pop_q(t, ts, dur=0.45):
    return back_out(prog(t, ts, dur))


def fade(t, ts, dur=0.4):
    return ease_out(prog(t, ts, dur))


def sound_waves(d, cx, cy, t, col=RED, n=3, r0=40, step=40, width=10):
    for k in range(n):
        ph = (t * 1.2 + k / n) % 1
        r = r0 + step * k + 10 * ph
        d.arc((cx - r, cy - r, cx + r, cy + r), -45, 45, fill=col, width=width)
        d.arc((cx - r, cy - r, cx + r, cy + r), 135, 225, fill=col, width=width)


def stage_from(ill):
    def stage(R, i, t, t0):
        from zk import STAGE_Y
        lay = ill[i](R, t0, t)
        q = ease_out(prog(t, t0, 0.35))
        return [(lay, 540, STAGE_Y + 75 + (1 - q) * 40, 1.0, 0)]
    return stage


def hexagons(d, cx, cy, size, rows, cols, col, n_vis=None, outline=None):
    k = 0
    for r in range(rows):
        for c in range(cols):
            if n_vis is not None and k >= n_vis:
                return
            x = cx + (c - cols / 2) * size * 1.75 + (r % 2) * size * 0.875
            y = cy + (r - rows / 2) * size * 1.5
            pts = [(x + size * math.cos(math.radians(60 * j + 30)), y + size * math.sin(math.radians(60 * j + 30)))
                   for j in range(6)]
            d.polygon(pts, fill=col, outline=outline)
            k += 1
