"""Carrusel: bola de nieve vs avalancha. Uso: python carruseles/deudas.py  -> carruseles/out/deudas_*.png"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa

OUT = BASE / "carruseles" / "out"
OUT.mkdir(parents=True, exist_ok=True)
TOTAL = 8
# ejemplo ilustrativo (no son datos reales)
DEBTS = [("Tarjeta A", 400, 28), ("Préstamo personal", 2500, 16), ("Tarjeta B", 1200, 35)]


def money(x):
    return f"${x:,.0f}".replace(",", ".")


def s1():
    im, d = canvas()
    pill(d, M, 90, "DINERO", 30, WHITE, BLUE)
    y = text(d, (M, 170), "¿Tienes varias deudas?", 74)
    y = text(d, (M, y + 10), "Así decides cuál pagar primero", 54, BLUE)
    scene(im, "s_promise", (M, y + 50, W - M, H - 150), focus_y=0.42)
    pill(d, W - M - 300, H - 230, "DESLIZA  →", 34, WHITE, INK)
    footer(d, 0, TOTAL); return im


def s2():
    im, d = canvas()
    pill(d, M, 90, "PASO 1", 30, WHITE, BLUE)
    text(d, (M, 170), "Haz una lista de todas tus deudas", 64)
    card(d, (M, 430, W - M, 900), shadow_im=im); d = ImageDraw.Draw(im)
    d.text((M + 40, 470), "Deuda", font=f(32), fill=MUTED)
    d.text((W - M - 340, 470), "Debes", font=f(32), fill=MUTED)
    d.text((W - M - 160, 470), "Interés", font=f(32), fill=MUTED)
    for i, (n, b, r) in enumerate(DEBTS):
        y = 560 + i * 110
        d.line((M + 40, y - 30, W - M - 40, y - 30), fill=(232, 234, 240), width=3)
        d.text((M + 40, y), n, font=f(40), fill=INK)
        d.text((W - M - 340, y), money(b), font=f(40), fill=INK)
        d.text((W - M - 160, y), f"{r}%", font=f(40), fill=RED)
    text(d, (M, 950), "Ejemplo ilustrativo", 28, MUTED, bold=False)
    text(d, (M, 1020), "Y paga el mínimo en todas, sin atrasarte.", 46, INK)
    footer(d, 1, TOTAL); return im


def method_slide(n, tag, color, title, rule, scene_name, focus):
    im, d = canvas()
    pill(d, M, 90, tag, 30, WHITE, color)
    y = text(d, (M, 170), title, 72)
    y = text(d, (M, y + 10), rule, 46, INK, bold=False)
    scene(im, scene_name, (M, y + 40, W - M, H - 150), focus_y=focus)
    footer(d, n, TOTAL); return im


def order_slide(n, color, title, key, label):
    im, d = canvas()
    pill(d, M, 90, "EN EL EJEMPLO", 30, WHITE, color)
    text(d, (M, 170), title, 60)
    order = sorted(DEBTS, key=key)
    for i, (nm, b, r) in enumerate(order):
        y = 430 + i * 230
        card(d, (M, y, W - M, y + 190), shadow_im=im); d = ImageDraw.Draw(im)
        d.ellipse((M + 36, y + 55, M + 116, y + 135), fill=color)
        d.text((M + 76, y + 95), str(i + 1), font=f(46), fill=WHITE, anchor="mm")
        d.text((M + 150, y + 45), nm, font=f(44), fill=INK)
        d.text((M + 150, y + 110), f"{money(b)}  ·  {r}% de interés", font=f(34, False), fill=MUTED)
        if i == 0:
            pill(d, W - M - 250, y + 62, "PRIMERO", 30, WHITE, color)
    text(d, (M, 1130), label, 38, INK)
    footer(d, n, TOTAL); return im


def s7():
    im, d = canvas()
    pill(d, M, 90, "¿CUÁL ELEGIR?", 30, WHITE, INK)
    text(d, (M, 170), "Depende de ti", 72)
    for i, (head, body, color) in enumerate([
        ("Si necesitas motivación", "Bola de nieve: cierras deudas rápido y eso te impulsa a seguir.", BLUE),
        ("Si eres constante", "Avalancha: es la que más ahorra en intereses.", GREEN)]):
        y = 360 + i * 370
        card(d, (M, y, W - M, y + 320), shadow_im=im); d = ImageDraw.Draw(im)
        d.rectangle((M, y + 30, M + 14, y + 290), fill=color)
        text(d, (M + 50, y + 45), head, 46, color, width=W - 2 * M - 90)
        text(d, (M + 50, y + 130), body, 40, INK, width=W - 2 * M - 90, bold=False)
    text(d, (M, 1110), "Lo importante: elegir uno y no soltarlo.", 40, INK)
    footer(d, 6, TOTAL); return im


def s8():
    im, d = canvas()
    y = text(d, (M, 200), "Guárdalo para cuando armes tu plan", 70)
    pill(d, M, y + 40, "📌 GUÁRDALO", 40, INK, AMBER) if False else pill(d, M, y + 40, "GUÁRDALO", 40, INK, AMBER)
    y = text(d, (M, y + 180), "Cada día te dejo un truco nuevo para tu trabajo y tu dinero.", 46, INK, bold=False)
    pill(d, M, y + 40, "SÍGUEME  " + HANDLE, 40, WHITE, (254, 44, 85))
    scene(im, "s_cta", (W // 2 - 10, y + 160, W - M, H - 150), focus_y=0.45)
    footer(d, 7, TOTAL); return im


slides = [
    s1(), s2(),
    method_slide(2, "MÉTODO 1", BLUE, "Bola de nieve", "Todo tu dinero extra va a la deuda MÁS PEQUEÑA. Al terminarla, ese pago se suma a la siguiente.", "s_snowball", 0.62),
    order_slide(3, BLUE, "Bola de nieve: de menor a mayor saldo", lambda x: x[1], "Ves avances rápido: la primera deuda desaparece pronto."),
    method_slide(4, "MÉTODO 2", GREEN, "Avalancha", "El extra va a la deuda con el INTERÉS MÁS ALTO. Luego a la siguiente.", "s_avalanche", 0.6),
    order_slide(5, GREEN, "Avalancha: de mayor a menor interés", lambda x: -x[2], "Tardas más en cerrar la primera, pero pagas menos intereses en total."),
    s7(), s8(),
]
for i, s in enumerate(slides, 1):
    s.save(OUT / f"deudas_{i}.png", optimize=True)
prev = Image.new("RGB", (4 * 270, 2 * 338), WHITE)
for i, s in enumerate(slides):
    prev.paste(s.resize((270, 338)), ((i % 4) * 270, (i // 4) * 338))
prev.save(OUT / "deudas_preview.png")
print("ok", len(slides))
