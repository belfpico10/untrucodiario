"""Convierte un carrusel (8 láminas 1080x1350) en Reel 1080x1920 sin voz.
Uso: python carruseles/reel.py <slug> [segundos_por_lamina]"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import BASE, CREAM, MINT, INK, AMBER, f

slug = sys.argv[1]; SEC = float(sys.argv[2]) if len(sys.argv) > 2 else 3.2
FPS, W, H = 30, 1080, 1920
slides = [Image.open(BASE / "carruseles" / "out" / f"{slug}_{i}.png").convert("RGB") for i in range(1, 9)]
OUT = BASE / "carruseles" / "reels"; OUT.mkdir(exist_ok=True)
out = OUT / f"{slug}.mp4"
n = len(slides); total = n * SEC; TR = 0.35  # transición

def bg():
    im = Image.new("RGB", (W, H), (236, 241, 238)); d = ImageDraw.Draw(im)
    d.text((W // 2, 150), "@untrucodiario", font=f(40), fill=INK, anchor="mm")
    d.text((W // 2, H - 150), "Desliza el dedo: no. Solo mira 👀", font=f(30, False), fill=(105, 114, 132), anchor="mm") if False else None
    return im

BG = bg()
def frame(t):
    i = min(int(t // SEC), n - 1); lt = t - i * SEC
    k = 1.0 + 0.03 * (lt / SEC)  # zoom lento
    def place(img, alpha=1.0, dx=0):
        w, h = int(1080 * k * 0.94), int(1350 * k * 0.94)
        s = img.resize((w, h), Image.LANCZOS)
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), radius=40, fill=255)
        s.putalpha(m)
        x, y = (W - w) // 2 + dx, (H - h) // 2
        return s, (x, y)
    im = BG.copy()
    s, pos = place(slides[i]); im.paste(s, pos, s)
    if lt < TR and i > 0:  # deslizamiento desde la lámina anterior
        p = lt / TR; e = 1 - (1 - p) ** 3
        prev, ppos = place(slides[i - 1]); im = BG.copy()
        im.paste(prev, (ppos[0] - int(W * e), ppos[1]), prev); im.paste(s, (pos[0] + int(W * (1 - e)), pos[1]), s)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 12), fill=(230, 226, 215)); d.rectangle((0, 0, int(W * t / total), 12), fill=AMBER)
    return im

cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(out)]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for k_ in range(int(total * FPS)):
    p.stdin.write(frame(k_ / FPS).tobytes())
p.stdin.close(); p.wait(); print(out)
