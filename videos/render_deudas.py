"""
Video — Deudas: bola de nieve vs avalancha (voz Google Chirp 3 HD Orus). Reutiliza el kit visual de render_light.py.
Uso: python videos/render_deudas.py [--stills]
"""
import argparse, json, math, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_light as K  # tarjeta, textos, cámara (importa el kit; usa su propio audio solo al importar)

BASE = K.BASE
AUDIO = BASE / "audio" / "t-deudas.mp3"
WORDS = json.loads((BASE / "audio" / "t-deudas.words.json").read_text(encoding="utf-8"))["words"]
WORDS = [w for w in WORDS if w.get("type", "word") == "word"]
OUT = BASE / "videos" / "t-deudas.mp4"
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
T["primero"] = at("primero", after=6.0); T["paga"] = at("paga"); T["minimo"] = at("mínimo")
T["bola"] = at("método"); T["pequena"] = at("pequeña"); T["cuando"] = at("cuando")
T["ves"] = at("ves"); T["aval"] = at("método", 1); T["alto"] = at("alto")
T["tardas"] = at("tardas"); T["pagas"] = at("pagas"); T["cual"] = at("cuál", after=T["pagas"])
T["si1"] = at("si", after=T["cual"]); T["si2"] = at("si", 1, after=T["cual"]); T["sigueme"] = at("sígueme")
T["cada_dia"] = at("cada", after=T["sigueme"])
DURATION = WORDS[-1]["end"] + 0.9


def card(base, t, start, y1=470):
    panel(base, y1, prog(t, start - 0.15, 0.3))


def s_hook(b, L, t):
    card(b, t, 0)
    text(L, "¿VARIAS DEUDAS?", 200, 76, INK, prog(t, 0.05))
    pop(L, "¿CUÁL PAGO PRIMERO?", 330, 72, RED, prog(t, 2.2, 0.3))


def s_lista(b, L, t):
    s = T["primero"]; card(b, t, s)
    text(L, "PASO 1: HAZ UNA LISTA", 180, 56, INK, prog(t, s))
    pill(L, W / 2, 300, "CUÁNTO DEBES", 46, INK, AMBER, prog(t, s + 2.5, 0.3))
    pill(L, W / 2, 400, "QUÉ INTERÉS TE COBRAN", 46, (255, 255, 255), RED, prog(t, s + 4.8, 0.3))


def s_minimo(b, L, t):
    s = T["paga"]; card(b, t, s)
    text(L, "PAGA EL MÍNIMO", 200, 70, INK, prog(t, s))
    pop(L, "EN TODAS", 330, 100, BLUE, prog(t, T["minimo"] + 0.4, 0.3))


def s_bola(b, L, t):
    s = T["bola"]; card(b, t, s)
    text(L, "MÉTODO 1", 180, 46, MUTED, prog(t, s))
    pop(L, "BOLA DE NIEVE", 270, 88, BLUE, prog(t, s + 0.8, 0.3))
    pill(L, W / 2, 400, "EXTRA → LA DEUDA MÁS PEQUEÑA", 40, INK, AMBER, prog(t, T["pequena"] - 1.2, 0.3))


def s_bola2(b, L, t):
    s = T["cuando"]; card(b, t, s)
    text(L, "AL TERMINARLA, ESE PAGO", 190, 50, INK, prog(t, s))
    text(L, "SE SUMA A LA SIGUIENTE", 270, 50, INK, prog(t, s + 1.5))
    pop(L, "AVANCES RÁPIDOS", 380, 70, GREEN, prog(t, T["ves"], 0.3))


def s_aval(b, L, t):
    s = T["aval"]; card(b, t, s)
    text(L, "MÉTODO 2", 180, 46, MUTED, prog(t, s))
    pop(L, "AVALANCHA", 270, 100, GREEN, prog(t, s + 0.8, 0.3))
    pill(L, W / 2, 400, "EXTRA → EL INTERÉS MÁS ALTO", 40, (255, 255, 255), RED, prog(t, T["alto"] - 1.2, 0.3))


def s_aval2(b, L, t):
    s = T["tardas"]; card(b, t, s)
    text(L, "TARDAS MÁS EN CERRAR LA PRIMERA", 200, 44, MUTED, prog(t, s))
    pop(L, "PERO PAGAS MENOS INTERESES", 330, 58, GREEN, prog(t, T["pagas"], 0.3))


def s_elegir(b, L, t):
    s = T["cual"]; card(b, t, s)
    text(L, "¿CUÁL ELEGIR?", 170, 70, INK, prog(t, s))
    pill(L, W / 2, 290, "MOTIVACIÓN → BOLA DE NIEVE", 42, (255, 255, 255), BLUE, prog(t, T["si1"], 0.3))
    pill(L, W / 2, 400, "CONSTANCIA → AVALANCHA", 42, (255, 255, 255), GREEN, prog(t, T["si2"], 0.3))


def s_cta(b, L, t):
    s = T["sigueme"]; card(b, t, s, 480)
    text(L, "UN TRUCO NUEVO", 175, 60, INK, prog(t, T["cada_dia"]))
    text(L, "CADA DÍA", 265, 90, AMBER, prog(t, T["cada_dia"] + 0.3))
    k = prog(t, s, 0.3)
    if k > 0:
        pill(L, W / 2 - 150, 400, "SÍGUEME", int(56 * (1 + 0.05 * math.sin((t - s) * 6))), (255, 255, 255), TT_RED, k, pad_x=40, pad_y=20)
    pill(L, W / 2 + 190, 400, "GUÁRDALO", 44, INK, (236, 239, 245), prog(t, s + 1.5, 0.3))


SCENES = [
    ("hook", "s_promise", "in", 0.0, s_hook),
    ("lista", "s_prompt", "pan_r", T["primero"] - 0.15, s_lista),
    ("minimo", "s_wait", "out", T["paga"] - 0.15, s_minimo),
    ("bola", "s_snowball", "in", T["bola"] - 0.15, s_bola),
    ("bola2", "s_snowball", "pan_l", T["cuando"] - 0.15, s_bola2),
    ("aval", "s_avalanche", "in", T["aval"] - 0.15, s_aval),
    ("aval2", "s_avalanche", "pan_r", T["tardas"] - 0.15, s_aval2),
    ("elegir", "s_hook", "out", T["cual"] - 0.15, s_elegir),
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
        s.save(BASE / "videos" / "contact_deudas.png"); return 0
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
