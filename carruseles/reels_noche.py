"""Versión Reel de la cola nocturna con ganchos tipo 'antagonista + acción' (aprendido de @finanzasconandi).
Uso: python carruseles/reels_noche.py  -> genera láminas r_<slug>_N.png y reels/r_<slug>.mp4"""
import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa
import tanda3, serie7

T = 8
HOOKS = {  # slug: (fuente, color, cifra/palabra grande, título, subtítulo)
    "unidad": (tanda3.unidad, BLUE, "letra chica", "El precio que el súper pone en letra pequeña", "y que te dice cuál conviene", 110),
    "pomodoro": (tanda3.pomodoro, RED, "25:00", "Tu celular te roba la mañana", "25 minutos para recuperarla", 230),
    "decir_no": (tanda3.decir_no, (124, 77, 255), "NO", "Tu jefe no sabe que estás lleno", "díselo con estas 3 frases", 260),
    "aumento": (tanda3.aumento, BLUE, "3 datos", "Nadie te sube el sueldo por trabajar mucho", "lleva estos 3 datos", 200),
    "noche": (tanda3.noche, BLUE, "5 min", "Tu mañana la deciden los correos de otros", "si no haces esto la noche anterior", 230),
    "parkinson": (serie7.parkinson, RED, "1955", "Nunca terminas a tiempo y no es tu culpa", "es una ley de 1955", 230),
}

if __name__ == "__main__":
    for slug, (fn, color, big, title, sub, size) in HOOKS.items():
        sl = fn()
        sl[0] = cover_big("PRODUCTIVIDAD" if slug != "unidad" else "DINERO", color, big, title, sub, T, size, swipe=False)
        save(sl, f"r_{slug}")
        subprocess.run([sys.executable, str(BASE / "carruseles" / "reel.py"), f"r_{slug}"], check=True)
