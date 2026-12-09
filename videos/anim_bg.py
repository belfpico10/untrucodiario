"""Fondos animados sin personaje (motion graphics) para make_video.py --anim.

Cada escena del spec puede llevar "anim": "<tipo>" (si no, se usa su "name").
Dibuja en la zona libre entre la tarjeta (y<~480) y los subtítulos (y~1500).
"""
import math
from functools import lru_cache

from PIL import Image, ImageDraw

import render_light as K

W, H = K.W, K.H
INK, MUTED, BLUE, GREEN, RED, AMBER = K.INK, K.MUTED, K.BLUE, K.GREEN, K.RED, K.AMBER
WHITE = (255, 255, 255)
CREAM = (248, 245, 238)
clamp, ease, font = K.clamp, K.ease, K.font
back = lambda x: max(0.0, K.back(x))
CX, CY = W / 2, 990  # centro de la zona gráfica


def rgba(c, a=1.0):
    return tuple(c) + (int(255 * clamp(a)),)


def kk(t, t0, d=0.45):
    return clamp((t - t0) / d)


@lru_cache(maxsize=1)
def _bg():
    im = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 4):  # degradado suave
        c = tuple(int(a + (b - a) * y / H) for a, b in zip((250, 248, 242), (238, 242, 250)))
        d.rectangle((0, y, W, y + 4), fill=c + (255,))
    for x in range(0, W, 60):  # cuadrícula tenue tipo cuaderno
        d.line((x, 0, x, H), fill=(225, 228, 235, 255), width=1)
    for y in range(0, H, 60):
        d.line((0, y, W, y), fill=(225, 228, 235, 255), width=1)
    return im


def floaters(d, t):
    """Círculos de color que flotan lento: dan vida al fondo."""
    for i, (c, r, px, py) in enumerate([(BLUE, 90, 0.12, 0.62), (GREEN, 70, 0.88, 0.55), (AMBER, 60, 0.15, 0.80), (RED, 40, 0.86, 0.78)]):
        x = W * px + 30 * math.sin(t * 0.6 + i)
        y = H * py + 40 * math.cos(t * 0.5 + i * 1.7)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(c, 0.10))


_TXT = None  # capa aparte para textos (los estilos no deforman la letra)


def T(d, xy, s, size, c, a=1.0, anchor="mm"):
    if _TXT is not None:
        d = _TXT
    d.text(xy, s, font=font(int(size)), fill=rgba(c, a), anchor=anchor)


def coin(d, x, y, r, a=1.0):
    d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(AMBER, a), outline=rgba((200, 130, 0), a), width=4)
    T(d, (x, y + 1), "$", r * 1.1, WHITE, a)


def envelope(d, x, y, w, h, color, k=1.0, fill_frac=None, label=None):
    if k <= 0:
        return
    s = back(k)
    w2, h2 = w * s / 2, h * s / 2
    a = clamp(k * 2)
    d.rounded_rectangle((x - w2, y - h2, x + w2, y + h2), 14, fill=rgba(WHITE, a), outline=rgba(color, a), width=6)
    d.line((x - w2, y - h2, x, y), fill=rgba(color, a), width=5)
    d.line((x + w2, y - h2, x, y), fill=rgba(color, a), width=5)
    if fill_frac is not None:
        fh = (h2 * 2 - 20) * clamp(fill_frac)
        d.rectangle((x - w2 + 10, y + h2 - 10 - fh, x + w2 - 10, y + h2 - 10), fill=rgba(color, 0.35 * a))
    if label and s > 0.7:
        T(d, (x, y + h2 + 34), label, 30, INK, a)


# --------------------------------------------------------------------------- escenas
def a_hook(d, t, t0, t1):
    # dos frascos: uno se llena de monedas, el otro queda vacío
    for i, (x, col, full, lab) in enumerate([(CX - 210, GREEN, True, "AHORRA"), (CX + 210, RED, False, "NO LLEGA")]):
        k = kk(t, t0 + 0.1 + i * 0.25)
        if k <= 0:
            continue
        s = back(k)
        jw, jh = 300 * s, 460 * s
        top = CY - jh / 2 + 40
        d.rounded_rectangle((x - jw / 2, top, x + jw / 2, top + jh), 40, fill=rgba(WHITE, 0.9), outline=rgba(col, 1), width=8)
        d.rounded_rectangle((x - jw / 2 + 30, top - 40, x + jw / 2 - 30, top + 10), 14, fill=rgba(col, 1))
        if full:
            n = int(clamp((t - t0 - 0.4) / 2.2) * 9)
            for j in range(n):
                yy = top + jh - 60 - j * 42
                coin(d, x + (-50 if j % 2 else 50) * 0.6, yy, 34)
            T(d, (x, top + jh + 60), f"${int(100 * clamp((t - t0 - 0.4) / 2.2))}", 64, GREEN)
        else:
            T(d, (x, top + jh / 2), "$0", 80, RED, clamp((t - t0 - 0.8) * 2))
        T(d, (x, top + jh + 125), lab, 32, MUTED, k)


def a_sobres(d, t, t0, t1):
    labs = [("VIVIENDA", BLUE), ("COMIDA", GREEN), ("TRANSPORTE", AMBER), ("GUSTOS", RED), ("AHORRO", GREEN)]
    pos = [(CX - 300, CY - 170), (CX, CY - 170), (CX + 300, CY - 170), (CX - 150, CY + 150), (CX + 150, CY + 150)]
    for i, ((lab, c), (x, y)) in enumerate(zip(labs, pos)):
        k = kk(t, t0 + 0.3 + i * 0.35)
        bob = 6 * math.sin(t * 2 + i)
        envelope(d, x, y + bob, 220, 150, c, k, label=lab)


def a_ejemplo(d, t, t0, t1):
    T(d, (CX, CY - 260), "$1.000", 110, INK, kk(t, t0))
    x0, x1, y, h = 120, W - 120, CY - 60, 130
    d.rounded_rectangle((x0, y, x1, y + h), 26, fill=rgba((225, 228, 235)), outline=rgba(INK, 0.3), width=3)
    segs = [(0.10, GREEN, "AHORRO\n$100"), (0.60, BLUE, "LO FIJO\n$600"), (0.30, AMBER, "GUSTOS\n$300")]
    cur = x0
    for i, (f, c, lab) in enumerate(segs):
        k = ease(kk(t, t0 + 0.6 + i * 0.9, 0.6))
        wseg = (x1 - x0) * f * k
        if wseg > 2:
            d.rounded_rectangle((cur, y, cur + wseg, y + h), 22, fill=rgba(c))
        if k > 0.5:
            T(d, (cur + (x1 - x0) * f / 2, y + h + 90), lab.split("\n")[0], 30, c, (k - 0.5) * 2)
            T(d, (cur + (x1 - x0) * f / 2, y + h + 135), lab.split("\n")[1], 40, INK, (k - 0.5) * 2)
        cur += (x1 - x0) * f
    k = kk(t, t0 + 0.6)
    if k > 0:
        T(d, (x0 + (x1 - x0) * 0.05, y - 50), "1º", 44, GREEN, k)


def a_regla(d, t, t0, t1):
    span = max(t1 - t0, 1)
    frac = 1 - clamp((t - t0 - 0.4) / (span * 0.6))
    envelope(d, CX, CY - 40, 420, 300, AMBER, kk(t, t0), fill_frac=frac, label=None)
    T(d, (CX, CY + 180), f"GUSTOS  ${int(300 * frac)}", 48, INK, kk(t, t0))
    if frac <= 0.01:
        k = kk(t, t0 + 0.4 + span * 0.6, 0.3)
        s = back(k)
        r = 170 * s
        d.ellipse((CX - r, CY - 40 - r, CX + r, CY - 40 + r), outline=rgba(RED, k), width=18)
        d.line((CX - r * 0.7, CY - 40 + r * 0.7, CX + r * 0.7, CY - 40 - r * 0.7), fill=rgba(RED, k), width=18)
        T(d, (CX, CY + 260), "HASTA EL PRÓXIMO MES", 40, RED, k)


def a_extra(d, t, t0, t1):
    # dos tarjetas de cuenta bancaria + hoja de cálculo
    for i, (lab, c, dx) in enumerate([("CUENTA GASTOS", BLUE, -230), ("CUENTA AHORRO", GREEN, 230)]):
        k = ease(kk(t, t0 + 0.2 + i * 0.3))
        x = CX + dx * k
        y = CY - 220 + (1 - k) * 60
        d.rounded_rectangle((x - 200, y - 120, x + 200, y + 120), 26, fill=rgba(c, k))
        d.rounded_rectangle((x - 160, y - 70, x - 100, y - 25), 8, fill=rgba(AMBER, k))
        T(d, (x, y + 55), lab, 30, WHITE, k)
    k = kk(t, t0 + 1.2)
    if k > 0:
        gx, gy, cw, ch = CX - 330, CY + 40, 165, 70
        for r in range(4):
            for c_ in range(4):
                kc = kk(t, t0 + 1.2 + (r * 4 + c_) * 0.05, 0.25)
                fillc = (GREEN if c_ == 3 and r else (235, 240, 248)) if r else BLUE
                d.rectangle((gx + c_ * cw, gy + r * ch, gx + (c_ + 1) * cw - 4, gy + (r + 1) * ch - 4), fill=rgba(fillc, kc * (0.85 if r else 1)))
        for c_, h in enumerate(["SOBRE", "META", "USO", "AHORRO"]):
            T(d, (gx + c_ * cw + cw / 2, gy + ch / 2), h, 24, WHITE, k)


def a_tienta(d, t, t0, t1):
    # alcancía con candado: el ahorro "no se ve"
    k = kk(t, t0)
    s = back(k)
    r = 220 * s
    d.ellipse((CX - r, CY - 60 - r * 0.8, CX + r, CY - 60 + r * 0.8), fill=rgba((255, 170, 190), k), outline=rgba(RED, k), width=6)
    d.ellipse((CX + r * 0.75, CY - 100, CX + r * 1.05, CY - 20), fill=rgba((255, 150, 175), k), outline=rgba(RED, k), width=5)
    d.rounded_rectangle((CX - 60, CY - 60 - r * 0.8 - 6, CX + 60, CY - 60 - r * 0.8 + 14), 8, fill=rgba(INK, k))
    for i in range(3):
        cy = CY - 300 - ((t * 260 + i * 120) % 360)
        if cy > CY - 60 - r * 0.8 - 330:
            coin(d, CX, cy + 330, 34, 0.9 * k)
    k2 = kk(t, t0 + 0.9, 0.35)
    if k2 > 0:
        s2 = back(k2)
        lx, ly = CX, CY + 40
        d.arc((lx - 70 * s2, ly - 150 * s2, lx + 70 * s2, ly - 10 * s2), 180, 360, fill=rgba(INK, k2), width=int(20 * s2) or 1)
        d.rounded_rectangle((lx - 100 * s2, ly - 70 * s2, lx + 100 * s2, ly + 90 * s2), 22, fill=rgba(AMBER, k2))
        d.ellipse((lx - 16, ly - 10, lx + 16, ly + 22), fill=rgba(INK, k2))
    T(d, (CX, CY + 290), "FUERA DE TU VISTA", 44, GREEN, kk(t, t0 + 1.2))


def a_ojo(d, t, t0, t1):
    envelope(d, CX - 260, CY - 60, 260, 180, GREEN, kk(t, t0), fill_frac=0.7, label="AHORRO")
    envelope(d, CX + 260, CY - 60, 260, 180, RED, kk(t, t0 + 0.2), fill_frac=0.1, label="GUSTOS")
    k = kk(t, t0 + 0.6)
    if k > 0:
        x = CX - 110 + 220 * ease(clamp((t - t0 - 0.6) / 0.8))
        d.line((CX - 110, CY - 60, x, CY - 60), fill=rgba(INK, k), width=12)
        d.polygon([(x + 30, CY - 60), (x - 10, CY - 90), (x - 10, CY - 30)], fill=rgba(INK, k))
    k2 = kk(t, t0 + 1.4, 0.3)
    if k2 > 0:
        s = back(k2)
        r = 110 * s
        d.ellipse((CX - r, CY - 60 - r, CX + r, CY - 60 + r), outline=rgba(RED, k2), width=16)
        d.line((CX - r * 0.7, CY - 60 + r * 0.7, CX + r * 0.7, CY - 60 - r * 0.7), fill=rgba(RED, k2), width=16)
    T(d, (CX, CY + 230), "SOLO EMERGENCIA REAL", 40, MUTED, kk(t, t0 + 1.6))


def a_share(d, t, t0, t1):
    # teléfono + avión de papel que vuela
    k = kk(t, t0)
    s = back(k)
    pw, ph = 300 * s, 540 * s
    x, y = CX - 170, CY
    d.rounded_rectangle((x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2), 44, fill=rgba(INK, k))
    d.rounded_rectangle((x - pw / 2 + 18, y - ph / 2 + 40, x + pw / 2 - 18, y + ph / 2 - 40), 24, fill=rgba(WHITE, k))
    for i in range(3):
        kb = kk(t, t0 + 0.3 + i * 0.25, 0.3)
        bx = x - pw / 2 + 40 + (i % 2) * 60
        d.rounded_rectangle((bx, y - 160 + i * 110, bx + 160, y - 90 + i * 110), 20, fill=rgba(BLUE if i % 2 else (225, 230, 240), kb))
    f = clamp((t - t0 - 0.8) / 1.6)
    px, py = x + 120 + 330 * f, y + 60 - 380 * f + 60 * math.sin(f * 3.14)
    a = 1 if f < 0.9 else (1 - f) * 10
    if f > 0:
        d.polygon([(px + 70, py - 30), (px - 60, py - 10), (px - 10, py + 10)], fill=rgba(BLUE, a))
        d.polygon([(px + 70, py - 30), (px - 10, py + 10), (px, py + 50)], fill=rgba((30, 80, 200), a))


def a_cta(d, t, t0, t1):
    # calendario con días que se marcan
    k = kk(t, t0)
    x0, y0, cw = CX - 315, CY - 200, 90
    d.rounded_rectangle((x0 - 20, y0 - 90, x0 + 7 * cw + 20, y0 + 4 * cw + 20), 26, fill=rgba(WHITE, k), outline=rgba(INK, 0.2 * k), width=3)
    d.rounded_rectangle((x0 - 20, y0 - 90, x0 + 7 * cw + 20, y0 - 20), 26, fill=rgba(BLUE, k))
    T(d, (CX, y0 - 55), "UN TRUCO DIARIO", 34, WHITE, k)
    n = int(clamp((t - t0 - 0.3) / max(t1 - t0 - 0.6, 0.5)) * 28)
    for i in range(28):
        r, c = divmod(i, 7)
        cx, cy = x0 + c * cw + cw / 2, y0 + r * cw + cw / 2
        T(d, (cx, cy), str(i + 1), 30, MUTED, k * 0.8)
        if i < n:
            d.line((cx - 22, cy, cx - 6, cy + 18), fill=rgba(GREEN), width=8)
            d.line((cx - 6, cy + 18, cx + 26, cy - 20), fill=rgba(GREEN), width=8)


def a_pregunta(d, t, t0, t1):
    k = kk(t, t0)
    s = back(k)
    # globo de comentario
    d.rounded_rectangle((CX - 360 * s, CY - 300, CX + 360 * s, CY - 60), 40, fill=rgba(WHITE, k), outline=rgba(INK, 0.25 * k), width=4)
    d.polygon([(CX - 200, CY - 62), (CX - 150, CY - 62), (CX - 220, CY), ], fill=rgba(WHITE, k))
    T(d, (CX, CY - 180), "¿TE ALCANZA?", 64, INK, k)
    for i, (lab, c, dx) in enumerate([("SÍ", GREEN, -190), ("NO", RED, 190)]):
        kb = kk(t, t0 + 0.4 + i * 0.2, 0.35)
        p = 1 + 0.05 * math.sin((t - t0) * 5 + i * 1.5)
        r = 120 * back(kb) * p
        d.ellipse((CX + dx - r, CY + 160 - r, CX + dx + r, CY + 160 + r), fill=rgba(c, kb))
        T(d, (CX + dx, CY + 160), lab, 80 * p, WHITE, kb)


ANIMS = {"hook": a_hook, "sobres": a_sobres, "ejemplo": a_ejemplo, "regla": a_regla, "extra": a_extra,
         "tienta": a_tienta, "ojo": a_ojo, "share": a_share, "cta": a_cta, "pregunta": a_pregunta}

# --------------------------------------------------------------------------- tipos genéricos
def a_dona(d, t, t0, t1):
    """Gráfico de dona que se reparte (p. ej. 50/30/20)."""
    parts = [(0.5, BLUE, "50%"), (0.3, AMBER, "30%"), (0.2, GREEN, "20%")]
    r, cx, cy = 260, CX, CY - 40
    acc = -90
    for i, (f, c, lab) in enumerate(parts):
        k = ease(kk(t, t0 + 0.2 + i * 0.6, 0.6))
        if k <= 0:
            continue
        d.pieslice((cx - r, cy - r, cx + r, cy + r), acc, acc + 360 * f * k, fill=rgba(c))
        mid = math.radians(acc + 180 * f)
        if k > 0.8:
            T(d, (cx + (r + 70) * math.cos(mid), cy + (r + 70) * math.sin(mid)), lab, 44, c)
        acc += 360 * f
    d.ellipse((cx - 140, cy - 140, cx + 140, cy + 140), fill=rgba(CREAM))
    T(d, (cx, cy), "SUELDO", 40, INK, kk(t, t0))


def a_curva(d, t, t0, t1):
    """Curva de crecimiento (interés compuesto) que se dibuja sola."""
    x0, y0, w, h = 140, CY + 220, 800, 520
    d.line((x0, y0, x0 + w, y0), fill=rgba(INK, 0.5), width=4)
    d.line((x0, y0, x0, y0 - h), fill=rgba(INK, 0.5), width=4)
    f = ease(clamp((t - t0 - 0.2) / 2.5))
    n = max(2, int(60 * f))
    pts = [(x0 + w * i / 59, y0 - h * (math.exp(2.4 * i / 59) - 1) / (math.exp(2.4) - 1)) for i in range(n)]
    lin = [(x0 + w * i / 59, y0 - h * 0.45 * i / 59) for i in range(n)]
    d.line(lin, fill=rgba(MUTED, 0.7), width=6)
    d.line(pts, fill=rgba(GREEN), width=10)
    px, py = pts[-1]
    d.ellipse((px - 16, py - 16, px + 16, py + 16), fill=rgba(GREEN))
    T(d, (px - 20, py - 50), f"${int(10000 * (math.exp(2.4 * f) - 1) / (math.exp(2.4) - 1) + 1000):,}".replace(",", "."), 44, GREEN, f * 3, anchor="rm")
    T(d, (x0 + w, y0 + 50), "AÑOS", 32, MUTED, kk(t, t0), anchor="rm")


def a_checklist(d, t, t0, t1):
    """Pasos que se marcan uno a uno."""
    items = ["MONTO FIJO", "AUTOMÁTICO", "OTRA CUENTA"]
    for i, it in enumerate(items):
        y = CY - 220 + i * 190
        k = kk(t, t0 + 0.2 + i * 0.5)
        x = 160 + (1 - ease(k)) * -80
        d.rounded_rectangle((x, y - 70, x + 760, y + 70), 30, fill=rgba(WHITE, k), outline=rgba(INK, 0.15 * k), width=3)
        d.rounded_rectangle((x + 30, y - 40, x + 110, y + 40), 16, outline=rgba(GREEN, k), width=6)
        kc = kk(t, t0 + 0.6 + i * 0.5, 0.25)
        if kc > 0:
            d.line((x + 45, y, x + 65, y + 22), fill=rgba(GREEN, kc), width=10)
            d.line((x + 65, y + 22, x + 100, y - 28), fill=rgba(GREEN, kc), width=10)
        T(d, (x + 150, y), f"{i + 1}. {it}", 48, INK, k, anchor="lm")


def a_versus(d, t, t0, t1):
    """Comparación de dos barras: opción A vs opción B."""
    for i, (lab, val, c) in enumerate([("CONTADO", 500, GREEN), ("12 CUOTAS", 567, RED)]):
        x = CX - 190 + i * 380
        f = ease(kk(t, t0 + 0.3 + i * 0.5, 0.9))
        hgt = 560 * val / 600 * f
        base = CY + 300
        d.rounded_rectangle((x - 110, base - hgt, x + 110, base), 24, fill=rgba(c))
        T(d, (x, base - hgt - 50), f"${int(val * f)}", 56, c, f)
        T(d, (x, base + 50), lab, 36, INK, kk(t, t0))
    k = kk(t, t0 + 1.6, 0.3)
    if k > 0:
        s = back(k)
        d.rounded_rectangle((CX + 60 - 90 * s, CY - 330 - 40 * s, CX + 60 + 90 * s, CY - 330 + 40 * s), 30, fill=rgba(AMBER, k))
        T(d, (CX + 60, CY - 330), "+$67", 44 * max(s, 0.1), WHITE, k)


def a_pila(d, t, t0, t1):
    """Monedas que se apilan y un contador que sube (ahorro acumulado)."""
    n = int(clamp((t - t0 - 0.2) / 2.4) * 24)
    for j in range(n):
        col, row = divmod(j, 6)
        x = CX - 300 + col * 200
        y = CY + 260 - row * 46
        d.ellipse((x - 70, y - 22, x + 70, y + 22), fill=rgba(AMBER), outline=rgba((200, 130, 0)), width=4)
    T(d, (CX, CY - 280), f"${n * 50:,}".replace(",", "."), 100, GREEN, kk(t, t0))
    T(d, (CX, CY - 180), f"{n} QUINCENAS × $50", 36, MUTED, kk(t, t0))


def a_linea(d, t, t0, t1):
    """Línea de tiempo con hitos (días o meses)."""
    y = CY
    f = ease(clamp((t - t0 - 0.1) / 1.8))
    d.line((120, y, 120 + 840 * f, y), fill=rgba(BLUE), width=12)
    for i, lab in enumerate(["DÍA 1", "SEMANA 1", "MES 1", "MES 6"]):
        x = 150 + i * 260
        k = kk(t, t0 + 0.2 + i * 0.45, 0.35)
        if k <= 0:
            continue
        r = 34 * back(k)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(WHITE), outline=rgba(BLUE), width=8)
        T(d, (x, y + (-90 if i % 2 else 90)), lab, 34, INK, k)


ANIMS.update({"dona": a_dona, "curva": a_curva, "checklist": a_checklist, "versus": a_versus, "pila": a_pila, "linea": a_linea})


def _safe(d):
    """Evita cajas degeneradas (x1<x0) durante el rebote de entrada."""
    for nm in ("rounded_rectangle", "rectangle", "ellipse", "arc", "pieslice"):
        orig = getattr(d, nm)
        def wrap(xy, *a, _o=orig, **k):
            x0, y0, x1, y1 = xy
            if x1 - x0 < 1 or y1 - y0 < 1:
                return
            return _o(xy, *a, **k)
        setattr(d, nm, wrap)
    return d


# --------------------------------------------------------------------------- estilos visuales
import random
from PIL import ImageChops, ImageFilter, ImageOps

STYLE = "plano"  # plano | sombra | comic | neon | pizarra | papel


@lru_cache(maxsize=8)
def _bg_style(style):
    if style == "plano" or style == "sombra":
        return _bg()
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    if style == "comic":
        d.rectangle((0, 0, W, H), fill=(255, 236, 170, 255))
        for y in range(0, H, 28):  # trama de puntos tipo cómic
            for x in range((y // 28) % 2 * 14, W, 28):
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(245, 214, 140, 255))
    elif style == "neon":
        for y in range(0, H, 4):
            c = tuple(int(a + (b - a) * y / H) for a, b in zip((14, 18, 38), (28, 16, 52)))
            d.rectangle((0, y, W, y + 4), fill=c + (255,))
        for x in range(0, W, 80):
            d.line((x, 0, x, H), fill=(40, 46, 90, 255), width=1)
        for y in range(0, H, 80):
            d.line((0, y, W, y), fill=(40, 46, 90, 255), width=1)
    elif style == "pizarra":
        d.rectangle((0, 0, W, H), fill=(34, 58, 48, 255))
        rnd = random.Random(3)
        for _ in range(9000):
            x, y = rnd.randrange(W), rnd.randrange(H)
            d.point((x, y), fill=(60, 88, 76, 255))
    elif style == "papel":
        d.rectangle((0, 0, W, H), fill=(236, 228, 212, 255))
        rnd = random.Random(5)
        for _ in range(14000):
            x, y = rnd.randrange(W), rnd.randrange(H)
            v = rnd.randrange(215, 235)
            d.point((x, y), fill=(v, v - 6, v - 18, 255))
    return im


def _stylize(L, style):
    """Transforma la capa de gráficos según el estilo."""
    a = L.getchannel("A")
    if style == "sombra":  # sombra suave debajo, look 3D ligero
        sh = Image.new("RGBA", (W, H), (30, 40, 70, 0)); sh.putalpha(a.point(lambda v: v * 0.35))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(sh, (10, 22)); out.alpha_composite(L)
        return out
    if style == "comic":  # contorno negro grueso
        thick = a.filter(ImageFilter.MaxFilter(11)).point(lambda v: 255 if v > 40 else 0)
        ol = Image.new("RGBA", (W, H), (20, 20, 30, 255)); ol.putalpha(thick)
        sh = Image.new("RGBA", (W, H), (20, 20, 30, 255)); sh.putalpha(thick)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(sh, (9, 9)); out.alpha_composite(ol); out.alpha_composite(L)
        return out
    if style == "neon":  # resplandor
        glow = L.filter(ImageFilter.GaussianBlur(18))
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for _ in range(2): out.alpha_composite(glow)
        out.alpha_composite(L)
        return out
    if style == "pizarra":  # trazo de tiza: claro y con grano
        rgb = L.convert("RGB")
        g = ImageOps.grayscale(rgb).point(lambda v: 200 + v // 5)
        tint = Image.merge("RGB", (g, g, g))
        col = Image.blend(rgb, tint, 0.35)
        noise = Image.effect_noise((W, H), 60).point(lambda v: 255 if v > 70 else 120)
        alpha = ImageChops.multiply(a, noise)
        out = col.convert("RGBA"); out.putalpha(alpha)
        return out
    if style == "papel":  # recorte de papel: sombra dura desplazada
        sh = Image.new("RGBA", (W, H), (90, 70, 50, 255)); sh.putalpha(a.point(lambda v: v * 0.45))
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(sh, (8, 10)); out.alpha_composite(L)
        return out
    return L


DARK = {"neon", "pizarra"}


def background(kind, t, t0, t1, style=None):
    global _TXT, INK, MUTED
    style = style or STYLE
    INK, MUTED = ((240, 242, 250), (170, 178, 200)) if style in DARK else ((27, 35, 51), (105, 114, 132))
    TL = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _TXT = ImageDraw.Draw(TL)
    im = _bg_style(style).copy()
    if style in ("plano", "sombra"):
        F = Image.new("RGBA", (W, H), (0, 0, 0, 0)); floaters(_safe(ImageDraw.Draw(F)), t); im.alpha_composite(F)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = _safe(ImageDraw.Draw(L))
    fn = ANIMS.get(kind)
    if fn:
        fn(d, t, t0, t1)
    _TXT = None
    im.alpha_composite(_stylize(L, style))
    if style == "neon":
        im.alpha_composite(TL.filter(ImageFilter.GaussianBlur(6)))
    im.alpha_composite(TL)
    return im
