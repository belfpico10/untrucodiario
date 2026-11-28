"""
Render del video 50/30/20 en el formato claro con personaje ilustrado.

Usa el audio y los tiempos por palabra de render_503020.py (mismo guion, mismo audio) y
pone una ilustración por escena con zoom lento, tarjeta blanca arriba con textos animados,
subtítulos con la palabra activa y barra de progreso.

Ilustraciones: assets/<escena>.png (1152x2048 o similar 9:16). Si falta una, usa FALLBACK.
Uso: python videos/render_light.py [--stills]
"""

import argparse
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_503020 as R  # noqa: E402  (tiempos, palabras, utilidades)

BASE = R.BASE
OUT = BASE / "videos" / f"t-50-30-20_claro{R.TAG}.mp4"
W, H, FPS = R.W, R.H, R.FPS
font, clamp, ease, back, prog, T = R.font, R.clamp, R.ease, R.back, R.prog, R.T

INK = (27, 35, 51)
MUTED = (105, 114, 132)
BLUE = (47, 107, 255)
ORANGE = (242, 140, 0)
GREEN = (19, 163, 90)
RED = (229, 56, 79)
AMBER = (245, 170, 0)
TT_RED = (254, 44, 85)
SAFE_X = 90
PANEL_TOP = 110
SUB_Y = 1500

# escena -> ilustración (nombre en assets/). Las que falten caen en FALLBACK.
SCENE_IMG = {
    "hook": "s_hook", "promise": "s_promise", "problem": "s_problem", "rule": "s_rule",
    "save": "s_example", "example": "s_example", "prompt": "s_prompt", "adjust": "s_adjust", "cta": "s_cta",
}
FALLBACK = {"prompt": "escena2", "adjust": "escena2"}
DEFAULT_IMG = "escena1"
YOFF = {"cta": 0.0, "promise": 0.0}
MOTION = {"hook": "in", "promise": "pan_r", "problem": "out", "rule": "pan_l", "save": "in",
          "example": "pan_r", "prompt": "in", "adjust": "pan_l", "cta": "out"}


@lru_cache(maxsize=16)
def load_scene(name: str) -> Image.Image:
    for cand in (SCENE_IMG.get(name), FALLBACK.get(name), DEFAULT_IMG):
        if cand and (BASE / "assets" / f"{cand}.png").exists():
            img = Image.open(BASE / "assets" / f"{cand}.png").convert("RGB")
            # tamaño base 9:16 con 8% de margen para el zoom
            r = max(W * 1.08 / img.width, H * 1.08 / img.height)
            return img.resize((int(img.width * r), int(img.height * r)), Image.LANCZOS)
    raise FileNotFoundError(name)


def scene_bg(name: str, t: float, t0: float, t1: float) -> Image.Image:
    """Cámara viva: cada escena tiene su propio movimiento (acercar, alejar, paneo), más una
    'respiración' leve y un golpe de zoom al entrar, para que el plano no se sienta estático."""
    big = load_scene(name)
    k = ease(clamp((t - t0) / max(t1 - t0, 0.1)))
    move = MOTION.get(name, "in")
    z = {"in": 1.0 + 0.07 * k, "out": 1.07 - 0.07 * k}.get(move, 1.03)
    z += 0.012 * math.sin(t * 2.1)                        # respiración
    z += 0.04 * (1 - ease(clamp((t - t0) / 0.35)))        # golpe de zoom en el corte
    cw, ch = big.width / (1.08 * z), big.height / (1.08 * z)
    span = big.width - cw
    px = {"pan_l": 0.8 - 0.6 * k, "pan_r": 0.2 + 0.6 * k}.get(move, 0.5)
    x0 = clamp(span * px + 6 * math.sin(t * 1.3), 0, span)  # leve balanceo lateral
    y0 = (big.height - ch) * YOFF.get(name, 0.2)   # deja la cabeza lejos de la tarjeta
    crop = big.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return crop.resize((W, H), Image.BILINEAR).convert("RGBA")


# --------------------------------------------------------------------------- dibujo con alfa
class Layer:
    def __init__(self):
        self.img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)


def rgba(c, a):
    return tuple(c) + (int(255 * clamp(a)),)


def panel(base: Image.Image, y1: float, k: float):
    """Tarjeta blanca con sombra que crece desde arriba."""
    if k <= 0:
        return
    e = back(k)
    h = (y1 - PANEL_TOP) * min(e, 1.03)
    box = (SAFE_X - 30, PANEL_TOP, W - SAFE_X + 30, PANEL_TOP + h)
    sh = Layer()
    sh.d.rounded_rectangle((box[0], box[1] + 14, box[2], box[3] + 14), 36, fill=(30, 40, 60, int(55 * clamp(k * 2))))
    base.alpha_composite(sh.img.filter(ImageFilter.GaussianBlur(16)))
    p = Layer()
    p.d.rounded_rectangle(box, 36, fill=(255, 255, 255, int(238 * clamp(k * 2))))
    base.alpha_composite(p.img)


def text(L, txt, y, size, color, k, x=W / 2, anchor="mm", slide=30):
    if k <= 0:
        return
    e = ease(k)
    L.d.text((x, y + (1 - e) * slide), txt, font=font(size), fill=rgba(color, e), anchor=anchor)


def pop(L, txt, y, size, color, k, x=W / 2, anchor="mm"):
    if k <= 0:
        return
    L.d.text((x, y), txt, font=font(size * (0.6 + 0.4 * back(k))), fill=rgba(color, ease(k * 1.5)), anchor=anchor)


def pill(L, cx, cy, txt, size, fg, bg, k, pad_x=30, pad_y=16):
    if k <= 0:
        return
    e = back(k)
    tw = font(size).getlength(txt)
    w2, h2 = (tw / 2 + pad_x) * e, (size / 2 + pad_y) * e
    a = ease(k * 1.5)
    L.d.rounded_rectangle((cx - w2, cy - h2, cx + w2, cy + h2), radius=max(h2, 1), fill=rgba(bg, a))
    if e > 0.6:
        L.d.text((cx, cy), txt, font=font(size * min(e, 1)), fill=rgba(fg, a), anchor="mm")


# --------------------------------------------------------------------------- escenas (contenido de la tarjeta)
def s_hook(base, L, t):
    panel(base, 470, prog(t, 0, 0.3))
    text(L, "$1.000", 255, 104, INK, prog(t, 0.05), x=W / 2 - 40, anchor="rm")
    k = prog(t, T["dosc1"], 0.3)
    text(L, "→", 255, 90, MUTED, k)
    pop(L, "$200", 255, 116, GREEN, k, x=W / 2 + 40, anchor="lm")
    pill(L, W / 2, 400, "NO SE TOCAN", 50, INK, AMBER, prog(t, T["dosc1"] + 0.8, 0.3))


def s_promise(base, L, t):
    s = T["al_final"]
    panel(base, 470, prog(t, s - 0.15, 0.3))
    text(L, "AL FINAL", 190, 60, AMBER, prog(t, s))
    text(L, "EL PROMPT QUE", 290, 80, INK, prog(t, s + 0.6))
    text(L, "LO HACE POR TI", 390, 80, INK, prog(t, s + 0.85))


def s_problem(base, L, t):
    s = T["error"]
    panel(base, 470, prog(t, s - 0.15, 0.3))
    text(L, "EL ERROR:", 175, 50, MUTED, prog(t, s))
    text(L, "AHORRAR LO QUE SOBRA", 270, 56, INK, prog(t, s + 0.4))
    k = prog(t, T["y_nunca"] - 0.2, 0.3)
    if k > 0:
        half = 400 * ease(k)
        L.d.line([(W / 2 - half, 270), (W / 2 + half, 270)], fill=rgba(RED, 1), width=10)
    pop(L, "NUNCA SOBRA", 390, 96, RED, prog(t, T["y_nunca"], 0.3))


SEGS = [("50%", 0.5, BLUE, "cincuenta"), ("30%", 0.3, ORANGE, "treinta"), ("20%", 0.2, GREEN, "veinte")]


def bar(L, t, y, h=80):
    x0, x1 = SAFE_X, W - SAFE_X
    L.d.rounded_rectangle((x0, y, x1, y + h), 20, fill=(236, 239, 245, 255))
    x = x0
    for label, frac, color, key in SEGS:
        k = ease(prog(t, T[key], 0.6))
        if k > 0:
            w = (x1 - x0) * frac
            L.d.rounded_rectangle((x, y, x + w * k, y + h), 20, fill=rgba(color, 1))
            if k > 0.7:
                L.d.text((x + w / 2, y + h / 2), label, font=font(46), fill=(255, 255, 255, 255), anchor="mm")
        x += (x1 - x0) * frac


def chips_row(L, t, items, y, color):
    sizes = [font(36).getlength(txt.upper()) + 50 for txt, _ in items]
    total = sum(sizes) + 20 * (len(items) - 1)
    x = (W - total) / 2
    for (txt, key), wdt in zip(items, sizes):
        pill(L, x + wdt / 2, y, txt.upper(), 36, (255, 255, 255), color, prog(t, T[key], 0.3), pad_x=25, pad_y=12)
        x += wdt + 20


def s_rule(base, L, t):
    panel(base, 480, prog(t, T["divide"] - 0.1, 0.3))
    text(L, "DIVIDE TU INGRESO EN 3", 165, 50, INK, prog(t, T["divide"]))
    bar(L, t, 215)
    if t < T["treinta"]:
        text(L, "NECESIDADES", 360, 66, BLUE, prog(t, T["cincuenta"] + 0.4))
        chips_row(L, t, [("Arriendo", "arriendo"), ("Comida", "comida"), ("Transporte", "transporte")], 435, BLUE)
    elif t < T["veinte"]:
        text(L, "DESEOS", 360, 66, ORANGE, prog(t, T["treinta"] + 0.2))
        chips_row(L, t, [("Salidas", "salidas"), ("Suscripciones", "suscripciones"), ("Compras", "compras")], 435, ORANGE)


def s_save(base, L, t):
    panel(base, 480, 1)
    text(L, "DIVIDE TU INGRESO EN 3", 165, 50, INK, 1)
    bar(L, t, 215)
    text(L, "AHORRO O DEUDAS", 360, 62, GREEN, prog(t, T["veinte"] + 0.2))
    pill(L, W / 2, 437, "SEPÁRALO APENAS COBRAS", 40, INK, AMBER, prog(t, T["separas"], 0.3))


def s_example(base, L, t):
    panel(base, 480, prog(t, T["con_mil"] - 0.1, 0.3))
    text(L, "CON $1.000", 165, 60, INK, prog(t, T["con_mil"]))
    rows = [("$500", "NECESIDADES", BLUE, "quinientos"), ("$300", "DESEOS", ORANGE, "trescientos"),
            ("$200", "AHORRO", GREEN, "dosc2")]
    for i, (amt, lab, color, key) in enumerate(rows):
        k = prog(t, T[key], 0.3)
        if k <= 0:
            continue
        e = ease(k)
        y = 255 + i * 82
        dx = (1 - e) * 80
        L.d.text((SAFE_X + 20 + dx, y), amt, font=font(68), fill=rgba(color, e), anchor="lm")
        L.d.text((W - SAFE_X - 20 + dx, y), lab, font=font(44), fill=rgba(INK, e), anchor="rm")


PROMPT_LINES = ["Clasifica cada gasto en necesidad,", "deseo o ahorro, y dime qué", "porcentaje va en cada grupo."]


def s_prompt(base, L, t):
    panel(base, 470, prog(t, T["ahora"] - 0.15, 0.3))
    text(L, "EL PROMPT", 165, 52, BLUE, prog(t, T["ahora"]), x=SAFE_X, anchor="lm")
    if t < T["clasifica"] - 0.3:
        steps = [("1", "Descarga tus movimientos", "descarga"), ("2", "Borra tus datos personales", "borra"),
                 ("3", "Pégalos en ChatGPT", "pegalos")]
        for i, (n, txt, key) in enumerate(steps):
            k = prog(t, T[key], 0.3)
            if k <= 0:
                continue
            e = ease(k)
            y = 255 + i * 72
            x = SAFE_X + (1 - e) * 50
            L.d.ellipse((x, y - 26, x + 52, y + 26), fill=rgba(BLUE, e))
            L.d.text((x + 26, y), n, font=font(32), fill=rgba((255, 255, 255), e), anchor="mm")
            L.d.text((x + 72, y), txt, font=font(44), fill=rgba(INK, e), anchor="lm")
        return
    s, f = T["clasifica"] - 0.3, T["grupo_end"] - 1.0
    full = " ".join(PROMPT_LINES)
    n = int(len(full) * clamp((t - s) / (f - s)))
    used = 0
    last_y, last_x = 260, SAFE_X
    for i, line in enumerate(PROMPT_LINES):
        take = max(0, min(len(line), n - used))
        used += len(line) + 1
        y = 260 + i * 62
        if take:
            L.d.text((SAFE_X, y), line[:take], font=font(46), fill=rgba(INK, 1), anchor="lm")
            last_y, last_x = y, SAFE_X + font(46).getlength(line[:take])
    if n < len(full) and int(t * 2.5) % 2 == 0:
        L.d.rectangle((last_x + 6, last_y - 24, last_x + 12, last_y + 24), fill=rgba(AMBER, 1))
    pill(L, W - SAFE_X - 150, 165, "HAZ CAPTURA", 34, INK, AMBER, prog(t, f, 0.3), pad_x=22, pad_y=12)


def s_adjust(base, L, t):
    s = T["si_nec"]
    panel(base, 470, prog(t, s - 0.15, 0.3))
    text(L, "¿NECESIDADES", 180, 66, INK, prog(t, s))
    pop(L, "> 50%?", 275, 90, BLUE, prog(t, s + 1.6, 0.3))
    text(L, "AHÍ ESTÁ TU PRIMER AJUSTE", 395, 50, AMBER, prog(t, T["ya_sabes"]))


def s_cta(base, L, t):
    s = T["sigueme"]
    panel(base, 480, prog(t, s - 0.15, 0.3))
    text(L, "UN TRUCO NUEVO", 175, 60, INK, prog(t, T["cada_dia"]))
    text(L, "CADA DÍA", 265, 90, AMBER, prog(t, T["cada_dia"] + 0.3))
    k = prog(t, s, 0.3)
    if k > 0:
        pulse = 1 + 0.05 * math.sin((t - s) * 6)
        pill(L, W / 2 - 150, 400, "SÍGUEME", int(56 * pulse), (255, 255, 255), TT_RED, k, pad_x=40, pad_y=20)
    pill(L, W / 2 + 190, 400, "GUÁRDALO", 44, INK, (236, 239, 245), prog(t, s + 1.5, 0.3))


SCENES = [
    ("hook", 0.0, T["al_final"] - 0.15, s_hook),
    ("promise", T["al_final"] - 0.15, T["error"] - 0.15, s_promise),
    ("problem", T["error"] - 0.15, T["divide"] - 0.1, s_problem),
    ("rule", T["divide"] - 0.1, T["veinte"] - 0.1, s_rule),
    ("save", T["veinte"] - 0.1, T["con_mil"] - 0.1, s_save),
    ("example", T["con_mil"] - 0.1, T["ahora"] - 0.15, s_example),
    ("prompt", T["ahora"] - 0.15, T["si_nec"] - 0.15, s_prompt),
    ("adjust", T["si_nec"] - 0.15, T["sigueme"] - 0.15, s_adjust),
    ("cta", T["sigueme"] - 0.15, 9999, s_cta),
]


# --------------------------------------------------------------------------- subtítulos y progreso
def subtitles(L, t):
    for s, e, words in R.BLOCKS:
        if s <= t < e:
            size = 74
            parts = [R.norm_display(w["text"]) for w in words]
            total = sum(font(size).getlength(p) for p in parts) + 24 * (len(parts) - 1)
            if total > W - 2 * SAFE_X:
                size = int(size * (W - 2 * SAFE_X) / total)
                total = sum(font(size).getlength(p) for p in parts) + 24 * (len(parts) - 1)
            x = (W - total) / 2
            y = SUB_Y + (1 - back(prog(t, s, 0.15))) * 16
            for w, p in zip(words, parts):
                active = w["start"] <= t < w["end"] + 0.05
                L.d.text((x, y), p, font=font(size), fill=AMBER + (255,) if active else (255, 255, 255, 255),
                         anchor="lm", stroke_width=8, stroke_fill=INK + (255,))
                x += font(size).getlength(p) + 24
            return


def frame(t: float) -> Image.Image:
    for name, a, b, fn in SCENES:
        if a <= t < b:
            base = scene_bg(name, t, a, min(b, R.DURATION))
            L = Layer()
            fn(base, L, t)
            break
    subtitles(L, t)
    L.d.rectangle((0, 0, W, 10), fill=(230, 226, 215, 255))
    L.d.rectangle((0, 0, W * clamp(t / R.DURATION), 10), fill=AMBER + (255,))
    base.alpha_composite(L.img)
    return base.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", action="store_true")
    a = ap.parse_args()
    if a.stills:
        out = BASE / "videos" / "stills_claro"
        out.mkdir(exist_ok=True)
        for ts in [2.6, 6.5, 10.6, 17.9, 22.8, 27.9, 32.6, 38.5, 45.0, 50.8, 55.0]:
            frame(ts).save(out / f"f_{ts:05.1f}.png")
        print(out)
        return 0
    n = int(R.DURATION * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(R.AUDIO), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", f"{R.DURATION:.2f}",
           "-movflags", "+faststart", str(OUT)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
    p.wait()
    print(OUT)
    return p.returncode


if __name__ == "__main__":
    sys.exit(main())
