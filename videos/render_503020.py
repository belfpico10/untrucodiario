"""
Render del video "Regla 50/30/20 + prompt" (IA Práctica).

Entrada:  audio/t-50-30-20.mp3  +  audio/t-50-30-20.words.json (tiempos por palabra, ElevenLabs Scribe)
Salida:   videos/t-50-30-20.mp4  (1080x1920, 30 fps, H.264 + AAC)

Uso:  python videos/render_503020.py            # video completo
      python videos/render_503020.py --stills   # solo fotogramas de control en videos/stills/
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = Path(__file__).resolve().parent.parent
import os
TAG = os.getenv("AUDIO_TAG", "")  # ej. "_v2" para usar t-50-30-20_v2.mp3
AUDIO = BASE / "audio" / f"t-50-30-20{TAG}.mp3"
WORDS = BASE / "audio" / f"t-50-30-20{TAG}.words.json"
OUT = BASE / "videos" / "t-50-30-20.mp4"

W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

BG = (13, 17, 26)
WHITE = (245, 247, 250)
GREY = (150, 160, 178)
BLUE = (79, 140, 255)
ORANGE = (255, 170, 40)
GREEN = (46, 212, 122)
RED = (255, 77, 94)
YELLOW = (255, 225, 77)
TT_RED = (254, 44, 85)
CARD = (28, 34, 48)

SUB_Y = 1390          # subtítulos: por encima de la zona que tapa la UI de TikTok/IG
SAFE_X = 90           # margen lateral (la columna derecha de TikTok tapa iconos)


# --------------------------------------------------------------------------- utilidades
@lru_cache(maxsize=256)
def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT, max(8, int(size)))


def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, x))


def ease(x: float) -> float:
    x = clamp(x)
    return 1 - (1 - x) ** 3


def back(x: float) -> float:
    """ease-out con pequeño rebote (pop)."""
    x = clamp(x)
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def prog(t: float, start: float, dur: float = 0.35) -> float:
    return clamp((t - start) / dur)


def mix(c1, c2, k: float):
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))


def fade(color, k: float):
    """Simula opacidad mezclando con el fondo."""
    return mix(BG, color, clamp(k))


def text_w(txt: str, size: int) -> int:
    return int(font(size).getlength(txt))


def wrap(txt: str, size: int, max_w: int) -> list[str]:
    lines, cur = [], ""
    for w in txt.split():
        test = (cur + " " + w).strip()
        if text_w(test, size) <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def ctext(d: ImageDraw.ImageDraw, txt: str, y: float, size: float, color, k: float = 1.0,
          slide: float = 40, stroke: int = 0, x_center: float = W / 2):
    """Texto centrado que entra con fade + slide según k (0..1)."""
    if k <= 0:
        return
    e = ease(k)
    f = font(size)
    d.text((x_center, y + (1 - e) * slide), txt, font=f, fill=fade(color, e), anchor="mm",
           stroke_width=stroke, stroke_fill=fade((0, 0, 0), e) if stroke else None)


def pop_text(d, txt, y, size, color, k, stroke=0):
    if k <= 0:
        return
    s = size * (0.6 + 0.4 * back(k))
    d.text((W / 2, y), txt, font=font(s), fill=fade(color, ease(k * 1.5)), anchor="mm",
           stroke_width=stroke, stroke_fill=(0, 0, 0) if stroke else None)


def pill(d, cx, cy, txt, size, fg, bg, k, pad_x=34, pad_y=18):
    if k <= 0:
        return
    e = back(k)
    tw = text_w(txt, size)
    w2, h2 = (tw / 2 + pad_x) * e, (size / 2 + pad_y) * e
    d.rounded_rectangle([cx - w2, cy - h2, cx + w2, cy + h2], radius=h2, fill=fade(bg, ease(k * 1.5)))
    if e > 0.6:
        d.text((cx, cy), txt, font=font(size * e), fill=fade(fg, ease(k * 1.5)), anchor="mm")


# --------------------------------------------------------------------------- tiempos de palabras
WORD_LIST = json.loads(WORDS.read_text(encoding="utf-8"))["words"]
WORD_LIST = [w for w in WORD_LIST if w.get("type", "word") == "word"]


def norm(s: str) -> str:
    return re.sub(r"[^\wáéíóúñü]", "", s.lower())


def at(word: str, n: int = 0, after: float = 0.0) -> float:
    """Inicio de la n-ésima aparición de `word` a partir del segundo `after`."""
    hits = [w["start"] for w in WORD_LIST if norm(w["text"]) == norm(word) and w["start"] >= after]
    if len(hits) <= n:
        raise KeyError(f"palabra no encontrada: {word} (n={n}, after={after})")
    return hits[n]


END_AUDIO = WORD_LIST[-1]["end"]
DURATION = END_AUDIO + 0.9

# Marcas de tiempo clave (derivadas del audio real)
T = {
    "dosc1": at("doscientos"),
    "al_final": at("al"),
    "error": at("error"),
    "y_nunca": at("nunca"),
    "divide": at("divide"),
    "cincuenta": at("cincuenta"),
    "arriendo": at("arriendo"), "comida": at("comida"), "transporte": at("transporte"),
    "treinta": at("treinta"),
    "salidas": at("salidas"), "suscripciones": at("suscripciones"), "compras": at("compras"),
    "veinte": at("veinte"),
    "separas": at("separas"),
    "con_mil": at("con"),
    "quinientos": at("quinientos"), "trescientos": at("trescientos"), "dosc2": at("doscientos", n=1),
    "ahora": at("ahora"),
    "descarga": at("descarga"), "borra": at("borra"), "pegalos": at("pégalos"),
    "clasifica": at("clasifica"), "grupo_end": next(w["end"] for w in WORD_LIST if norm(w["text"]) == "grupo"),
    "si_nec": at("si", after=at("grupo")), "ya_sabes": at("ya", after=at("grupo")),
    "sigueme": at("sígueme"), "cada_dia": at("cada", after=at("sígueme")),
}

PROMPT = "Clasifica cada gasto en necesidad, deseo o ahorro, y dime qué porcentaje va en cada grupo."


# --------------------------------------------------------------------------- fondo
def make_background() -> Image.Image:
    big = Image.new("RGB", (W + 400, H + 400), BG)
    d = ImageDraw.Draw(big)
    for (x, y, r, c) in [(250, 400, 420, (35, 55, 110)), (1200, 1500, 520, (20, 70, 70)), (900, 300, 300, (60, 35, 90))]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    return big.filter(ImageFilter.GaussianBlur(180))


BG_IMG = None


def background(t: float) -> Image.Image:
    ox = 200 + 160 * math.sin(t * 0.35)
    oy = 200 + 160 * math.cos(t * 0.27)
    return BG_IMG.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))


# --------------------------------------------------------------------------- escenas
def scene_hook(d, t):
    pop_text(d, "$1.000", 560, 230, WHITE, prog(t, 0.0, 0.4), stroke=0)
    k = prog(t, T["dosc1"], 0.35)
    pop_text(d, "$200", 860, 260, GREEN, k)
    pill(d, W / 2, 1080, "NO SE TOCAN", 64, BG, YELLOW, prog(t, T["dosc1"] + 0.9, 0.3))


def scene_promise(d, t):
    s = T["al_final"]
    ctext(d, "AL FINAL", 520, 90, YELLOW, prog(t, s))
    for i, line in enumerate(["EL PROMPT QUE", "LO HACE POR TI"]):
        ctext(d, line, 680 + i * 120, 104, WHITE, prog(t, s + 0.6 + i * 0.25))
    k = prog(t, s + 1.4)
    if k > 0:
        yb = 980 + 25 * math.sin((t - s) * 7)
        c = fade(YELLOW, ease(k))
        d.polygon([(W / 2 - 60, yb), (W / 2 + 60, yb), (W / 2, yb + 80)], fill=c)


def scene_problem(d, t):
    s = T["error"]
    ctext(d, "EL ERROR:", 520, 80, GREY, prog(t, s))
    y = 700
    ctext(d, "AHORRAR LO", y, 110, WHITE, prog(t, s + 0.4))
    ctext(d, "QUE SOBRA", y + 125, 110, WHITE, prog(t, s + 0.6))
    k = prog(t, T["y_nunca"] - 0.2, 0.3)
    if k > 0:
        half = 380 * ease(k)
        for yy in (y, y + 125):
            d.line([(W / 2 - half, yy), (W / 2 + half, yy)], fill=RED, width=14)
    pop_text(d, "NUNCA SOBRA", 1030, 120, RED, prog(t, T["y_nunca"], 0.3))


BAR_X0, BAR_X1 = SAFE_X, W - SAFE_X
SEGS = [("50%", 0.5, BLUE, "cincuenta"), ("30%", 0.3, ORANGE, "treinta"), ("20%", 0.2, GREEN, "veinte")]


def draw_bar(d, t, y, h=130):
    total = BAR_X1 - BAR_X0
    d.rounded_rectangle([BAR_X0, y, BAR_X1, y + h], radius=24, fill=CARD)
    x = BAR_X0
    for label, frac, color, key in SEGS:
        k = ease(prog(t, T[key], 0.6))
        if k > 0:
            w = total * frac * k
            d.rounded_rectangle([x, y, x + w, y + h], radius=24, fill=color)
            if k > 0.7:
                d.text((x + total * frac / 2, y + h / 2), label, font=font(60), fill=BG, anchor="mm")
        x += total * frac


def chips(d, t, items, y0, color):
    for i, (txt, key) in enumerate(items):
        k = prog(t, T[key], 0.3)
        pill(d, W / 2, y0 + i * 125, txt.upper(), 56, WHITE, mix(CARD, color, 0.35), k)


def scene_rule(d, t):
    ctext(d, "DIVIDE TU INGRESO EN 3", 330, 70, WHITE, prog(t, T["divide"]))
    draw_bar(d, t, 430)
    if t < T["treinta"]:
        ctext(d, "NECESIDADES", 720, 96, BLUE, prog(t, T["cincuenta"] + 0.4))
        chips(d, t, [("Arriendo", "arriendo"), ("Comida", "comida"), ("Transporte", "transporte")], 880, BLUE)
    elif t < T["veinte"]:
        ctext(d, "DESEOS", 720, 96, ORANGE, prog(t, T["treinta"] + 0.2))
        chips(d, t, [("Salidas", "salidas"), ("Suscripciones", "suscripciones"), ("Compras", "compras")], 880, ORANGE)
    else:
        ctext(d, "AHORRO O DEUDAS", 720, 92, GREEN, prog(t, T["veinte"] + 0.2))
        k = prog(t, T["separas"], 0.35)
        ctext(d, "SEPÁRALO", 900, 84, WHITE, k)
        ctext(d, "APENAS COBRAS", 1010, 84, YELLOW, prog(t, T["separas"] + 0.5, 0.35))


def scene_example(d, t):
    ctext(d, "CON $1.000", 380, 100, WHITE, prog(t, T["con_mil"]))
    rows = [("$500", "Necesidades", BLUE, "quinientos"), ("$300", "Deseos", ORANGE, "trescientos"),
            ("$200", "Ahorro", GREEN, "dosc2")]
    for i, (amt, lab, color, key) in enumerate(rows):
        k = prog(t, T[key], 0.35)
        if k <= 0:
            continue
        e = ease(k)
        y = 600 + i * 200
        x_off = (1 - e) * 120
        d.rounded_rectangle([SAFE_X + x_off, y - 80, W - SAFE_X + x_off, y + 80], radius=30, fill=fade(CARD, e))
        d.rounded_rectangle([SAFE_X + x_off, y - 80, SAFE_X + 24 + x_off, y + 80], radius=12, fill=fade(color, e))
        d.text((SAFE_X + 70 + x_off, y), amt, font=font(100), fill=fade(color, e), anchor="lm")
        d.text((W - SAFE_X - 50 + x_off, y), lab.upper(), font=font(54), fill=fade(WHITE, e), anchor="rm")


def scene_prompt(d, t):
    ctext(d, "EL PROMPT", 300, 100, YELLOW, prog(t, T["ahora"]))
    steps = [("1", "Descarga tus movimientos", "descarga"), ("2", "Borra tus datos personales", "borra"),
             ("3", "Pégalos en ChatGPT", "pegalos")]
    for i, (n, txt, key) in enumerate(steps):
        k = prog(t, T[key], 0.3)
        if k <= 0:
            continue
        e = ease(k)
        y = 440 + i * 95
        x = SAFE_X + (1 - e) * 60
        d.ellipse([x, y - 32, x + 64, y + 32], fill=fade(BLUE, e))
        d.text((x + 32, y), n, font=font(40), fill=fade(WHITE, e), anchor="mm")
        d.text((x + 90, y), txt, font=font(50), fill=fade(WHITE, e), anchor="lm")

    # tarjeta de chat
    k = prog(t, T["pegalos"] + 0.6, 0.4)
    if k <= 0:
        return
    e = ease(k)
    top = 760 + (1 - e) * 60
    d.rounded_rectangle([SAFE_X - 20, top, W - SAFE_X + 20, top + 470], radius=36, fill=fade((40, 46, 62), e))
    d.text((SAFE_X + 20, top + 50), "Tú", font=font(40), fill=fade(GREY, e), anchor="lm")
    # escritura sincronizada con la voz
    s, f = T["clasifica"] - 0.3, T["grupo_end"] - 1.0
    n = int(len(PROMPT) * clamp((t - s) / (f - s)))
    typed = PROMPT[:n]
    lines = wrap(PROMPT, 52, W - 2 * SAFE_X - 40)
    shown, used = [], 0
    for line in lines:
        take = max(0, min(len(line), n - used))
        shown.append(line[:take])
        used += len(line) + 1
    for i, line in enumerate(shown):
        d.text((SAFE_X + 20, top + 120 + i * 68), line, font=font(52), fill=fade(WHITE, e), anchor="lm")
    if n < len(PROMPT) and int(t * 2.5) % 2 == 0:
        li = max(0, len([l for l in shown if l]) - 1)
        xw = SAFE_X + 20 + text_w(shown[li], 52) + 6
        yc = top + 120 + li * 68
        d.rectangle([xw, yc - 28, xw + 6, yc + 28], fill=YELLOW)
    if t > f:
        pill(d, W / 2, top + 410, "HAZ CAPTURA", 46, BG, YELLOW, prog(t, f, 0.3))


def scene_adjust(d, t):
    s = T["si_nec"]
    ctext(d, "¿NECESIDADES", 600, 104, WHITE, prog(t, s))
    pop_text(d, "> 50%?", 760, 170, BLUE, prog(t, s + 1.6, 0.35))
    ctext(d, "AHÍ ESTÁ TU", 960, 84, GREY, prog(t, T["ya_sabes"]))
    ctext(d, "PRIMER AJUSTE", 1070, 96, YELLOW, prog(t, T["ya_sabes"] + 0.3))


def scene_cta(d, t):
    s = T["sigueme"]
    ctext(d, "UN TRUCO DE IA", 500, 100, WHITE, prog(t, T["cada_dia"]))
    ctext(d, "CADA DÍA", 640, 140, YELLOW, prog(t, T["cada_dia"] + 0.3))
    k = prog(t, s, 0.35)
    if k > 0:
        pulse = 1 + 0.05 * math.sin((t - s) * 6)
        pill(d, W / 2, 870, "SÍGUEME", int(96 * pulse), WHITE, TT_RED, k, pad_x=60, pad_y=30)
    pill(d, W / 2, 1060, "GUÁRDALO", 54, BG, WHITE, prog(t, s + 1.5, 0.3))


SCENES = [
    (0.0, T["al_final"] - 0.15, scene_hook),
    (T["al_final"] - 0.15, T["error"] - 0.15, scene_promise),
    (T["error"] - 0.15, T["divide"] - 0.1, scene_problem),
    (T["divide"] - 0.1, T["con_mil"] - 0.1, scene_rule),
    (T["con_mil"] - 0.1, T["ahora"] - 0.15, scene_example),
    (T["ahora"] - 0.15, T["si_nec"] - 0.15, scene_prompt),
    (T["si_nec"] - 0.15, T["sigueme"] - 0.15, scene_adjust),
    (T["sigueme"] - 0.15, 9999, scene_cta),
]


# --------------------------------------------------------------------------- subtítulos
def build_blocks(max_words=3):
    blocks, cur = [], []
    for w in WORD_LIST:
        cur.append(w)
        if len(cur) >= max_words or w["text"][-1] in ".,:;?!":
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    out = []
    for i, b in enumerate(blocks):
        end = blocks[i + 1][0]["start"] if i + 1 < len(blocks) else b[-1]["end"] + 0.5
        out.append((b[0]["start"], min(end, b[-1]["end"] + 0.6), b))
    return out


BLOCKS = build_blocks()


def subtitles(d, t):
    for s, e, words in BLOCKS:
        if s <= t < e:
            size = 76
            parts = [norm_display(w["text"]) for w in words]
            total = sum(text_w(p, size) for p in parts) + 24 * (len(parts) - 1)
            max_w = W - 2 * SAFE_X
            if total > max_w:  # encoge para que nunca se salga del ancho seguro
                size = int(size * max_w / total)
                total = sum(text_w(p, size) for p in parts) + 24 * (len(parts) - 1)
            x = (W - total) / 2
            k = back(prog(t, s, 0.15))
            y = SUB_Y + (1 - k) * 18
            for w, p in zip(words, parts):
                active = w["start"] <= t < w["end"] + 0.05
                d.text((x, y), p, font=font(size), fill=YELLOW if active else WHITE, anchor="lm",
                       stroke_width=7, stroke_fill=(0, 0, 0))
                x += text_w(p, size) + 24
            return


def norm_display(s: str) -> str:
    return s.strip(".,:;").upper()


# --------------------------------------------------------------------------- render
def frame(t: float) -> Image.Image:
    img = background(t).copy()
    d = ImageDraw.Draw(img)
    for a, b, fn in SCENES:
        if a <= t < b:
            fn(d, t)
            break
    subtitles(d, t)
    # barra de progreso fina arriba (retención: muestra que el video es corto)
    d.rectangle([0, 0, W * clamp(t / DURATION), 10], fill=YELLOW)
    return img


def main() -> int:
    global BG_IMG
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", action="store_true")
    args = ap.parse_args()
    BG_IMG = make_background()

    if args.stills:
        out = BASE / "videos" / "stills"
        out.mkdir(exist_ok=True)
        for ts in [1.2, 3.2, 5.8, 10.6, 12.5, 17.9, 22.8, 27.9, 32.6, 39.9, 44.0, 47.5, 50.8, 54.5]:
            frame(ts).save(out / f"f_{ts:05.1f}.png")
        print(f"stills -> {out}")
        return 0

    n = int(DURATION * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(AUDIO),
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
           "-af", "apad", "-t", f"{DURATION:.2f}", "-movflags", "+faststart", str(OUT)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 300 == 0:
            print(f"  frame {i}/{n}", file=sys.stderr)
    p.stdin.close()
    p.wait()
    print(f"video -> {OUT} ({DURATION:.1f} s)")
    return p.returncode


if __name__ == "__main__":
    sys.exit(main())
