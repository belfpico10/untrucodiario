"""Genera un video completo desde videos/specs/<slug>.json:
   guion -> voz Google Chirp 3 HD (Orus) -> tiempos por palabra (Speech-to-Text, alineados al guion) -> render.
Uso: python videos/make_video.py <slug> [--stills] [--no-voice]
Spec: {"script": "...", "scenes": [{"name","img","motion","start": ["palabra", n] | 0,
        "card_y": 470, "els": [{"k": "text|pop|pill", "txt", "y", "size", "color", "at": ["palabra", n] | "+1.2", "bg": color(pill)}]}]}
Colores: INK MUTED BLUE GREEN RED AMBER WHITE.
"""
import argparse, base64, difflib, json, math, re, subprocess, sys
from pathlib import Path
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_light as K

BASE = K.BASE
VOICE = "es-US-Chirp3-HD-Orus"
COL = {"INK": K.INK, "MUTED": K.MUTED, "BLUE": K.BLUE, "GREEN": K.GREEN, "RED": K.RED, "AMBER": K.AMBER, "WHITE": (255, 255, 255), "TT_RED": K.TT_RED}
W, H, FPS = K.W, K.H, K.FPS
norm = lambda s: re.sub(r"[^\wáéíóúñü]", "", s.lower())


def voice(slug, script):
    mp3 = BASE / "audio" / f"{slug}.mp3"
    r = requests.post("https://texttospeech.googleapis.com/v1/text:synthesize", timeout=120, json={
        "input": {"text": script}, "voice": {"languageCode": "es-US", "name": VOICE}, "audioConfig": {"audioEncoding": "MP3"}}).json()
    if "audioContent" not in r: sys.exit(f"TTS: {r}")
    mp3.write_bytes(base64.b64decode(r["audioContent"]))
    r = requests.post("https://speech.googleapis.com/v1p1beta1/speech:recognize", timeout=180, json={
        "config": {"encoding": "MP3", "sampleRateHertz": 24000, "languageCode": "es-US", "enableWordTimeOffsets": True,
                   "enableAutomaticPunctuation": True}, "audio": {"content": base64.b64encode(mp3.read_bytes()).decode()}}).json()
    if "results" not in r: sys.exit(f"STT: {r}")
    tw = [x for res in r["results"] for x in res["alternatives"][0]["words"]]
    f = lambda s: float(s.rstrip("s"))
    sw = script.split()
    sm = difflib.SequenceMatcher(a=[norm(x) for x in sw], b=[norm(x["word"]) for x in tw], autojunk=False)
    times = [None] * len(sw)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): times[a + k] = (f(tw[b + k]["startTime"]), f(tw[b + k]["endTime"]))
    end_all = f(tw[-1]["endTime"])
    for i in range(len(sw)):
        if times[i] is None:
            j = i
            while j < len(sw) and times[j] is None: j += 1
            s0 = times[i - 1][1] if i else 0.0; e1 = times[j][0] if j < len(sw) else end_all
            for m in range(j - i): times[i + m] = (s0 + (e1 - s0) * m / (j - i), s0 + (e1 - s0) * (m + 1) / (j - i))
    words = [{"text": w, "start": round(a, 2), "end": round(b, 2), "type": "word"} for w, (a, b) in zip(sw, times)]
    (BASE / "audio" / f"{slug}.words.json").write_text(json.dumps({"words": words}, ensure_ascii=False, indent=1))
    print(f"voz ok · coincidencia {sm.ratio():.2f}")


ap = argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("--stills", action="store_true"); ap.add_argument("--no-voice", action="store_true"); ap.add_argument("--anim", action="store_true")
args = ap.parse_args()
SPEC = json.loads((BASE / "videos" / "specs" / f"{args.slug}.json").read_text())
if not args.no_voice:
    voice(args.slug, SPEC["script"])
AUDIO = BASE / "audio" / f"{args.slug}.mp3"
WORDS = json.loads((BASE / "audio" / f"{args.slug}.words.json").read_text())["words"]
OUT = BASE / "videos" / f"{args.slug}{'_anim' if args.anim else ''}.mp4"
text, pop, pill, panel, prog = K.text, K.pop, K.pill, K.panel, K.prog
SAFE_X = K.SAFE_X
INK, MUTED, BLUE, GREEN, RED, AMBER, TT_RED = K.INK, K.MUTED, K.BLUE, K.GREEN, K.RED, K.AMBER, K.TT_RED


def at(spec, scene_start=0.0, after=None):
    """Palabra buscada a partir de 'after' (por defecto, el inicio de la escena): evita tomar una aparición anterior."""
    if isinstance(spec, (int, float)): return float(spec)
    if isinstance(spec, str) and spec.startswith("+"): return scene_start + float(spec[1:])
    word, n = (spec[0], spec[1] if len(spec) > 1 else 0)
    lim = (scene_start - 0.3) if after is None else after
    hits = [w["start"] for w in WORDS if norm(w["text"]) == norm(word) and w["start"] >= lim]
    if not hits: sys.exit(f"palabra no encontrada: {word}")
    return hits[min(n, len(hits) - 1)]


SCENES = []
prev = 0.0
for sc in SPEC["scenes"]:
    if sc.get("start", 0) == 0:
        st = 0.0
    else:
        spec = sc["start"]
        st = at([spec[0], 0], after=prev + 0.05) if len(spec) == 1 or spec[1] >= 0 else at(spec, after=0)
    SCENES.append((sc, st)); prev = st
DURATION = WORDS[-1]["end"] + 0.9


MAX_W = {"pill": 760, "text": 820, "pop": 800}  # ancho máximo para que nada se salga de la tarjeta (960 px, con rebote)


def fit(e):
    """Reduce el tamaño de letra si el texto no cabe en la tarjeta."""
    size = e["size"]
    while K.font(size).getlength(e["txt"]) + (60 if e["k"] == "pill" else 0) > MAX_W[e["k"]] and size > 24:
        size -= 2
    return size


def draw(sc, st, end=None):
    """end: inicio de la escena siguiente. Ningún texto aparece a menos de 1,2 s del cambio (si no, no se alcanza a leer)."""
    lim = (end - 1.2) if end else 1e9
    els = [(dict(e, size=fit(e)), max(st, min(at(e.get("at", "+0"), st), lim))) for e in sc.get("els", [])]
    def fn(b, L, t):
        panel(b, sc.get("card_y", 470), prog(t, st - 0.15 if st else 0, 0.3))
        for e, ta in els:
            c = COL[e.get("color", "INK")]
            if e["k"] == "text": text(L, e["txt"], e["y"], e["size"], c, prog(t, ta))
            elif e["k"] == "pop": pop(L, e["txt"], e["y"], e["size"], c, prog(t, ta, 0.3))
            elif e["k"] == "pill":
                size = e["size"]
                if e.get("pulse"): size = int(size * (1 + 0.05 * math.sin((t - ta) * 6)))
                pill(L, e.get("x", W / 2), e["y"], e["txt"], size, c, COL[e.get("bg", "AMBER")], prog(t, ta, 0.3))
    return fn


TABLE = []
for i, (sc, st) in enumerate(SCENES):
    name = f"{args.slug}_{i}"
    K.SCENE_IMG[name] = sc["img"]; K.MOTION[name] = sc.get("motion", "in"); K.YOFF[name] = sc.get("yoff", 0.0 if sc["img"] in ("s_cta", "s_promise") else 0.2)
    TABLE.append((name, sc["img"], sc.get("motion", "in"), max(0.0, st - 0.15) if i else 0.0, draw(sc, st, SCENES[i + 1][1] if i + 1 < len(SCENES) else None)))
SCENES = TABLE
ANIM_KIND = [sc.get("anim", sc["name"]) for sc, _ in [(s_, 0) for s_ in SPEC["scenes"]]]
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
    if args.anim:
        import anim_bg
        base = anim_bg.background(ANIM_KIND[idx], t, a, b_end)
    else:
        base = K.scene_bg(name, t, a, b_end)
    L = K.Layer()
    fn(base, L, t)
    subtitles(L, t)
    L.d.rectangle((0, 0, W, 10), fill=(230, 226, 215, 255))
    L.d.rectangle((0, 0, W * K.clamp(t / DURATION), 10), fill=AMBER + (255,))
    base.alpha_composite(L.img)
    return base.convert("RGB")


def main():
    if args.stills:
        from PIL import Image
        ends = [SCENES[i + 1][3] - 0.25 for i in range(len(SCENES) - 1)] + [DURATION - 0.3]
        ims = [frame(e).resize((216, 384)) for e in ends]  # final de cada escena: todos los textos visibles
        s = Image.new("RGB", (6 * 216, 2 * 384))
        for i, im in enumerate(ims):
            s.paste(im, ((i % 6) * 216, (i // 6) * 384))
        s.save(BASE / "videos" / f"contact_{args.slug}{'_anim' if args.anim else ''}.png"); return 0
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
