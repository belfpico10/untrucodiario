"""
Agente 2 — Guionista (canal "IA Práctica")

Lee topics.json (Scout), genera un guion de 60-90 s por tema con Claude y escribe
scripts.json listo para el Productor (ElevenLabs + CapCut).

Estructura fija por guion:
    gancho    ~3 s   pregunta o dato impactante
    problema  ~15 s
    solución  ~40 s  3-5 pasos concretos
    CTA       ~10 s  afiliado (link en bio)

La duración se estima por conteo de palabras (WORDS_PER_SECOND, ajustable con la
velocidad real de tu voz en ElevenLabs). Si un guion sale fuera de 60-90 s se pide
una corrección al modelo (máx. MAX_REVISIONS veces); si sigue fuera, se guarda con warning.

Uso:
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=...
    python guionista_agent.py                  # todos los temas de topics.json
    python guionista_agent.py --limit 2        # solo los 2 primeros

Variables de entorno (opcionales):
    GUIONISTA_MODEL   modelo de Claude (default: claude-opus-5-5)
    GUIONISTA_WPS     palabras por segundo de la locución (default: 2.5)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

import anthropic
from pydantic import BaseModel, Field, create_model

BASE_DIR = Path(__file__).resolve().parent

MODEL = os.getenv("GUIONISTA_MODEL", "claude-opus-5-5")
WORDS_PER_SECOND = float(os.getenv("GUIONISTA_WPS", "2.5"))  # estimación; calibra con tu voz
MIN_SECONDS, MAX_SECONDS = 60, 90
MAX_REVISIONS = 1

# Presupuesto de palabras por sección derivado de los segundos objetivo.
TARGET_SECONDS = {"hook": 3, "problem": 15, "solution": 40, "cta": 10}


# --------------------------------------------------------------------------- Esquema
class Segment(BaseModel):
    voiceover: str = Field(description="Texto exacto que leerá la voz IA. Sin emojis, sin hashtags, sin acotaciones.")
    on_screen_text: str = Field(description="Texto corto en pantalla (máx. 7 palabras).")
    visual: str = Field(description="Qué mostrar en CapCut: captura de pantalla, B-roll o animación concreta.")


def build_script_model(affiliate_ids: list[str]) -> type[BaseModel]:
    """Modelo Pydantic con affiliate_id restringido a los afiliados activos."""
    return create_model(
        "Script",
        title=(str, Field(description="Título interno del video, máx. 60 caracteres.")),
        hook=(Segment, ...),
        problem=(Segment, ...),
        solution_steps=(list[Segment], Field(description="Entre 3 y 5 pasos concretos, en orden.")),
        cta=(Segment, ...),
        affiliate_id=(Literal[tuple(affiliate_ids)], ...),
        caption=(str, Field(description="Caption de TikTok, máx. 150 caracteres, sin hashtags.")),
        hashtags=(list[str], Field(description="4-6 hashtags sin '#', mezcla de amplios y de nicho en español.")),
        claims_to_verify=(list[str], Field(description="Toda afirmación factual (cifras, precios, funciones de una herramienta, fechas) que un humano deba verificar antes de publicar. Lista vacía si no hay.")),
    )


SYSTEM_PROMPT = f"""Eres el guionista del canal de TikTok "IA Práctica": videos faceless de 60-90 segundos sobre IA y productividad para profesionales de Latinoamérica (oficina, ventas, finanzas, RR. HH., emprendedores). Los guiones los lee una voz IA de ElevenLabs y se montan en CapCut.

Tono: como un colega que te explica algo útil en el pasillo. Directo, español latinoamericano neutro, tuteo. Frases cortas que suenen naturales dichas en voz alta. Nada de relleno ni frases de presentación ("hola a todos", "en el video de hoy", "en el mundo actual", "la IA está revolucionando").

Estructura obligatoria (la duración se calcula a {WORDS_PER_SECOND} palabras por segundo):
- hook (~{TARGET_SECONDS['hook']} s, máx. {round(TARGET_SECONDS['hook'] * WORDS_PER_SECOND) + 3} palabras): una pregunta o dato que frene el scroll y prometa un beneficio concreto.
- problem (~{TARGET_SECONDS['problem']} s, ~{round(TARGET_SECONDS['problem'] * WORDS_PER_SECOND)} palabras): el dolor específico del profesional, con una situación reconocible.
- solution_steps (~{TARGET_SECONDS['solution']} s en total, ~{round(TARGET_SECONDS['solution'] * WORDS_PER_SECOND)} palabras repartidas en 3-5 pasos): pasos que se puedan seguir hoy, con el nombre exacto de la herramienta, dónde hacer clic o qué prompt escribir. Si das un prompt, escríbelo literal.
- cta (~{TARGET_SECONDS['cta']} s, ~{round(TARGET_SECONDS['cta'] * WORDS_PER_SECOND)} palabras): menciona la herramienta afiliada elegida y su beneficio, y di que el link está en el perfil. TikTok no permite links en el caption, así que nunca digas "link abajo" ni "en la descripción".

Total: entre {MIN_SECONDS} y {MAX_SECONDS} segundos, es decir entre {round(MIN_SECONDS * WORDS_PER_SECOND)} y {round(MAX_SECONDS * WORDS_PER_SECOND)} palabras sumando todos los voiceover.

Afiliado: elige el affiliate_id que encaje de forma honesta con el tema. Si ninguno encaja, usa "none" y el CTA invita a seguir la cuenta. No fuerces una herramienta que no resuelve el problema del video: la confianza de la audiencia vale más que una comisión.

Veracidad: no inventes estadísticas, precios, porcentajes ni funciones de herramientas. Si no estás seguro de una cifra, usa una pregunta como gancho en lugar de un dato. Registra en claims_to_verify cada afirmación factual del guion.

Escritura para voz: escribe los números como se dicen ("tres pasos", "diez minutos"), sin siglas raras sin explicar, sin paréntesis, sin listas con viñetas, sin emojis."""


# --------------------------------------------------------------------------- Utilidades
def log(msg: str) -> None:
    print(f"[guionista] {msg}", file=sys.stderr)


def words(text: str) -> int:
    return len(re.findall(r"\w+", text))


def seconds(text: str) -> float:
    return round(words(text) / WORDS_PER_SECOND, 1)


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"No existe {path}. Corre primero el agente anterior.")
    except json.JSONDecodeError as e:
        sys.exit(f"{path} no es JSON válido: {e}")


def topic_prompt(topic: dict, affiliates: list[dict]) -> str:
    aff_lines = "\n".join(f'- id="{a["id"]}" · {a["name"]} · encaja con: {a["fits"]} · beneficio: {a["benefit"]}' for a in affiliates)
    context = []
    if topic.get("related_queries"):
        context.append("Búsquedas en alza relacionadas: " + ", ".join(topic["related_queries"]))
    if topic.get("reddit_examples"):
        context.append("Lo que la gente pregunta en Reddit: " + " | ".join(topic["reddit_examples"]))
    context_block = ("\n" + "\n".join(context)) if context else ""
    return (
        f"Tema: {topic['keyword']}\n"
        f"Ángulo sugerido por el Scout: {topic.get('angle', '(sin ángulo; propón uno)')}"
        f"{context_block}\n\n"
        f"Afiliados disponibles:\n{aff_lines}\n\n"
        "Escribe el guion."
    )


# --------------------------------------------------------------------------- Generación
def call_claude(client: anthropic.Anthropic, ScriptModel: type[BaseModel], messages: list[dict]):
    response = client.beta.messages.parse(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        messages=messages,
        output_format=ScriptModel,
        output_config={"effort": "medium"},
        # Si el modelo declina por política, el servidor reintenta con su fallback por defecto.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        cat = response.stop_details.category if response.stop_details else None
        raise RuntimeError(f"el modelo declinó el tema (categoría: {cat})")
    if response.stop_reason == "max_tokens":
        raise RuntimeError("respuesta truncada por max_tokens")
    if response.parsed_output is None:
        raise RuntimeError("no se pudo parsear la salida estructurada")
    return response.parsed_output


def measure(script) -> dict:
    sections = {
        "hook": script.hook.voiceover,
        "problem": script.problem.voiceover,
        "solution": " ".join(s.voiceover for s in script.solution_steps),
        "cta": script.cta.voiceover,
    }
    per_section = {k: seconds(v) for k, v in sections.items()}
    total_words = sum(words(v) for v in sections.values())
    return {"per_section_seconds": per_section,
            "total_words": total_words,
            "total_seconds": round(total_words / WORDS_PER_SECOND, 1)}


def problems_with(script, m: dict) -> list[str]:
    issues = []
    if not (MIN_SECONDS <= m["total_seconds"] <= MAX_SECONDS):
        issues.append(f"duración estimada {m['total_seconds']} s ({m['total_words']} palabras); "
                      f"debe estar entre {MIN_SECONDS} y {MAX_SECONDS} s "
                      f"({round(MIN_SECONDS * WORDS_PER_SECOND)}-{round(MAX_SECONDS * WORDS_PER_SECOND)} palabras)")
    if m["per_section_seconds"]["hook"] > TARGET_SECONDS["hook"] + 1.5:
        issues.append(f"el gancho dura {m['per_section_seconds']['hook']} s; acórtalo a ~{TARGET_SECONDS['hook']} s")
    if not (3 <= len(script.solution_steps) <= 5):
        issues.append(f"hay {len(script.solution_steps)} pasos de solución; deben ser entre 3 y 5")
    return issues


def generate_script(client, ScriptModel, topic: dict, affiliates: list[dict]) -> tuple[object, dict, list[str]]:
    messages = [{"role": "user", "content": topic_prompt(topic, affiliates)}]
    script = call_claude(client, ScriptModel, messages)
    m = measure(script)
    issues = problems_with(script, m)

    for attempt in range(MAX_REVISIONS):
        if not issues:
            break
        log(f"  revisión {attempt + 1}: " + "; ".join(issues))
        messages += [
            {"role": "assistant", "content": script.model_dump_json()},
            {"role": "user", "content": "Corrige el guion manteniendo tema, tono y estructura:\n- " + "\n- ".join(issues)},
        ]
        script = call_claude(client, ScriptModel, messages)
        m = measure(script)
        issues = problems_with(script, m)

    return script, m, issues


def to_output(topic: dict, script, m: dict, issues: list[str], aff_by_id: dict) -> dict:
    aff = aff_by_id[script.affiliate_id]
    segments = []
    t = 0.0
    ordered = [("hook", script.hook), ("problem", script.problem)]
    ordered += [(f"step_{i + 1}", s) for i, s in enumerate(script.solution_steps)]
    ordered += [("cta", script.cta)]
    for name, seg in ordered:
        dur = seconds(seg.voiceover)
        segments.append({"section": name, "start_s": round(t, 1), "end_s": round(t + dur, 1),
                         **seg.model_dump()})
        t += dur

    return {
        "topic_id": topic.get("id"),
        "keyword": topic.get("keyword"),
        "title": script.title,
        # Texto continuo para ElevenLabs (una sola llamada por video).
        "voiceover_text": "\n\n".join(s["voiceover"] for s in segments),
        "segments": segments,
        "estimated_duration_s": m["total_seconds"],
        "word_count": m["total_words"],
        "affiliate": {"id": aff["id"], "name": aff["name"], "link": aff.get("link", "")},
        "caption": script.caption,
        "hashtags": [h.lstrip("#") for h in script.hashtags],
        "claims_to_verify": script.claims_to_verify,
        "warnings": issues,
        "status": "needs_review",   # el Productor puede filtrar por esto
    }


# --------------------------------------------------------------------------- Main
def main() -> int:
    ap = argparse.ArgumentParser(description="Guionista: topics.json -> scripts.json")
    ap.add_argument("--topics", type=Path, default=BASE_DIR / "topics.json")
    ap.add_argument("--affiliates", type=Path, default=BASE_DIR / "affiliates.json")
    ap.add_argument("--out", type=Path, default=BASE_DIR / "scripts.json")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    topics = load_json(args.topics).get("topics", [])[: args.limit]
    if not topics:
        sys.exit("topics.json no tiene temas.")
    affiliates = [a for a in load_json(args.affiliates).get("affiliates", []) if a.get("active")]
    if not affiliates:
        sys.exit("affiliates.json no tiene afiliados activos (incluye al menos 'none').")
    aff_by_id = {a["id"]: a for a in affiliates}
    ScriptModel = build_script_model(list(aff_by_id))

    client = anthropic.Anthropic()
    results, failed = [], []
    for topic in topics:
        log(f"tema: {topic.get('keyword')}")
        try:
            script, m, issues = generate_script(client, ScriptModel, topic, affiliates)
        except anthropic.AuthenticationError:
            sys.exit("ANTHROPIC_API_KEY inválida o no definida.")
        except (anthropic.RateLimitError, anthropic.APIStatusError, anthropic.APIConnectionError, RuntimeError) as e:
            log(f"  ERROR: {type(e).__name__}: {e}")
            failed.append({"topic_id": topic.get("id"), "error": str(e)})
            continue
        out = to_output(topic, script, m, issues, aff_by_id)
        if not out["affiliate"]["link"] and out["affiliate"]["id"] != "none":
            out["warnings"].append(f"afiliado '{out['affiliate']['id']}' sin link en affiliates.json")
        results.append(out)
        log(f"  ok: {m['total_seconds']} s, {len(script.solution_steps)} pasos, afiliado={script.affiliate_id}"
            + (f", warnings={len(out['warnings'])}" if out["warnings"] else ""))

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": MODEL,
        "words_per_second": WORDS_PER_SECOND,
        "source_topics": str(args.topics.name),
        "scripts": results,
        "failed": failed,
    }
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"{len(results)} guiones -> {args.out}" + (f" ({len(failed)} fallidos)" if failed else ""))
    return 0 if results else 1


if __name__ == "__main__":
    sys.exit(main())
