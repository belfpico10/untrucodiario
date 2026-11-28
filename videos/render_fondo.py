"""
Video 3 — Fondo de emergencia. Reutiliza el kit visual de render_light.py.
Uso: python videos/render_48h.py [--stills]
"""
import argparse, json, math, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_light as K  # tarjeta, textos, cámara (importa el kit; usa su propio audio solo al importar)

BASE = K.BASE
AUDIO = BASE / "audio" / "t-fondo.mp3"
WORDS = json.loads((BASE / "audio" / "t-fondo.words.json").read_text(encoding="utf-8"))["words"]
WORDS = [w for w in WORDS if w.get("type", "word") == "word"]
OUT = BASE / "videos" / "t-fondo.mp4"
W, H, FPS = K.W, K.H, K.FPS
INK, MUTED, BLUE, GREEN, RED, AMBER, TT_RED = K.INK, K.MUTED, K.BLUE, K.GREEN, K.RED, K.AMBER, K.TT_RED
text, pop, pill, panel, prog = K.text, K.pop, K.pill, K.panel, K.prog
SAFE_X = K.SAFE_X


def norm(s):
    return re.sub(r"[^\wáéíóúñü]", "", s.lower())


def at(word, n=0, after=0.0):
    hits = [w["start"] for w in WORDS if norm(w["text"]) == norm(word) and w["start"] >= after]
    return hits[n]


T = {}
T["esa"] = at("esa"); T["guia"] = at("guía"); T["tres"] = at("tres"); T["seis"] = at("seis")
T["arriendo"] = at("arriendo"); T["comida"] = at("comida"); T["servicios"] = at("servicios"); T["transporte"] = at("transporte")
T["no_sueldo"] = at("no", after=T["transporte"]); T["vivir"] = at("vivir")
T["como"] = at("cómo"); T["paso1"] = at("paso"); T["paso2"] = at("paso", 1); T["si_gastas"] = at("si", after=T["paso2"])
T["mil"] = at("mil"); T["paso3"] = at("paso", 2); T["apenas"] = at("apenas")
T["usalo"] = at("úsalo"); T["trabajo1"] = at("trabajo"); T["enfermedad"] = at("enfermedad"); T["reparacion"] = at("reparación")
T["oferta"] = at("una", after=T["reparacion"]); T["sigueme"] = at("sígueme"); T["cada_dia"] = at("cada", after=T["sigueme"])
DURATION = WORDS[-1]["end"] + 0.9


def card(base, t, start, y1=470):
    panel(base, y1, prog(t, start - 0.15, 0.3))


def step(L, t, n, label, k, y=175):
    if k <= 0:
        return
    e = K.ease(k)
    L.d.ellipse((SAFE_X, y - 38, SAFE_X + 76, y + 38), fill=K.rgba(BLUE, e))
    L.d.text((SAFE_X + 38, y), n, font=K.font(48), fill=K.rgba((255, 255, 255), e), anchor="mm")
    L.d.text((SAFE_X + 100, y), label, font=K.font(46), fill=K.rgba(INK, e), anchor="lm")


def chips(L, t, items, y, color):
    f = K.font(36)
    sizes = [f.getlength(s) + 50 for s, _ in items]
    x = (W - sum(sizes) - 20 * (len(items) - 1)) / 2
    for (s, key), w in zip(items, sizes):
        pill(L, x + w / 2, y, s, 36, (255, 255, 255), color, prog(t, T[key], 0.3), pad_x=25, pad_y=12)
        x += w + 20


def s_hook(b, L, t):
    card(b, t, 0)
    text(L, "SI MAÑANA TE QUEDAS", 185, 56, INK, prog(t, 0.05))
    text(L, "SIN INGRESOS…", 270, 56, INK, prog(t, 0.6))
    pop(L, "¿CUÁNTOS MESES AGUANTAS?", 385, 54, RED, prog(t, 1.6, 0.3))


def s_fondo(b, L, t):
    s = T["esa"]; card(b, t, s)
    text(L, "ESA ES TU", 200, 60, MUTED, prog(t, s))
    pop(L, "FONDO DE EMERGENCIA", 330, 60, BLUE, prog(t, s + 0.8, 0.3))


def s_meses(b, L, t):
    s = T["guia"]; card(b, t, s, 480)
    text(L, "LA GUÍA MÁS USADA:", 170, 46, MUTED, prog(t, s))
    pop(L, "3 A 6 MESES", 265, 100, BLUE, prog(t, T["tres"], 0.3))
    text(L, "de gastos esenciales", 345, 44, INK, prog(t, T["seis"] + 0.3))
    chips(L, t, [("ARRIENDO", "arriendo"), ("COMIDA", "comida"), ("SERVICIOS", "servicios"), ("TRANSPORTE", "transporte")], 430, GREEN)


def s_sueldo(b, L, t):
    s = T["no_sueldo"]; card(b, t, s)
    text(L, "NO DE TU SUELDO", 200, 64, RED, prog(t, s))
    text(L, "sino de lo que necesitas", 300, 50, INK, prog(t, s + 0.9))
    text(L, "PARA VIVIR", 380, 60, GREEN, prog(t, T["vivir"]))


def s_p1(b, L, t):
    s = T["como"]; card(b, t, s)
    text(L, "¿CÓMO EMPEZAR?", 175, 56, MUTED, prog(t, s))
    step(L, t, "1", "SUMA TUS GASTOS", prog(t, T["paso1"]), y=290)
    text(L, "esenciales de un mes", 380, 46, INK, prog(t, T["paso1"] + 1.0))


def s_p2(b, L, t):
    s = T["paso2"]; card(b, t, s)
    step(L, t, "2", "MULTIPLÍCALO × 3", prog(t, s))
    text(L, "$600 × 3", 300, 64, MUTED, prog(t, T["si_gastas"]))
    pop(L, "= $1.800", 400, 84, GREEN, prog(t, T["mil"], 0.3))


def s_p3(b, L, t):
    s = T["paso3"]; card(b, t, s)
    step(L, t, "3", "CUENTA APARTE", prog(t, s))
    text(L, "que no veas todos los días", 290, 46, MUTED, prog(t, s + 1.2))
    pill(L, W / 2, 390, "TRANSFIERE APENAS COBRAS", 44, INK, AMBER, prog(t, T["apenas"], 0.3))


def s_uso(b, L, t):
    s = T["usalo"]; card(b, t, s)
    text(L, "SOLO EMERGENCIAS DE VERDAD", 175, 50, INK, prog(t, s))
    text(L, "✓ Perder el trabajo", 265, 46, GREEN, prog(t, T["trabajo1"] - 0.3))
    text(L, "✓ Una enfermedad", 330, 46, GREEN, prog(t, T["enfermedad"]))
    text(L, "✓ Una reparación urgente", 395, 46, GREEN, prog(t, T["reparacion"]))


def s_oferta(b, L, t):
    s = T["oferta"]; card(b, t, s)
    pop(L, "UNA OFERTA", 220, 90, INK, prog(t, s, 0.3))
    text(L, "NO ES UNA EMERGENCIA", 350, 62, RED, prog(t, s + 0.6))


def s_cta(b, L, t):
    s = T["sigueme"]; card(b, t, s, 480)
    text(L, "UN TRUCO NUEVO", 175, 60, INK, prog(t, T["cada_dia"]))
    text(L, "CADA DÍA", 265, 90, AMBER, prog(t, T["cada_dia"] + 0.3))
    k = prog(t, s, 0.3)
    if k > 0:
        pill(L, W / 2 - 150, 400, "SÍGUEME", int(56 * (1 + 0.05 * math.sin((t - s) * 6))), (255, 255, 255), TT_RED, k, pad_x=40, pad_y=20)
    pill(L, W / 2 + 190, 400, "GUÁRDALO", 44, INK, (236, 239, 245), prog(t, s + 1.5, 0.3))


SCENES = [
    ("hook", "s_umbrella", "in", 0.0, s_hook),
    ("fondo", "s_rule", "pan_r", T["esa"] - 0.15, s_fondo),
    ("meses", "s_wait", "out", T["guia"] - 0.15, s_meses),
    ("sueldo", "s_adjust", "pan_l", T["no_sueldo"] - 0.15, s_sueldo),
    ("p1", "s_prompt", "in", T["como"] - 0.15, s_p1),
    ("p2", "s_example", "pan_r", T["paso2"] - 0.15, s_p2),
    ("p3", "s_hook", "out", T["paso3"] - 0.15, s_p3),
    ("uso", "s_umbrella", "pan_l", T["usalo"] - 0.15, s_uso),
    ("oferta", "s_tempt", "in", T["oferta"] - 0.15, s_oferta),
    ("cta", "s_cta", "out", T["sigueme"] - 0.15, s_cta),
]
for name, img, mv, *_ in SCENES:
    K.SCENE_IMG[name] = img
    K.MOTION[name] = mv
K.YOFF.update({"cta": 0.0, "hook": 0.0, "uso": 0.0})


def blocks(max_words=3):
    out, cur = [], []
    for w in WORDS:
        cur.append(w)
        if len(cur) >= max_words or w["text"][-1] in ".,:;?!¿":
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    res = []
    for i, b in enumerate(out):
        end = out[i + 1][0]["start"] if i + 1 < len(out) else b[-1]["end"] + 0.5
        res.append((b[0]["start"], min(end, b[-1]["end"] + 0.6), b))
    return res


BLOCKS = blocks()


def subtitles(L, t):
    for s, e, ws in BLOCKS:
        if s <= t < e:
            size = 74
            parts = [w["text"].strip(".,:;").upper() for w in ws]
            f = K.font
            total = sum(f(size).getlength(p) for p in parts) + 24 * (len(parts) - 1)
            if total > W - 2 * SAFE_X:
                size = int(size * (W - 2 * SAFE_X) / total)
                total = sum(f(size).getlength(p) for p in parts) + 24 * (len(parts) - 1)
            x = (W - total) / 2
            y = K.SUB_Y + (1 - K.back(prog(t, s, 0.15))) * 16
            for w, p in zip(ws, parts):
                act = w["start"] <= t < w["end"] + 0.05
                L.d.text((x, y), p, font=f(size), fill=AMBER + (255,) if act else (255, 255, 255, 255),
                         anchor="lm", stroke_width=8, stroke_fill=INK + (255,))
                x += f(size).getlength(p) + 24
            return


def frame(t):
    idx = max(i for i, sc in enumerate(SCENES) if sc[3] <= t)
    name, _, _, a, fn = SCENES[idx]
    b_end = SCENES[idx + 1][3] if idx + 1 < len(SCENES) else DURATION
    base = K.scene_bg(name, t, a, b_end)
    L = K.Layer()
    fn(base, L, t)
    subtitles(L, t)
    L.d.rectangle((0, 0, W, 10), fill=(230, 226, 215, 255))
    L.d.rectangle((0, 0, W * K.clamp(t / DURATION), 10), fill=AMBER + (255,))
    base.alpha_composite(L.img)
    return base.convert("RGB")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--stills", action="store_true")
    if ap.parse_args().stills:
        from PIL import Image
        ims = [frame(sc[3] + 2.4).resize((216, 384)) for sc in SCENES]
        s = Image.new("RGB", (5 * 216, 2 * 384))
        for i, im in enumerate(ims):
            s.paste(im, ((i % 5) * 216, (i // 5) * 384))
        s.save(BASE / "videos" / "contact_fondo.png"); return 0
    n = int(DURATION * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(AUDIO), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", f"{DURATION:.2f}", "-movflags", "+faststart", str(OUT)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print(OUT, f"{DURATION:.1f}s"); return p.returncode


if __name__ == "__main__":
    sys.exit(main())
