"""
Video 2 — Regla de las 48 horas. Reutiliza el kit visual de render_light.py.
Uso: python videos/render_48h.py [--stills]
"""
import argparse, json, math, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_light as K  # tarjeta, textos, cámara (importa el kit; usa su propio audio solo al importar)

BASE = K.BASE
AUDIO = BASE / "audio" / "t-48h.mp3"
WORDS = json.loads((BASE / "audio" / "t-48h.words.json").read_text(encoding="utf-8"))["words"]
WORDS = [w for w in WORDS if w.get("type", "word") == "word"]
OUT = BASE / "videos" / "t-48h.mp4"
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
T["ves"] = at("ves"); T["dos_dias"] = at("dos"); T["usa"] = at("usa")
T["cuarenta"] = at("cuarenta")
T["paso1"] = at("paso"); T["anotas"] = at("anotas"); T["precio"] = at("precio")
T["paso2"] = at("paso", 1); T["paso3"] = at("paso", 2)
T["todavia"] = at("todavía"); T["efectivo"] = at("efectivo")
T["si_resp"] = at("si", after=T["efectivo"]); T["culpa"] = at("culpa")
T["si_no"] = at("no", after=T["culpa"]); T["muchas"] = at("muchas"); T["sigueme"] = at("sígueme")
T["cada_dia"] = at("cada", after=T["sigueme"])
DURATION = WORDS[-1]["end"] + 0.9


def card(base, t, start, y1=470):
    panel(base, y1, prog(t, start - 0.15, 0.3))


def s_hook(b, L, t):
    card(b, t, 0)
    text(L, "ANTES DE COMPRAR", 200, 66, INK, prog(t, 0.05))
    pop(L, "HAZ ESTO", 330, 110, AMBER, prog(t, 1.2, 0.3))


def s_problem(b, L, t):
    s = T["ves"]; card(b, t, s)
    text(L, "VES UNA OFERTA → COMPRAS", 190, 50, INK, prog(t, s))
    text(L, "2 DÍAS DESPUÉS:", 290, 50, MUTED, prog(t, T["dos_dias"]))
    pop(L, "¿PARA QUÉ?", 385, 90, RED, prog(t, T["dos_dias"] + 1.2, 0.3))


def s_rule(b, L, t):
    s = T["usa"]; card(b, t, s)
    text(L, "LA REGLA DE LAS", 190, 60, INK, prog(t, s))
    pop(L, "48 HORAS", 330, 130, BLUE, prog(t, T["cuarenta"], 0.35))


def step(L, t, n, label, k, y=175):
    if k <= 0:
        return
    e = K.ease(k)
    L.d.ellipse((SAFE_X, y - 38, SAFE_X + 76, y + 38), fill=K.rgba(BLUE, e))
    L.d.text((SAFE_X + 38, y), n, font=K.font(48), fill=K.rgba((255, 255, 255), e), anchor="mm")
    L.d.text((SAFE_X + 100, y), label, font=K.font(46), fill=K.rgba(INK, e), anchor="lm")


def s_p1(b, L, t):
    s = T["paso1"]; card(b, t, s)
    step(L, t, "1", "NO LO COMPRES HOY", prog(t, s))
    text(L, "Si no estaba en tu presupuesto,", 290, 42, MUTED, prog(t, s + 0.8))
    text(L, "hoy no se compra.", 360, 52, INK, prog(t, s + 1.4))


def s_p1b(b, L, t):
    card(b, t, T["anotas"])
    step(L, t, "1", "NO LO COMPRES HOY", 1)
    pill(L, W / 2, 330, "ANÓTALO EN UNA LISTA", 48, INK, AMBER, prog(t, T["anotas"], 0.3))
    text(L, "con su precio", 420, 44, MUTED, prog(t, T["precio"]))


def s_p2(b, L, t):
    s = T["paso2"]; card(b, t, s)
    step(L, t, "2", "ESPERA", prog(t, s))
    pop(L, "2 DÍAS", 330, 130, BLUE, prog(t, s + 0.5, 0.35))


def s_p3(b, L, t):
    s = T["paso3"]; card(b, t, s, 480)
    step(L, t, "3", "PREGÚNTATE:", prog(t, s))
    text(L, "¿Todavía lo quiero?", 290, 54, INK, prog(t, T["todavia"]))
    text(L, "¿Lo pagaría en efectivo, hoy?", 390, 50, INK, prog(t, T["efectivo"] - 0.6))


def s_result(b, L, t):
    s = T["si_resp"]; card(b, t, s)
    pill(L, W / 2, 210, "SÍ  →  CÓMPRALO SIN CULPA", 46, (255, 255, 255), GREEN, prog(t, s, 0.3))
    pill(L, W / 2, 360, "NO  →  DINERO AHORRADO", 46, INK, AMBER, prog(t, T["si_no"], 0.3))


def s_antojo(b, L, t):
    s = T["muchas"]; card(b, t, s)
    text(L, "MUCHAS VECES", 200, 56, MUTED, prog(t, s))
    pop(L, "EL ANTOJO SE PASA SOLO", 330, 64, INK, prog(t, s + 0.6, 0.3))


def s_cta(b, L, t):
    s = T["sigueme"]; card(b, t, s, 480)
    text(L, "UN TRUCO NUEVO", 175, 60, INK, prog(t, T["cada_dia"]))
    text(L, "CADA DÍA", 265, 90, AMBER, prog(t, T["cada_dia"] + 0.3))
    k = prog(t, s, 0.3)
    if k > 0:
        pill(L, W / 2 - 150, 400, "SÍGUEME", int(56 * (1 + 0.05 * math.sin((t - s) * 6))), (255, 255, 255), TT_RED, k, pad_x=40, pad_y=20)
    pill(L, W / 2 + 190, 400, "GUÁRDALO", 44, INK, (236, 239, 245), prog(t, s + 1.5, 0.3))


# escena, imagen en assets/, movimiento, inicio, función
SCENES = [
    ("hook", "s_tempt", "in", 0.0, s_hook),
    ("problem", "s_problem", "pan_r", T["ves"] - 0.15, s_problem),
    ("rule", "s_rule", "out", T["usa"] - 0.15, s_rule),
    ("p1", "s_hook", "in", T["paso1"] - 0.15, s_p1),
    ("p1b", "s_prompt", "pan_l", T["anotas"] - 0.15, s_p1b),
    ("p2", "s_wait", "out", T["paso2"] - 0.15, s_p2),
    ("p3", "s_adjust", "pan_r", T["paso3"] - 0.15, s_p3),
    ("result", "s_example", "in", T["si_resp"] - 0.15, s_result),
    ("antojo", "s_wait", "in", T["muchas"] - 0.15, s_antojo),
    ("cta", "s_cta", "out", T["sigueme"] - 0.15, s_cta),
]
for name, img, mv, *_ in SCENES:
    K.SCENE_IMG[name] = img
    K.MOTION[name] = mv
K.YOFF.update({"cta": 0.0})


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
        ims = [frame(sc[3] + 1.6).resize((216, 384)) for sc in SCENES]
        s = Image.new("RGB", (5 * 216, 2 * 384))
        for i, im in enumerate(ims):
            s.paste(im, ((i % 5) * 216, (i // 5) * 384))
        s.save(BASE / "videos" / "contact_48h.png"); return 0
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
