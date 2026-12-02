"""Carrusel: interés compuesto con $50 al mes.
Cálculo: aporte mensual de $50, capitalización mensual (valor futuro de una anualidad).
Tasas 5% y 8% anuales son EJEMPLOS ilustrativos, no rendimientos garantizados.
Uso: python carruseles/interes.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa

TOTAL = 8
NOTE = "Ejemplo ilustrativo: las tasas no son rendimientos garantizados. Toda inversión tiene riesgo."


def fv(monthly, annual, years):
    m, n = annual / 12, years * 12
    return monthly * n if annual == 0 else monthly * ((1 + m) ** n - 1) / m


def money(x):
    return f"${x:,.0f}".replace(",", ".")


def bars(n, tag, title, rows, note):
    im, d = canvas()
    pill(d, M, 90, tag, 30, WHITE, GREEN)
    text(d, (M, 170), title, 56)
    mx = max(v for _, v, _ in rows)
    top, bw = 420, W - 2 * M - 40
    for i, (label, v, c) in enumerate(rows):
        y = top + i * 190
        d.text((M, y), label, font=f(36), fill=INK)
        w = int(bw * v / mx)
        d.rounded_rectangle((M, y + 56, M + w, y + 126), radius=20, fill=c)
        val = money(v)
        tw = d.textlength(val, font=f(40))
        if w > tw + 40:
            d.text((M + w - tw - 20, y + 68), val, font=f(40), fill=WHITE)
        else:
            d.text((M + w + 16, y + 68), val, font=f(40), fill=c)
    if note.startswith("Doble"):
        text(d, (M, top + len(rows) * 190 + 20), "Doble de tiempo, más del triple de dinero.", 44, INK)
        note = NOTE
    text(d, (M, H - 260), note, 28, MUTED, bold=False)
    footer(d, n, TOTAL); return im


put = fv(50, 0, 20)
r5, r8 = fv(50, .05, 20), fv(50, .08, 20)
r8_10 = fv(50, .08, 10)

s_what = bullets("¿QUÉ ES?", BLUE, "Interés compuesto", [
    ("Ganas intereses…", "…sobre tu dinero y también sobre los intereses que ya ganaste."),
    ("Por eso crece cada vez más rápido", "Al principio casi no se nota. Con los años se acelera.")], 1, TOTAL)

s_split = None
im, d = canvas()
pill(d, M, 90, "CON 8% ANUAL", 30, WHITE, GREEN)
text(d, (M, 170), "¿De dónde sale ese dinero?", 60)
card(d, (M, 380, W - M, 850), shadow_im=im); d = ImageDraw.Draw(im)
total_w = W - 2 * M - 80
wp = int(total_w * put / r8)
d.rounded_rectangle((M + 40, 440, M + 40 + wp, 540), radius=18, fill=BLUE)
d.rounded_rectangle((M + 40 + wp + 8, 440, M + 40 + total_w, 540), radius=18, fill=GREEN)
d.text((M + 40, 590), f"Lo que pusiste: {money(put)}", font=f(42), fill=BLUE)
d.text((M + 40, 660), f"Lo que ganaste: {money(r8 - put)}", font=f(42), fill=GREEN)
d.text((M + 40, 760), f"Total: {money(r8)}", font=f(54), fill=INK)
text(d, (M, 900), "En 20 años, más de la mitad sale de los intereses.", 42, INK)
text(d, (M, H - 260), NOTE, 28, MUTED, bold=False)
footer(d, 3, TOTAL)
s_split = im

slides = [
    cover("DINERO", GREEN, "$50 al mes durante 20 años", "¿cuánto tendrías?", "s_promise", 0.22, TOTAL),
    s_what,
    bars(2, "20 AÑOS · $50 AL MES", "Mismo esfuerzo, distinto resultado", [
        ("Guardado sin invertir", put, MUTED), ("Invertido al 5% anual", r5, BLUE), ("Invertido al 8% anual", r8, GREEN)], NOTE),
    s_split,
    bars(4, "EL TIEMPO PESA MÁS", "Empezar 10 años antes cambia todo", [
        ("10 años al 8%", r8_10, BLUE), ("20 años al 8%", r8, GREEN)], "Doble de tiempo, más del triple de dinero. " + NOTE),
    bullets("CÓMO EMPEZAR", BLUE, "Tres hábitos simples", [
        ("1. Monto fijo y automático", "Que salga solo el día de cobro, aunque sean $20."),
        ("2. No lo toques", "Sacarlo antes de tiempo corta el efecto."),
        ("3. Reinvierte lo que ganes", "Así los intereses también generan intereses.")], 5, TOTAL),
    bullets("ANTES DE INVERTIR", AMBER, "Ten esto primero", [
        ("Fondo de emergencia", "Para no tener que sacar tu inversión ante un imprevisto."),
        ("Deudas caras bajo control", "Una tarjeta suele cobrar más de lo que rinde una inversión.")], 6, TOTAL),
    cta("Guárdalo y empieza este mes", 7, TOTAL),
]
print(save(slides, "interes"), money(put), money(r5), money(r8), money(r8_10))
