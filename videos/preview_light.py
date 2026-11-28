"""
Vista previa del nuevo formato (fondo claro + personaje ilustrado + textos animados).
Compone fotogramas fijos de dos escenas para aprobar el diseño antes de renderizar el video.

Uso: python videos/preview_light.py assets/escena1.png assets/escena2.png
Salida: videos/preview_escena1.png, videos/preview_escena2.png
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = Path(__file__).resolve().parent.parent
W, H = 1080, 1920
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

INK = (27, 35, 51)          # texto principal sobre claro
MUTED = (105, 114, 132)
BLUE = (47, 107, 255)
ORANGE = (242, 140, 0)
GREEN = (19, 163, 90)
AMBER = (245, 170, 0)
TT_RED = (254, 44, 85)
PANEL = (255, 255, 255)
SAFE_X = 90


def font(s):
    return ImageFont.truetype(FONT, int(s))


def fit(img):
    """Escala y recorta la ilustración a 1080x1920."""
    r = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * r), int(img.height * r)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H)).convert("RGBA")


def shadow_panel(base, box, radius=36, alpha=235):
    """Tarjeta blanca semiopaca con sombra suave, para que el texto se lea sobre la ilustración."""
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 14, x1, y1 + 14], radius, fill=(30, 40, 60, 60))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle(box, radius, fill=PANEL + (alpha,))
    base.alpha_composite(layer)


def ctext(d, txt, y, size, color):
    d.text((W / 2, y), txt, font=font(size), fill=color, anchor="mm")


def pill(d, cx, cy, txt, size, fg, bg, pad_x=34, pad_y=18):
    tw = font(size).getlength(txt)
    d.rounded_rectangle([cx - tw / 2 - pad_x, cy - size / 2 - pad_y, cx + tw / 2 + pad_x, cy + size / 2 + pad_y],
                        radius=size / 2 + pad_y, fill=bg)
    d.text((cx, cy), txt, font=font(size), fill=fg, anchor="mm")


def subtitle(d, words, active, y=1500, size=74):
    parts = [w.upper() for w in words]
    total = sum(font(size).getlength(p) for p in parts) + 24 * (len(parts) - 1)
    if total > W - 2 * SAFE_X:
        size = int(size * (W - 2 * SAFE_X) / total)
        total = sum(font(size).getlength(p) for p in parts) + 24 * (len(parts) - 1)
    x = (W - total) / 2
    for i, p in enumerate(parts):
        d.text((x, y), p, font=font(size), fill=AMBER if i == active else (255, 255, 255), anchor="lm",
               stroke_width=8, stroke_fill=INK)
        x += font(size).getlength(p) + 24


def progress(d, k):
    d.rectangle([0, 0, W, 10], fill=(230, 226, 215))
    d.rectangle([0, 0, W * k, 10], fill=AMBER)


def scene1(img):
    base = fit(img)
    shadow_panel(base, (SAFE_X, 140, W - SAFE_X, 470))
    d = ImageDraw.Draw(base)
    d.text((W / 2 - 40, 255), "$1.000", font=font(104), fill=INK, anchor="rm")
    d.text((W / 2, 255), "→", font=font(90), fill=MUTED, anchor="mm")
    d.text((W / 2 + 40, 255), "$200", font=font(116), fill=GREEN, anchor="lm")
    pill(d, W / 2, 400, "NO SE TOCAN", 50, INK, AMBER)
    subtitle(d, ["doscientos", "no", "deberías"], 0)
    progress(d, 2.5 / 57.4)
    return base.convert("RGB")


def scene2(img):
    base = fit(img)
    shadow_panel(base, (SAFE_X - 30, 120, W - SAFE_X + 30, 455))
    d = ImageDraw.Draw(base)
    d.text((SAFE_X, 175), "EL PROMPT", font=font(52), fill=BLUE, anchor="lm")
    pill(d, W - SAFE_X - 150, 175, "HAZ CAPTURA", 34, INK, AMBER, pad_x=22, pad_y=12)
    prompt = ["Clasifica cada gasto en necesidad,", "deseo o ahorro, y dime qué", "porcentaje va en cada grupo."]
    for i, line in enumerate(prompt):
        d.text((SAFE_X, 260 + i * 62), line, font=font(46), fill=INK, anchor="lm")
    subtitle(d, ["en", "cada", "grupo"], 2)
    progress(d, 46.5 / 57.4)
    return base.convert("RGB")


if __name__ == "__main__":
    a, b = (Image.open(p) for p in sys.argv[1:3])
    scene1(a).save(BASE / "videos" / "preview_escena1.png")
    scene2(b).save(BASE / "videos" / "preview_escena2.png")
    print("ok")
