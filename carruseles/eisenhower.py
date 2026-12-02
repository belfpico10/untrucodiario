"""Carrusel: matriz de Eisenhower (urgente / importante). Uso: python carruseles/eisenhower.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa

TOTAL = 8
PURPLE = (124, 77, 255)
Q = [("1", "HAZLO YA", "Urgente e importante", "Una entrega que vence hoy, un problema con un cliente.", RED),
     ("2", "AGÉNDALO", "Importante, no urgente", "Planificar tu semana, aprender, ejercicio, tus finanzas.", GREEN),
     ("3", "DELÉGALO", "Urgente, no importante", "Muchas reuniones, llamadas y correos que otro puede atender.", AMBER),
     ("4", "ELIMÍNALO", "Ni urgente ni importante", "Revisar redes sin rumbo, tareas que nadie va a extrañar.", MUTED)]


def matrix(n):
    im, d = canvas()
    pill(d, M, 90, "LA MATRIZ", 30, WHITE, BLUE)
    text(d, (M, 170), "Cada tarea va en una de 4 cajas", 58)
    gx, gy, gw, gh, gap = M + 60, 420, (W - 2 * M - 60 - 20) // 2, 300, 20
    d.text((gx + gw // 2, 385), "URGENTE", font=f(28), fill=MUTED, anchor="mm")
    d.text((gx + gw + gap + gw // 2, 385), "NO URGENTE", font=f(28), fill=MUTED, anchor="mm")
    for lbl, yy in (("IMPORTANTE", gy + gh // 2), ("NO IMPORTANTE", gy + gh + gap + gh // 2)):
        t = Image.new("RGBA", (gh, 40), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((gh // 2, 20), lbl, font=f(26), fill=MUTED + (255,), anchor="mm")
        t = t.rotate(90, expand=True)
        im.paste(t, (M + 4, yy - gh // 2), t)
    order = [Q[0], Q[1], Q[2], Q[3]]
    for i, (num, act, desc, ex, c) in enumerate(order):
        x = gx + (i % 2) * (gw + gap)
        y = gy + (i // 2) * (gh + gap)
        d.rounded_rectangle((x, y, x + gw, y + gh), radius=30, fill=c)
        d.text((x + gw // 2, y + gh // 2 - 30), act, font=f(48), fill=WHITE, anchor="mm")
        d.text((x + gw // 2, y + gh // 2 + 40), desc, font=f(26, False), fill=WHITE, anchor="mm")
    footer(d, n, TOTAL); return im


def quad(n, q):
    num, act, desc, ex, c = q
    im, d = canvas()
    pill(d, M, 90, f"CAJA {num}", 30, WHITE, c)
    y = text(d, (M, 170), act, 88, c)
    y = text(d, (M, y + 10), desc, 48, INK)
    card(d, (M, y + 50, W - M, y + 400), shadow_im=im); d = ImageDraw.Draw(im)
    text(d, (M + 40, y + 90), "Ejemplos", 36, MUTED)
    text(d, (M + 40, y + 150), ex, 44, INK, width=W - 2 * M - 80, bold=False)
    tips = {"1": "Hazlo primero, pero si todo vive aquí, estás apagando incendios.",
            "2": "Aquí está lo que de verdad te hace avanzar. Bloquéale tiempo en el calendario.",
            "3": "Si alguien más puede hacerlo bien, pásalo o pon un límite de tiempo.",
            "4": "Bórralo de la lista sin culpa."}
    text(d, (M, y + 460), tips[num], 40, INK)
    footer(d, n, TOTAL); return im


slides = [
    cover("PRODUCTIVIDAD", BLUE, "4 cajas para decidir qué hacer primero", "la matriz de Eisenhower", "s_wait", 0.26, TOTAL),
    bullets("LA IDEA", BLUE, "Dos preguntas para cada tarea", [
        ("¿Es urgente?", "Tiene fecha o consecuencia inmediata si no la haces."),
        ("¿Es importante?", "Te acerca a tus metas de trabajo o de vida.")], 1, TOTAL),
    matrix(2),
    quad(3, Q[0]), quad(4, Q[1]), quad(5, Q[2]), quad(6, Q[3]),
    cta("Guárdalo y ordena tu lista de mañana", 7, TOTAL),
]
print(save(slides, "eisenhower"))
