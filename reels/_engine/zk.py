"""De Zolderkamer – herbruikbare Reel-motor (huisstijl, HUD, render, audio, storyboard).

Een project-script maakt een `Reel(...)` aan met zinnen, scènes en een `stage`-functie
die per scène de illustratielagen teruggeeft, en roept `reel.cli()` aan.
"""
import math
import os
import subprocess
import sys
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30

# ---------------------------------------------------------------- huisstijl
BG = (244, 236, 224)
GRID = (230, 220, 205)
INK = (26, 22, 20)
RED = (222, 52, 44)
YEL = (247, 196, 64)
GRN = (46, 150, 90)
BLUE = (40, 96, 200)
GREY = (128, 118, 108)
WHITE = (255, 255, 255)
PAPER = (255, 251, 243)
DARK_BG = (24, 18, 16)

FD = "/usr/share/fonts/opentype/inter/"
BLACK = "InterDisplay-Black"
XB = "InterDisplay-ExtraBold"
BOLD = "InterDisplay-Bold"
SEMI = "Inter-SemiBold"
MED = "Inter-Medium"
_fc = {}


def font(name, size):
    key = (name, int(size))
    if key not in _fc:
        _fc[key] = ImageFont.truetype(FD + name + ".otf", int(size))
    return _fc[key]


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
    x0, y0, x1, y1 = box
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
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


def cross(d, cx, cy, s, fill, width=6):
    d.line([(cx - s / 2, cy - s / 2), (cx + s / 2, cy + s / 2)], fill=fill, width=width)
    d.line([(cx + s / 2, cy - s / 2), (cx - s / 2, cy + s / 2)], fill=fill, width=width)


def stamp(text, col=RED, size=64):
    f = font(BLACK, size)
    tw, th = text_size(text, f)
    im = Image.new("RGBA", (tw + 90, int(size * 2.3)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, (8, 8, im.width - 8, im.height - 8), 18, outline=col, width=10)
    draw_text(d, (im.width / 2, im.height / 2), text, f, col, "mm")
    return im


def pill(d, cx, cy, text, q, fill=INK, fg=WHITE, size=40, padx=40, h=86):
    """Pil die vanuit het midden openklapt (q = 0..1+)."""
    if q <= 0.05:
        return
    f = font(BLACK, size)
    tw, _ = text_size(text, f)
    half = (tw / 2 + padx) * min(q, 1.1)
    rrect(d, (cx - half, cy - h / 2, cx + half, cy + h / 2), h / 2, fill=fill)
    if q > 0.8:
        draw_text(d, (cx, cy), text, f, fg, "mm")


def counter_text(v, prefix="", suffix="", sep="."):
    return prefix + f"{int(v):,}".replace(",", sep) + suffix


# ---------------------------------------------------------------- achtergrond
_bg_cache = {}


def background(dark=0.0):
    key = round(dark, 1)
    if key in _bg_cache:
        return _bg_cache[key]
    base = mix(BG, DARK_BG, key)
    g = mix(GRID, (44, 34, 30), key)
    im = Image.new("RGB", (W + 120, H + 120), base)
    d = ImageDraw.Draw(im)
    for x in range(0, W + 120, 60):
        d.line([(x, 0), (x, H + 120)], fill=g, width=2)
    for y in range(0, H + 120, 60):
        d.line([(0, y), (W + 120, y)], fill=g, width=2)
    v = Image.new("L", (W + 120, H + 120), 0)
    ImageDraw.Draw(v).ellipse((-300, -200, W + 420, H + 320), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(220))
    dim = Image.new("RGB", im.size, mix(base, (0, 0, 0), 0.18))
    im = Image.composite(im, dim, v)
    _bg_cache[key] = im
    return im


STAGE_Y = 820


# ---------------------------------------------------------------- Reel
class Reel:
    def __init__(self, here, title, sentences, scene_starts, chapters, scene_ch, scenes, stage,
                 vo_len, sfx_cues=(), board=(), tempo=1.08, tail=1.4, twist_scene=None,
                 cover=None, music_gain=0.20):
        self.here = here
        self.assets = os.path.join(here, "Assets")
        self.title = title
        self.tempo = tempo
        self.sc = 1.0 / tempo
        self.dur = vo_len * self.sc + tail
        self.sent = [(a * self.sc, b * self.sc, s) for a, b, s in sentences]
        self.scenes = [s * self.sc for s in scene_starts] + [self.dur]
        self.chapters = chapters
        self.scene_ch = scene_ch
        self.meta = scenes
        self.stage_fn = stage
        self.sfx_cues = sfx_cues
        self.board = board
        self.twist = twist_scene
        self.cover_fn = cover
        self.music_gain = music_gain
        self.subs = self._chunks()

    # tijd
    def T(self, orig):
        return orig * self.sc

    def _chunks(self):
        out = []
        for a, b, s in self.sent:
            words = s.split()
            groups, cur = [], []
            for w in words:
                cur.append(w)
                if len(cur) >= 4 or (w[-1] in ",:?." and len(cur) >= 2):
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
                dd = (b - a) * len(" ".join(g)) / total
                out.append((t, t + dd, " ".join(g)))
                t += dd
        return out

    # HUD
    def draw_header(self, img, t, label, title, t0, dark=False):
        d = ImageDraw.Draw(img)
        fg = WHITE if dark else INK
        draw_text(d, (60, 92), "DE ZOLDERKAMER", font(XB, 30), mix(fg, GREY, 0.35))
        d.ellipse((330, 100, 344, 114), fill=RED)
        p = ease_out(prog(t, t0 + 0.05, 0.35))
        if p > 0:
            f = font(XB, 30)
            tw, _ = text_size(label, f)
            rrect(d, (60, 160, 60 + (tw + 44) * p, 212), 26, fill=RED)
            if p > 0.6:
                draw_text(d, (82, 170), label, f, WHITE)
        f = font(BLACK, 92)
        lines = wrap(title, f, 960)
        if len(lines) > 2:
            f = font(BLACK, 78)
            lines = wrap(title, f, 960)
        y, k = 236, 0
        bgc = DARK_BG if dark else BG
        for line in lines:
            x = 60
            for w in line.split():
                pw = ease_out(prog(t, t0 + 0.12 + k * 0.06, 0.4))
                if pw > 0:
                    draw_text(d, (x, y + (1 - pw) * 40), w, f, mix(bgc, fg, pw))
                x += text_size(w + " ", f)[0] + 4
                k += 1
            y += int(f.size * 1.13)

    def draw_chapters(self, img, t, ci, dark=False):
        d = ImageDraw.Draw(img)
        n = len(self.chapters)
        x0, x1, y = 60, 940, 1440
        seg = (x1 - x0) / n
        rrect(d, (x0 - 10, y - 14, x1 + 10, y + 96), 26, fill=(52, 42, 38) if dark else (225, 214, 198))
        for i, name in enumerate(self.chapters):
            cx = x0 + seg * i + seg / 2
            done = i < ci or (ci == n - 1 and i == ci and t > self.scenes[-2] + 0.5)
            cur = i == ci and not done
            r = 22
            if done:
                d.ellipse((cx - r, y + 6, cx + r, y + 6 + 2 * r), fill=GRN)
                check(d, cx, y + 6 + r, 26, WHITE, 6)
            elif cur:
                rr = r * (1 + 0.08 * math.sin(t * 6))
                d.ellipse((cx - rr, y + 6 + r - rr, cx + rr, y + 6 + r + rr), fill=RED)
                draw_text(d, (cx, y + 6 + r), "?", font(BLACK, 30), WHITE, "mm")
            else:
                d.ellipse((cx - r, y + 6, cx + r, y + 6 + 2 * r), outline=GREY, width=4)
                draw_text(d, (cx, y + 6 + r), "?", font(BLACK, 28), GREY, "mm")
            col = (WHITE if dark else INK) if (cur or done) else GREY
            fs = 21 if len(name) <= 9 else 18
            draw_text(d, (cx, y + 74), name.upper(), font(XB, fs), col, "mm")
            if i < n - 1:
                lx = cx + r + 8
                d.line([(lx, y + 6 + r), (lx + seg - 2 * r - 16, y + 6 + r)], fill=GRN if i < ci else GREY, width=3)

    def draw_sub(self, img, t):
        cur = None
        for a, b, s in self.subs:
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

    def draw_source(self, img, src, dark=False):
        if src:
            draw_text(ImageDraw.Draw(img), (60, 1588), "Bron: " + src, font(MED, 26),
                      (170, 160, 150) if dark else GREY)

    # render
    def scene_index(self, t):
        for i in range(len(self.scenes) - 1):
            if self.scenes[i] <= t < self.scenes[i + 1]:
                return i
        return len(self.scenes) - 2

    def is_dark(self, i):
        return bool(self.meta[i].get("dark"))

    def render_scene(self, i, t):
        sc = self.meta[i]
        dark = 1.0 if self.is_dark(i) else 0.0
        if dark and i > 0 and not self.is_dark(i - 1):
            dark = ease_out(prog(t, self.scenes[i], 0.35))
        bg = background(round(dark * 10) / 10)
        off = int((t * 18) % 60)
        img = bg.crop((off, off, off + W, off + H)).convert("RGBA")
        lt = t - self.scenes[i]
        zoom = 1.0 + 0.03 * lt / max(1, self.scenes[i + 1] - self.scenes[i])
        for lay, cx, cy, s, rot in self.stage_fn(self, i, t, self.scenes[i]):
            paste_layer(img, lay, cx, cy, s * zoom, rot)
        self.draw_header(img, t, sc["label"], sc["title"], self.scenes[i], dark=dark > 0.5)
        self.draw_source(img, sc.get("src", ""), dark=dark > 0.5)
        return img

    def frame(self, t):
        i = self.scene_index(t)
        img = self.render_scene(i, t)
        tr = 0.3
        if i > 0 and t - self.scenes[i] < tr:
            p = ease_in_out((t - self.scenes[i]) / tr)
            if 0 < p < 1:
                prev = self.render_scene(i - 1, t)
                shift = max(1, int(W * p))
                comp = Image.new("RGBA", (W, H))
                comp.alpha_composite(prev.crop((shift, 0, W, H)), (0, 0))
                comp.alpha_composite(img.crop((0, 0, shift, H)), (W - shift, 0))
                img = comp.filter(ImageFilter.BoxBlur(int(10 * math.sin(math.pi * p))))
        if self.twist is not None and self.scenes[self.twist] <= t < self.scenes[self.twist] + 0.25:
            q = 1 - (t - self.scenes[self.twist]) / 0.25
            img = Image.blend(img, Image.new("RGBA", (W, H), RED + (255,)), 0.55 * q)
        self.draw_chapters(img, t, self.scene_ch[i], dark=self.is_dark(i))
        self.draw_sub(img, t)
        if t < 0.12:
            img = Image.blend(Image.new("RGBA", (W, H), INK + (255,)), img, t / 0.12)
        return img.convert("RGB")

    def _render_chunk(self, args):
        k, f0, f1 = args
        out = os.path.join(self.assets, f"_part{k}.mp4")
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                              "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for n in range(f0, f1):
            p.stdin.write(self.frame(n / FPS).tobytes())
        p.stdin.close()
        p.wait()
        return out

    def do_frames(self):
        total = int(self.dur * FPS)
        nproc = os.cpu_count() or 2
        step = math.ceil(total / nproc)
        jobs = [(k, k * step, min(total, (k + 1) * step)) for k in range(nproc)]
        with Pool(nproc) as pool:
            parts = pool.map(self._render_chunk, jobs)
        lst = os.path.join(self.assets, "_parts.txt")
        with open(lst, "w") as fh:
            for p in parts:
                fh.write(f"file '{p}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                        "-c", "copy", os.path.join(self.assets, "video_noaudio.mp4")], check=True)
        for p in parts:
            os.remove(p)
        os.remove(lst)

    # audio
    def sfx_track(self):
        SR = 44100
        n = int(self.dur * SR) + SR
        trk = np.zeros(n, dtype=np.float32)
        rng = np.random.default_rng(7)

        def add(sig, t, gain):
            i = max(0, int(t * SR))
            e = min(n, i + len(sig))
            trk[i:e] += sig[: e - i] * gain

        def whoosh(d=0.45):
            m = int(d * SR)
            noise = rng.standard_normal(m).astype(np.float32)
            out = np.zeros(m, dtype=np.float32)
            acc = 0.0
            for j in range(m):
                acc += (0.02 + 0.25 * (j / m)) * (noise[j] - acc)
                out[j] = acc
            return out * np.sin(np.linspace(0, np.pi, m)) ** 2 * 3.0

        def pop(f=880, d=0.12):
            tt = np.arange(int(d * SR)) / SR
            return (np.sin(2 * np.pi * f * tt * (1 + 2 * tt)) * np.exp(-tt * 40)).astype(np.float32)

        def thud(d=0.35):
            m = int(d * SR)
            tt = np.arange(m) / SR
            s = np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 12) + 0.4 * rng.standard_normal(m) * np.exp(-tt * 40)
            return s.astype(np.float32)

        w = whoosh()
        for s in self.scenes[1:-1]:
            add(w, s - 0.12, 0.10)          # zacht overgangsgeluid
        for kind, t_orig, gain, *arg in self.sfx_cues:
            t = self.T(t_orig) if kind != "scene" else None
            if kind == "pop":
                add(pop(*arg), t, gain)
            elif kind == "thud":
                add(thud(*arg), t, gain)
            elif kind == "scene":        # impact bij begin van scène nr t_orig
                add(thud(0.6), self.scenes[int(t_orig)], gain)
        return trk, SR

    def do_audio(self):
        sfx, SR = self.sfx_track()
        path = os.path.join(self.assets, "sfx.wav")
        with wave.open(path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes((np.clip(sfx, -1, 1) * 32767).astype(np.int16).tobytes())
        D = self.dur
        fc = (
            f"[0:a]atempo={self.tempo},loudnorm=I=-16:TP=-1.5:LRA=9,asplit=2[vo][vosc];"
            f"[1:a]atrim=0:{D:.2f},volume={self.music_gain},afade=t=in:d=0.4,afade=t=out:st={D-1.6:.2f}:d=1.6[mu];"
            f"[mu][vosc]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=350[duck];"
            f"[2:a]volume=0.9[fx];"
            f"[vo][duck][fx]amix=inputs=3:normalize=0:duration=longest,atrim=0:{D:.2f},alimiter=limit=0.95[out]"
        )
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(self.assets, "voiceover.mp3"),
                        "-i", os.path.join(self.assets, "music.mp3"), "-i", path, "-filter_complex", fc,
                        "-map", "[out]", "-ar", "48000", "-ac", "2", os.path.join(self.assets, "mix.wav")], check=True)

    def do_mux(self):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(self.assets, "video_noaudio.mp4"),
                        "-i", os.path.join(self.assets, "mix.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", os.path.join(self.here, "Final_Video.mp4")], check=True)

    # cover
    def cover_base(self, label, lines, footer):
        img = background(0).crop((0, 0, W, H)).convert("RGBA")
        d = ImageDraw.Draw(img)
        draw_text(d, (60, 92), "DE ZOLDERKAMER", font(XB, 30), mix(INK, GREY, 0.35))
        d.ellipse((330, 100, 344, 114), fill=RED)
        f = font(BLACK, 40)
        tw, _ = text_size(label, f)
        rrect(d, (60, 190, 60 + tw + 70, 256), 33, fill=RED)
        draw_text(d, (60 + (tw + 70) / 2, 223), label, f, WHITE, "mm")
        f = font(BLACK, 118)
        y = 300
        for line in lines:
            draw_text(d, (60, y), line, f, INK)
            y += 128
        rrect(d, (60, 1600, 1020, 1700), 50, fill=INK)
        draw_text(d, (540, 1650), footer, font(XB, 42), YEL, "mm")
        return img

    def do_cover(self):
        img = self.cover_fn(self)
        img.convert("RGB").save(os.path.join(self.here, "Cover.png"))
        img.convert("RGB").save(os.path.join(self.here, "Cover.jpg"), quality=92)

    # storyboard
    def do_board(self):
        thumbs = []
        for i in range(len(self.meta)):
            a, b = self.scenes[i], self.scenes[i + 1]
            thumbs.append((i, self.frame(min(b - 0.15, a + max(1.4, (b - a) * 0.8)))))
        pages, per = [], 4
        npages = math.ceil(len(thumbs) / per)
        for k in range(0, len(thumbs), per):
            page = Image.new("RGB", (1754, 2480), WHITE)
            d = ImageDraw.Draw(page)
            draw_text(d, (100, 80), f"Storyboard — {self.title}  |  De Zolderkamer", font(BLACK, 48), INK)
            draw_text(d, (100, 145), f"Pagina {k // per + 1}/{npages}  ·  9:16  ·  {self.dur:.1f} s  ·  30 fps",
                      font(MED, 30), GREY)
            for j, (i, im) in enumerate(thumbs[k:k + per]):
                y = 240 + j * 550
                page.paste(im.resize((288, 512)), (100, y))
                d.rectangle((100, y, 388, y + 512), outline=GREY, width=2)
                a, b = self.scenes[i], self.scenes[i + 1]
                draw_text(d, (440, y + 10), f"Scène {i + 1:02d}  ·  {a:05.2f}s – {b:05.2f}s", font(BLACK, 38), INK)
                draw_text(d, (440, y + 64), "Hoofdstuk: " + self.chapters[self.scene_ch[i]], font(SEMI, 28), RED)
                yy = y + 110
                for line in wrap(self.board[i], font(MED, 28), 1180):
                    draw_text(d, (440, yy), line, font(MED, 28), INK)
                    yy += 40
                vo = " ".join(s for a2, b2, s in self.sent if a <= a2 < b)
                yy += 14
                draw_text(d, (440, yy), "VO:", font(XB, 26), GREY)
                yy += 36
                for line in wrap("“" + vo + "”", font(MED, 26), 1180)[:6]:
                    draw_text(d, (440, yy), line, font(MED, 26), GREY)
                    yy += 36
                draw_text(d, (440, y + 470), "Bron in beeld: " + (self.meta[i].get("src") or "—"), font(MED, 24), GREY)
            pages.append(page)
        pages[0].save(os.path.join(self.here, "Storyboard.pdf"), save_all=True, append_images=pages[1:], resolution=150)

    def cli(self):
        cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
        if cmd == "still":
            self.frame(float(sys.argv[2])).save(sys.argv[3])
            return
        if cmd == "sheet":
            out, times = sys.argv[2], [float(x) for x in sys.argv[3:]]
            ims = [self.frame(t).resize((270, 480)) for t in times]
            cols = 7
            sheet = Image.new("RGB", (270 * cols, 480 * math.ceil(len(ims) / cols)), WHITE)
            for i, im in enumerate(ims):
                sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
            sheet.save(out)
            return
        if cmd in ("frames", "all"):
            self.do_frames()
        if cmd in ("audio", "all"):
            self.do_audio()
        if cmd in ("mux", "all"):
            self.do_mux()
        if cmd in ("cover", "all"):
            self.do_cover()
        if cmd in ("board", "all"):
            self.do_board()
