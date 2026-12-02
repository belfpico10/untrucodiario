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


# ---------------------------------------------------------------- plantillas reutilizables
CTA_RED = (254, 44, 85)


def cover(tag, tag_color, title, sub, scene_name, top, total):
    im, d = canvas()
    pill(d, M, 90, tag, 30, WHITE, tag_color)
    y = text(d, (M, 170), title, 74)
    y = text(d, (M, y + 10), sub, 50, tag_color)
    scene(im, scene_name, (M, y + 50, W - M, H - 150), top=top)
    d = ImageDraw.Draw(im)
    pill(d, W - M - 300, H - 230, "DESLIZA  →", 34, WHITE, INK)
    footer(d, 0, total); return im


def cta(title, n, total):
    im, d = canvas()
    y = text(d, (M, 110), title, 62)
    scene(im, "s_cta", (M, y + 30, W - M, 1010), top=0.19)
    d = ImageDraw.Draw(im)
    x = pill(d, M, 1040, "GUÁRDALO", 38, INK, AMBER)
    pill(d, x + 20, 1040, "SÍGUEME", 38, WHITE, CTA_RED)
    text(d, (M, 1130), "Cada día te dejo un truco nuevo para tu trabajo y tu dinero.", 36, INK, bold=False)
    footer(d, n, total); return im


def bullets(tag, tag_color, title, items, n, total, note=None):
    """items: lista de (encabezado, texto)."""
    im, d = canvas()
    pill(d, M, 90, tag, 30, WHITE, tag_color)
    y = text(d, (M, 170), title, 60) + 30
    hgt = (H - 200 - y - (90 if note else 0)) // len(items) - 24
    for i, (head, body) in enumerate(items):
        top = y + i * (hgt + 24)
        card(d, (M, top, W - M, top + hgt), shadow_im=im); d = ImageDraw.Draw(im)
        d.rectangle((M, top + 24, M + 12, top + hgt - 24), fill=tag_color)
        yy = text(d, (M + 44, top + 34), head, 46, tag_color, width=W - 2 * M - 80)
        text(d, (M + 44, yy + 10), body, 40, INK, width=W - 2 * M - 80, bold=False)
    if note:
        text(d, (M, H - 250), note, 28, MUTED, bold=False)
    footer(d, n, total); return im


def save(slides, name):
    out = BASE / "carruseles" / "out"
    out.mkdir(parents=True, exist_ok=True)
    for i, s in enumerate(slides, 1):
        s.save(out / f"{name}_{i}.png", optimize=True)
    prev = Image.new("RGB", (4 * 270, ((len(slides) + 3) // 4) * 338), WHITE)
    for i, s in enumerate(slides):
        prev.paste(s.resize((270, 338)), ((i % 4) * 270, (i // 4) * 338))
    prev.save(out / f"{name}_preview.png")
    return out / f"{name}_preview.png"
