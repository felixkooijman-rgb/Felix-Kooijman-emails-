"""Generieke, data-gedreven scènes voor De Zolderkamer-reels (echte foto's + pills + tellers).

Een scène = lijst van elementen. Elk element is een dict met 'k' (soort) en 'at' = (zin, fractie)
waarop het verschijnt; optioneel 'till' = (zin, fractie) waarop het weer verdwijnt.
Soorten: photo, pill, text, count, name, person, stamp, vote.
"""
import math
import os

from PIL import Image, ImageDraw

from zk import (BG, BLACK, DARK_BG, GREY, INK, RED, WHITE, XB, draw_text, ease_out, font, lerp, mix, paste_layer,
                pill, prog, stamp)
from zkphoto import fade, name_card, person, photo_card, pop_q, vote


def make_ill(spec, S, P):
    """spec: lijst van lijsten met element-dicts. S(i, f) -> seconden in VO. P(naam) -> pad naar foto."""

    def build(items, dark):
        def ill(R, t0, t):
            im = Image.new("RGBA", (960, 780), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            bg = DARK_BG if dark else BG
            for it in items:
                at = it.get("at")
                ts = t0 + 0.05 if at is None else R.T(S(*at))
                if t < ts:
                    continue
                vis = 1.0
                if "till" in it:
                    vis = 1 - fade(t, R.T(S(*it["till"])), 0.35)
                    if vis <= 0.01:
                        continue
                q = pop_q(t, ts, it.get("dur", 0.45)) * vis
                k = it["k"]
                x, y = it.get("x", 480), it.get("y", 300)
                if k == "photo":
                    if q > 0.05 and not os.path.exists(P(it["f"])):
                        from zk import shadow_card
                        c, _ = shadow_card(it.get("w", 460), it.get("h") or it.get("w", 460), 34, (200, 195, 188))
                        paste_layer(im, c, x, y, q, it.get("rot", 0))
                    elif q > 0.05:
                        rot = it.get("rot", 0) + it.get("sway", 1.5) * math.sin(t * 1.6 + x)
                        paste_layer(im, photo_card(P(it["f"]), it.get("w", 460), it.get("h"),
                                                   crop=it.get("crop", (0.5, 0.5)), zoom=it.get("zoom", 1.0)),
                                    x, y, q, rot)
                elif k == "pill":
                    pill(d, x, y, it["t"], q, fill=it.get("fill", INK), fg=it.get("fg", WHITE),
                         size=it.get("size", 42), h=it.get("h", 92))
                elif k == "text":
                    p = fade(t, ts) * vis
                    col = it.get("col", WHITE if dark else INK)
                    draw_text(d, (x, y), it["t"], font(it.get("font", BLACK), it.get("size", 60)), mix(bg, col, p),
                              "mm")
                elif k == "count":
                    c = ease_out(prog(t, ts, it.get("dur", 1.6)))
                    v = it.get("start", 0) + (it["to"] - it.get("start", 0)) * c
                    s = it.get("fmt", "{:.0f}").format(v)
                    s = s.replace(",", "X").replace(".", ",").replace("X", ".") if it.get("nl", True) else s
                    col = it.get("col", WHITE if dark else INK)
                    draw_text(d, (x, y), it.get("pre", "") + s + it.get("suf", ""),
                              font(BLACK, it.get("size", 150)), mix(bg, col, min(1, c * 3) * vis), "mm")
                    if it.get("label"):
                        draw_text(d, (x, y + it.get("size", 150) * 0.72), it["label"], font(XB, 40),
                                  mix(bg, it.get("lcol", GREY), min(1, c * 3) * vis), "mm")
                elif k == "name":
                    if q > 0.05:
                        paste_layer(im, name_card(it["t"], it.get("sub", ""), it.get("w", 420),
                                                  fill=it.get("fill", WHITE), fg=it.get("fg", INK),
                                                  size=it.get("size", 38)), x, y, q, it.get("rot", 0))
                elif k == "person":
                    if q > 0.05:
                        paste_layer(im, person(it.get("s", 0.85), it.get("col", INK)), x, y, q)
                elif k == "stamp":
                    s = lerp(2.0, 1.0, ease_out(prog(t, ts, 0.25)))
                    paste_layer(im, stamp(it["t"], col=it.get("col", RED), size=it.get("size", 62)), x, y, s * vis,
                                it.get("rot", -8))
                elif k == "vote":
                    a2 = it["at2"]
                    vote(d, pop_q(t, ts), pop_q(t, R.T(S(*a2))), fade(t, R.T(S(a2[0], a2[1] + 0.6))),
                         it["left"], it["right"], bg, **{c: it[c] for c in ("lcol", "rcol") if c in it})
            return im
        return ill

    return [build(items, dark) for items, dark in spec]


SFX_KINDS = {"photo": 0.25, "pill": 0.3, "name": 0.3, "person": 0.25, "count": 0.3, "vote": 0.3}


def auto_sfx(spec, S, twist_scene):
    """Pop bij elk element, thud bij stempels, scene-whoosh bij de twist."""
    out, seen = [], set()
    pitches = [520, 600, 700, 780, 880, 940, 990]
    n = 0
    for sc, (items, _) in enumerate(spec):
        for it in items:
            at = it.get("at")
            if at is None:
                continue
            key = round(S(*at), 2)
            if key in seen:
                continue
            seen.add(key)
            if it["k"] == "stamp":
                out.append(("thud", S(*at), 0.8))
            elif it["k"] in SFX_KINDS:
                out.append(("pop", S(*at), SFX_KINDS[it["k"]], pitches[n % len(pitches)]))
                n += 1
    out.append(("scene", twist_scene, 0.8))
    return out
