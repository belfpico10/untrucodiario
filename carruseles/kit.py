"""
Kit de carruseles (infografías) para Instagram/TikTok: 1080x1350 (4:5), mismo estilo que los videos.
Cero créditos: texto y gráficos con código + escenas del banco assets/s_*.png.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = Path(__file__).resolve().parent.parent
W, H = 1080, 1350
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
INK, MUTED, BLUE, GREEN, RED, AMBER = (27, 35, 51), (105, 114, 132), (47, 107, 255), (19, 163, 90), (229, 56, 79), (245, 170, 0)
CREAM, MINT, WHITE = (250, 246, 236), (225, 244, 236), (255, 255, 255)
M = 80  # margen lateral
HANDLE = "@untrucodiario"


def f(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size)


def canvas(bg=CREAM):
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    # franja menta inferior suave, como el fondo de los videos
    d.rectangle((0, H - 300, W, H), fill=MINT)
    return im, d


def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def text(d, xy, s, size, color=INK, width=W - 2 * M, bold=True, anchor="la", gap=1.18, align="left"):
    fo = f(size, bold)
    x, y = xy
    for line in wrap(d, s, fo, width):
        if align == "center":
            d.text((W / 2, y), line, font=fo, fill=color, anchor="ma")
        else:
            d.text((x, y), line, font=fo, fill=color)
        y += int(size * gap)
    return y


def pill(d, x, y, s, size, fg, bg, pad=(30, 14)):
    fo = f(size)
    w = d.textlength(s, font=fo)
    d.rounded_rectangle((x, y, x + w + 2 * pad[0], y + size + 2 * pad[1]), radius=(size + 2 * pad[1]) // 2, fill=bg)
    d.text((x + pad[0], y + pad[1] - 2), s, font=fo, fill=fg)
    return x + w + 2 * pad[0]


def card(d, box, fill=WHITE, r=36, shadow_im=None):
    if shadow_im is not None:
        sh = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 10, box[2], box[3] + 10), radius=r, fill=60)
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        shadow_im.paste((200, 196, 186), mask=sh)
    d.rounded_rectangle(box, radius=r, fill=fill)


def scene(im, name, box, focus_y=0.55, top=None):
    """Pega una escena del banco recortada (cover) dentro de box, con esquinas redondeadas.
    top: fracción de la imagen donde empieza el recorte (p. ej. 0.24 = un poco sobre la cabeza)."""
    src = Image.open(BASE / "assets" / f"{name}.png").convert("RGB")
    bw, bh = box[2] - box[0], box[3] - box[1]
    s = max(bw / src.width, bh / src.height)
    src = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
    y0 = src.height * top if top is not None else src.height * focus_y - bh / 2
    top = int(max(0, min(src.height - bh, y0)))
    left = (src.width - bw) // 2
    crop = src.crop((left, top, left + bw, top + bh))
    mask = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, bw, bh), radius=36, fill=255)
    im.paste(crop, box[:2], mask)


def footer(d, n, total):
    d.text((M, H - 70), HANDLE, font=f(30), fill=MUTED, anchor="lm")
    # puntos de progreso
    x = W - M - total * 26
    for i in range(total):
        d.ellipse((x + i * 26, H - 80, x + i * 26 + 14, H - 66), fill=INK if i == n else (200, 204, 212))
