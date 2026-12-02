"""Carrusel: tarjeta de crédito sin pagar intereses.
Fuente: CFPB, "What is a grace period for a credit card?" y advertencia de pago mínimo (Reg. Z 1026.7(b)(12)).
Uso: python carruseles/tarjeta.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa

TOTAL = 8
NOTE = "Las condiciones cambian según el país y el banco: revisa las de tu tarjeta."


def timeline():
    im, d = canvas()
    pill(d, M, 90, "LAS 2 FECHAS", 30, WHITE, BLUE)
    text(d, (M, 170), "Fecha de corte y fecha de pago no son lo mismo", 58)
    pts = [("Compras", "Usas la tarjeta durante el mes.", MUTED),
           ("Fecha de corte", "Se cierra el mes y llega tu estado de cuenta con el total.", BLUE),
           ("Fecha de pago", "Último día para pagar ese total.", GREEN)]
    x, y0, step = M + 40, 410, 175
    d.line((x, y0 + 20, x, y0 + 20 + 2 * step), fill=(205, 210, 220), width=8)
    d.line((x, y0 + 20 + step, x, y0 + 20 + 2 * step), fill=AMBER, width=8)
    for i, (h, t, c) in enumerate(pts):
        y = y0 + i * step
        d.ellipse((x - 22, y, x + 22, y + 44), fill=c)
        d.text((x + 50, y - 2), h, font=f(44), fill=c)
        text(d, (x + 50, y + 56), t, 34, INK, width=W - 2 * M - 110, bold=False)
    card(d, (M, 930, W - M, 1110), fill=(255, 246, 222)); d = ImageDraw.Draw(im)
    text(d, (M + 40, 960), "Entre el corte y el pago está el periodo de gracia: no corren intereses en compras si pagas el total.", 36, INK, width=W - 2 * M - 80, bold=False)
    footer(d, 1, TOTAL); return im


def rule():
    im, d = canvas()
    pill(d, M, 90, "LA REGLA", 30, WHITE, GREEN)
    y = text(d, (M, 170), "Paga el TOTAL del estado de cuenta antes de la fecha de pago", 60)
    card(d, (M, y + 40, W - M, y + 440), shadow_im=im); d = ImageDraw.Draw(im)
    rows = [("Pagas el total", "0 intereses en compras", GREEN), ("Pagas una parte", "intereses sobre lo que quedó", AMBER), ("Pagas el mínimo", "intereses + años de deuda", RED)]
    for i, (a, b, c) in enumerate(rows):
        yy = y + 75 + i * 120
        d.ellipse((M + 40, yy + 4, M + 76, yy + 40), fill=c)
        d.text((M + 100, yy), a, font=f(38), fill=INK)
        d.text((M + 100, yy + 48), b, font=f(30, False), fill=MUTED)
    text(d, (M, y + 490), "Funciona si tu tarjeta da periodo de gracia: la mayoría lo da en compras, pero no es obligatorio.", 34, INK, bold=False)
    text(d, (M, H - 250), NOTE, 28, MUTED, bold=False)
    footer(d, 2, TOTAL); return im


slides = [
    cover("DINERO", BLUE, "Tu tarjeta no te cobra intereses", "si haces esto", "s_hook", 0.18, TOTAL),
    timeline(),
    rule(),
    bullets("ERROR 1", RED, "Pagar solo el mínimo", [
        ("Parece cómodo, sale carísimo", "Pagas intereses sobre todo el saldo y la deuda puede durar años."),
        ("Pagar más que el mínimo", "Siempre baja los intereses y te saca antes de la deuda.")], 3, TOTAL),
    bullets("ERROR 2", RED, "Sacar efectivo con la tarjeta", [
        ("Sin periodo de gracia", "Los avances en efectivo suelen cobrar intereses desde el mismo día."),
        ("Ojo con las comisiones", "Puede haber un cargo extra por retiro: revísalo en tu contrato.")], 4, TOTAL, note=NOTE),
    bullets("ERROR 3", RED, "Pagar el total “a veces”", [
        ("Pierdes el beneficio", "Si un mes no pagas el total, puedes perder el periodo de gracia ese mes y el siguiente."),
        ("La constancia es la clave", "El periodo de gracia se mantiene solo si pagas el total todos los meses.")], 5, TOTAL),
    bullets("EL TRUCO", GREEN, "Hazlo automático", [
        ("1. Anota tu fecha de pago", "Está en tu estado de cuenta o en la app del banco."),
        ("2. Programa el pago del total", "Débito automático o recordatorio 3 días antes."),
        ("3. Gasta solo lo que puedas pagar", "La tarjeta es un medio de pago, no dinero extra.")], 6, TOTAL),
    cta("Guárdalo y revisa tu tarjeta hoy", 7, TOTAL),
]
print(save(slides, "tarjeta"))
