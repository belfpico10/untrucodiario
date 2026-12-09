"""
Agente Analista — mide cada Reel publicado y extrae qué funciona.

Lee de Instagram (Graph API, inicio de sesión unificado) las métricas de cada publicación
que el Publisher registró en production.json, guarda un histórico en analytics.json y
escribe un reporte con ranking y patrones (reporte_analista.md) para el Estratega y el Guionista.

Métricas:
  - Siempre: me gusta, comentarios, seguidores de la cuenta.
  - Si el token tiene instagram_manage_insights: alcance, reproducciones (views),
    guardados, compartidos, tiempo medio de visualización. Se detecta solo.

Uso: python analyst_agent.py
Token: .tokens.json (local) o variable de entorno IG_ACCESS_TOKEN + IG_USER_ID.
"""
import json, os, sys, time
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = Path(__file__).resolve().parent
API = f"https://graph.facebook.com/{os.getenv('IG_API_VERSION', 'v21.0')}"
INSIGHTS = "reach,views,saved,shares,total_interactions,ig_reels_avg_watch_time"


def creds():
    t = {}
    try:
        t = json.loads((BASE / ".tokens.json").read_text())["instagram"]
    except Exception:
        pass
    tok = os.getenv("IG_ACCESS_TOKEN") or t.get("access_token")
    uid = os.getenv("IG_USER_ID") or t.get("user_id")
    if not (tok and uid):
        sys.exit("Falta IG_ACCESS_TOKEN / IG_USER_ID")
    return uid, tok


def get(path, tok, **params):
    params["access_token"] = tok
    r = requests.get(f"{API}/{path}", params=params, timeout=30)
    return r.json()


def insights(mid, tok):
    d = get(f"{mid}/insights", tok, metric=INSIGHTS)
    if "error" in d:
        return None  # sin permiso: seguimos con métricas básicas
    return {x["name"]: x["values"][0]["value"] for x in d.get("data", [])}


def main():
    uid, tok = creds()
    prod = json.loads((BASE / "production.json").read_text())
    acct = get(uid, tok, fields="followers_count,media_count")
    hist_p = BASE / "analytics.json"
    hist = json.loads(hist_p.read_text()) if hist_p.exists() else {"snapshots": []}
    now = datetime.now(timezone.utc)
    rows = []
    for v in prod["videos"]:
        ig = v.get("publish", {}).get("instagram", {})
        mid = ig.get("media_id")
        if not mid:
            continue
        m = get(mid, tok, fields="like_count,comments_count,timestamp,permalink")
        if "timestamp" not in m:  # publicación borrada o inaccesible
            print(f"analista: omito {mid} ({m.get('error', {}).get('message', 'sin datos')})")
            continue
        ins = insights(mid, tok)
        hours = (now - datetime.fromisoformat(m["timestamp"].replace("+0000", "+00:00"))).total_seconds() / 3600
        row = {"topic_id": v["topic_id"], "title": v.get("title"), "hours": round(hours, 1),
               "likes": m.get("like_count", 0), "comments": m.get("comments_count", 0),
               "duration_s": v.get("duration_s"), "hook": (v.get("caption") or "").split("\n")[0],
               "permalink": m.get("permalink"), **(ins or {})}
        rows.append(row)
    hist["snapshots"].append({"at": now.isoformat(timespec="seconds"),
                              "followers": acct.get("followers_count"), "videos": rows})
    hist_p.write_text(json.dumps(hist, ensure_ascii=False, indent=2))

    # puntaje: con insights prioriza guardados/compartidos/retención; sin ellos, interacción básica
    def score(r):
        if "reach" in r:
            reach = max(r["reach"], 1)
            return (r.get("saved", 0) * 3 + r.get("shares", 0) * 4 + r["comments"] * 2 + r["likes"]) / reach * 1000 \
                + r.get("ig_reels_avg_watch_time", 0) / 1000
        return r["likes"] + r["comments"] * 3
    rows.sort(key=score, reverse=True)
    has_ins = any("reach" in r for r in rows)
    lines = [f"# Reporte del Analista — {now:%Y-%m-%d %H:%M} UTC", "",
             f"Seguidores: {acct.get('followers_count')} · Videos medidos: {len(rows)} · "
             f"Estadísticas completas: {'sí' if has_ins else 'no (falta permiso instagram_manage_insights)'}", "",
             "| # | Video | Horas | Me gusta | Coment. | " + ("Alcance | Views | Guard. | Compart. | Ret. media (s) |" if has_ins else ""),
             "|---|---|---|---|---|" + ("---|---|---|---|---|" if has_ins else "")]
    for i, r in enumerate(rows, 1):
        extra = (f" {r.get('reach','')} | {r.get('views','')} | {r.get('saved','')} | {r.get('shares','')} | "
                 f"{round(r.get('ig_reels_avg_watch_time', 0) / 1000, 1)} |") if has_ins else ""
        lines.append(f"| {i} | {r['title']} | {r['hours']} | {r['likes']} | {r['comments']} |{extra}")
    lines += ["", "## Patrones para el Guionista",
              "- Con menos de 5 videos y pocas horas publicadas, los datos aún no son concluyentes." if len(rows) < 5 else
              f"- Mejor gancho hasta ahora: «{rows[0]['hook']}»"]
    (BASE / "reporte_analista.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
