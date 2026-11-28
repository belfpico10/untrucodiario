"""
Agente 1 — Scout (canal "IA Práctica")

Detecta temas de IA & productividad con tracción en Google Trends + Reddit en español,
los puntúa y escribe topics.json con el top N y un ángulo de video sugerido.

Puntuación (cada componente normalizado 0-1 entre los candidatos):
    tendencia 45%  — crecimiento últimos 7 días vs. las 3 semanas anteriores (Google Trends)
    volumen   30%  — interés medio relativo a un ancla común (Google Trends)
    reddit    15%  — engagement de posts recientes que mencionan el tema
    novedad   10%  — penaliza temas usados recientemente (historial local)

Si Google Trends o Reddit fallan, ese componente cae a valores estáticos de respaldo
y topics.json lo indica en "sources".

Uso:
    pip install -r requirements.txt
    python scout_agent.py                 # top 5 -> topics.json
    python scout_agent.py --top 8 --geo MX

Variables de entorno (opcionales):
    SCOUT_GEO              código de país para Trends (ej. MX, CO, EC). Vacío = mundial.
    REDDIT_CLIENT_ID       credenciales de app "script" en reddit.com/prefs/apps
    REDDIT_CLIENT_SECRET
    REDDIT_USER_AGENT      ej. "ia-practica-scout/1.0"
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
HISTORY_FILE = BASE_DIR / ".scout_history.json"

WEIGHTS = {"trend": 0.45, "volume": 0.30, "reddit": 0.15, "novelty": 0.10}

# Ancla incluida en cada lote de Trends para que los lotes sean comparables entre sí.
TRENDS_ANCHOR = "ChatGPT"

# Semillas: keyword de búsqueda + ángulo de video. `fallback` es la puntuación estática
# (tendencia, volumen, reddit) usada cuando las APIs no responden.
SEEDS: list[dict] = [
    {"keyword": "ChatGPT Excel", "angle": "Cómo usar ChatGPT para hacer fórmulas y limpiar datos en Excel en minutos", "fallback": (0.7, 0.8, 0.6)},
    {"keyword": "prompts ChatGPT", "angle": "La estructura de prompt que hace que ChatGPT deje de dar respuestas genéricas", "fallback": (0.6, 0.9, 0.7)},
    {"keyword": "Gemini", "angle": "3 cosas que Gemini hace mejor que ChatGPT para tu trabajo diario", "fallback": (0.8, 0.8, 0.5)},
    {"keyword": "Claude IA", "angle": "Cómo usar Claude para resumir documentos largos y contratos sin leerlos completos", "fallback": (0.7, 0.5, 0.5)},
    {"keyword": "Copilot", "angle": "Copilot en Word y Outlook: el flujo para responder correos en la mitad del tiempo", "fallback": (0.6, 0.7, 0.4)},
    {"keyword": "Perplexity", "angle": "Investigar un tema en 5 minutos con fuentes usando Perplexity", "fallback": (0.6, 0.5, 0.5)},
    {"keyword": "NotebookLM", "angle": "Convierte tus PDFs en un asistente que responde preguntas con NotebookLM", "fallback": (0.8, 0.4, 0.5)},
    {"keyword": "agentes de IA", "angle": "Qué es un agente de IA y una tarea de tu trabajo que ya puedes delegarle", "fallback": (0.9, 0.5, 0.6)},
    {"keyword": "automatizar tareas con IA", "angle": "Automatiza el reporte semanal que te quita una hora cada lunes", "fallback": (0.6, 0.6, 0.5)},
    {"keyword": "IA para presentaciones", "angle": "De documento a presentación lista en 10 minutos con IA", "fallback": (0.5, 0.6, 0.4)},
    {"keyword": "voz con IA", "angle": "Cómo crear locuciones profesionales con IA sin grabar tu voz", "fallback": (0.6, 0.5, 0.4)},
    {"keyword": "IA para reuniones", "angle": "Deja que la IA tome las actas de tus reuniones y te dé las tareas pendientes", "fallback": (0.5, 0.5, 0.4)},
]

# Subreddits en español donde buscar menciones. Ajusta a los que te den señal real.
REDDIT_SUBS = ["programacion", "devsarg", "chileIT", "mexico", "argentina", "colombia", "PERU", "ecuador", "es"]


@dataclass
class Candidate:
    keyword: str
    angle: str
    fallback: tuple[float, float, float]
    raw: dict = field(default_factory=dict)          # valores crudos por componente
    norm: dict = field(default_factory=dict)         # valores normalizados 0-1
    related_queries: list[str] = field(default_factory=list)
    reddit_examples: list[str] = field(default_factory=list)
    score: float = 0.0


def log(msg: str) -> None:
    print(f"[scout] {msg}", file=sys.stderr)


# --------------------------------------------------------------------------- Google Trends
def fetch_trends(cands: list[Candidate], geo: str) -> bool:
    """Rellena raw['trend'] y raw['volume']. Devuelve True si funcionó."""
    try:
        from pytrends.request import TrendReq
    except ImportError:
        log("pytrends no instalado; uso respaldo para Trends")
        return False

    try:
        py = TrendReq(hl="es-419", tz=300, timeout=(10, 25), retries=2, backoff_factor=0.5)
        others = [c for c in cands if c.keyword != TRENDS_ANCHOR]
        # Lotes de 4 + ancla (máximo de pytrends: 5 keywords por consulta)
        for i in range(0, len(others), 4):
            batch = others[i:i + 4]
            kws = [c.keyword for c in batch] + [TRENDS_ANCHOR]
            py.build_payload(kws, timeframe="today 1-m", geo=geo)
            df = py.interest_over_time()
            if df is None or df.empty:
                for c in batch:
                    c.raw["trend"], c.raw["volume"] = 0.0, 0.0
                continue
            anchor_mean = max(df[TRENDS_ANCHOR].mean(), 1e-6)
            for c in batch:
                s = df[c.keyword]
                recent, before = s.iloc[-7:].mean(), s.iloc[:-7].mean()
                c.raw["trend"] = (recent + 1) / (before + 1)       # >1 = crece
                c.raw["volume"] = s.mean() / anchor_mean           # relativo al ancla
            try:
                rq = py.related_queries()
                for c in batch:
                    rising = (rq.get(c.keyword) or {}).get("rising")
                    if rising is not None and not rising.empty:
                        c.related_queries = rising["query"].head(5).tolist()
            except Exception:
                pass  # related_queries es opcional y falla seguido
            time.sleep(1.5)  # evita el 429 de Google
        return True
    except Exception as e:
        log(f"Google Trends no disponible ({type(e).__name__}: {e}); uso respaldo")
        return False


# --------------------------------------------------------------------------- Reddit
def fetch_reddit(cands: list[Candidate]) -> bool:
    """Rellena raw['reddit']. Devuelve True si funcionó."""
    cid, secret = os.getenv("REDDIT_CLIENT_ID"), os.getenv("REDDIT_CLIENT_SECRET")
    if not (cid and secret):
        log("REDDIT_CLIENT_ID/SECRET no definidos; uso respaldo para Reddit")
        return False
    try:
        import praw
    except ImportError:
        log("praw no instalado; uso respaldo para Reddit")
        return False

    try:
        reddit = praw.Reddit(
            client_id=cid,
            client_secret=secret,
            user_agent=os.getenv("REDDIT_USER_AGENT", "ia-practica-scout/1.0"),
            check_for_async=False,
        )
        multi = reddit.subreddit("+".join(REDDIT_SUBS))
        for c in cands:
            total, examples = 0.0, []
            for post in multi.search(f'"{c.keyword}"', sort="new", time_filter="week", limit=25):
                total += math.log1p(max(post.score, 0) + post.num_comments)
                if len(examples) < 3:
                    examples.append(post.title)
            c.raw["reddit"] = total
            c.reddit_examples = examples
        return True
    except Exception as e:
        log(f"Reddit no disponible ({type(e).__name__}: {e}); uso respaldo")
        return False


# --------------------------------------------------------------------------- Novedad
def load_history() -> dict[str, str]:
    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def novelty(keyword: str, history: dict[str, str]) -> float:
    """1.0 si nunca se usó; sube linealmente hasta 1.0 a los 30 días del último uso."""
    last = history.get(keyword)
    if not last:
        return 1.0
    days = (datetime.now(timezone.utc) - datetime.fromisoformat(last)).days
    return min(max(days / 30, 0.0), 1.0)


# --------------------------------------------------------------------------- Puntuación
def normalize(values: list[float]) -> list[float]:
    lo, hi = min(values), max(values)
    if hi - lo < 1e-9:
        return [0.5] * len(values)
    return [(v - lo) / (hi - lo) for v in values]


def score(cands: list[Candidate], trends_ok: bool, reddit_ok: bool, history: dict) -> None:
    for comp, idx, ok in (("trend", 0, trends_ok), ("volume", 1, trends_ok), ("reddit", 2, reddit_ok)):
        if ok:
            normed = normalize([c.raw.get(comp, 0.0) for c in cands])
        else:
            normed = [c.fallback[idx] for c in cands]
        for c, v in zip(cands, normed):
            c.norm[comp] = round(v, 3)
    for c in cands:
        c.norm["novelty"] = round(novelty(c.keyword, history), 3)
        c.score = round(sum(WEIGHTS[k] * c.norm[k] for k in WEIGHTS), 3)


# --------------------------------------------------------------------------- Main
def main() -> int:
    ap = argparse.ArgumentParser(description="Scout: detecta temas trending para IA Práctica")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--geo", default=os.getenv("SCOUT_GEO", ""))
    ap.add_argument("--out", type=Path, default=BASE_DIR / "topics.json")
    ap.add_argument("--no-history", action="store_true", help="no marcar los temas elegidos como usados")
    args = ap.parse_args()

    cands = [Candidate(s["keyword"], s["angle"], s["fallback"]) for s in SEEDS]
    trends_ok = fetch_trends(cands, args.geo)
    reddit_ok = fetch_reddit(cands)
    history = load_history()
    score(cands, trends_ok, reddit_ok, history)

    top = sorted(cands, key=lambda c: c.score, reverse=True)[: args.top]
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    out = {
        "generated_at": now,
        "geo": args.geo or "worldwide",
        "sources": {"google_trends": "live" if trends_ok else "fallback",
                    "reddit": "live" if reddit_ok else "fallback"},
        "weights": WEIGHTS,
        "topics": [
            {
                "id": f"t{i + 1}-{c.keyword.lower().replace(' ', '-')}",
                "rank": i + 1,
                "keyword": c.keyword,
                "angle": c.angle,
                "score": c.score,
                "score_breakdown": c.norm,
                "related_queries": c.related_queries,
                "reddit_examples": c.reddit_examples,
            }
            for i, c in enumerate(top)
        ],
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    if not args.no_history:
        for c in top:
            history[c.keyword] = now
        HISTORY_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")

    log(f"{len(top)} temas -> {args.out} (trends={out['sources']['google_trends']}, reddit={out['sources']['reddit']})")
    for t in out["topics"]:
        log(f"  #{t['rank']} {t['score']:.3f}  {t['keyword']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
