"""
Agente 3 — Productor (canal "IA Práctica")

Lee scripts.json (Guionista), genera la locución de cada guion aprobado con ElevenLabs
y deja todo listo para montar en CapCut:

    audio/<topic_id>.mp3          locución completa
    audio/<topic_id>.srt          subtítulos en bloques cortos (estilo TikTok)
    audio/<topic_id>_edicion.md   guía de edición: timeline real con texto en pantalla y visuales
    production.json               manifiesto para el Publisher (duraciones reales, rutas, estado)

Los tiempos salen del alineamiento por carácter que devuelve ElevenLabs, no de estimaciones.

Solo procesa guiones con "status": "approved" en scripts.json (cámbialo a mano tras revisar
claims_to_verify). --all ignora esa revisión.

Uso:
    pip install -r requirements.txt
    export ELEVENLABS_API_KEY=...
    python productor_agent.py --dry-run     # muestra caracteres a gastar, no llama a la API
    python productor_agent.py
    python productor_agent.py --list-voices # voces en español de tu cuenta

Variables de entorno (opcionales):
    ELEVENLABS_VOICE_ID   default: VYjFFa8AIvjGA1ButDDo (Chrys Vasquez, español latino)
    ELEVENLABS_MODEL_ID   default: eleven_multilingual_v2
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
AUDIO_DIR = BASE_DIR / "audio"

VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "VYjFFa8AIvjGA1ButDDo")
MODEL_ID = os.getenv("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")
OUTPUT_FORMAT = "mp3_44100_128"
SEGMENT_JOINER = "\n\n"           # debe coincidir con cómo el Guionista arma voiceover_text
SUB_MAX_WORDS, SUB_MAX_SECONDS = 4, 1.6
MIN_SECONDS, MAX_SECONDS = 60, 90


def log(msg: str) -> None:
    print(f"[productor] {msg}", file=sys.stderr)


def client():
    key = os.getenv("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("Define ELEVENLABS_API_KEY.")
    from elevenlabs.client import ElevenLabs
    return ElevenLabs(api_key=key)


# --------------------------------------------------------------------------- Alineamiento
def segment_spans(script: dict) -> list[tuple[int, int]]:
    """Offsets [inicio, fin) de cada segmento dentro de voiceover_text."""
    spans, pos = [], 0
    for seg in script["segments"]:
        start = pos
        end = start + len(seg["voiceover"])
        spans.append((start, end))
        pos = end + len(SEGMENT_JOINER)
    return spans


def char_times(alignment, text: str) -> tuple[list[float], list[float]] | None:
    """Tiempos por carácter, solo si el alineamiento corresponde 1:1 al texto enviado."""
    if alignment is None or "".join(alignment.characters) != text:
        return None
    return alignment.character_start_times_seconds, alignment.character_end_times_seconds


def timed_segments(script: dict, starts, ends) -> list[dict]:
    out = []
    for seg, (a, b) in zip(script["segments"], segment_spans(script)):
        # recorta espacios para no tomar silencios de borde
        while a < b and script["voiceover_text"][a].isspace():
            a += 1
        while b > a and script["voiceover_text"][b - 1].isspace():
            b -= 1
        out.append({**seg, "start_s": round(starts[a], 2), "end_s": round(ends[b - 1], 2)})
    return out


def subtitle_blocks(text: str, starts, ends) -> list[tuple[float, float, str]]:
    """Bloques de hasta SUB_MAX_WORDS palabras; corta también en puntuación y entre segmentos."""
    words = [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", text)]
    blocks, cur = [], []
    for i, (a, b, w) in enumerate(words):
        cur.append((a, b, w))
        nxt = words[i + 1] if i + 1 < len(words) else None
        too_long = len(cur) >= SUB_MAX_WORDS or ends[b - 1] - starts[cur[0][0]] >= SUB_MAX_SECONDS
        boundary = w[-1] in ".?!:;," or (nxt and SEGMENT_JOINER in text[b:nxt[0]])
        if too_long or boundary or nxt is None:
            blocks.append((starts[cur[0][0]], ends[cur[-1][1] - 1], " ".join(x[2] for x in cur)))
            cur = []
    return blocks


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def write_srt(path: Path, blocks) -> None:
    lines = []
    for i, (a, b, txt) in enumerate(blocks, 1):
        lines += [str(i), f"{srt_time(a)} --> {srt_time(b)}", txt.strip(".,;:").upper(), ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def write_edit_guide(path: Path, script: dict, segments: list[dict], duration: float, mp3: Path, srt: Path) -> None:
    rows = "\n".join(
        f"| {s['start_s']:.1f}–{s['end_s']:.1f} s | {s['section']} | {s['on_screen_text']} | {s['visual']} |"
        for s in segments
    )
    aff = script["affiliate"]
    md = f"""# {script['title']}

Duración real: **{duration:.1f} s** · Audio: `{mp3.name}` · Subtítulos: `{srt.name}`

## Configuración CapCut
- Proyecto 9:16, 1080×1920, 30 fps.
- Pista 1: `{mp3.name}`. Arranca en 0.0 s, sin recortar el inicio.
- Subtítulos: importa `{srt.name}` o usa los subtítulos automáticos y corrígelos contra el guion.
- Música de fondo baja (≈ -20 dB bajo la voz) y solo de la biblioteca con licencia de CapCut/TikTok.
- Cambio de plano cada 2-3 s como máximo; en el gancho, movimiento desde el primer frame.

## Timeline
| Tiempo | Sección | Texto en pantalla | Visual |
|---|---|---|---|
{rows}

## CTA
Afiliado: **{aff['name']}** · link para la bio: {aff['link'] or '⚠️ sin link en affiliates.json'}

## Antes de publicar, verifica
{chr(10).join('- ' + c for c in script.get('claims_to_verify', [])) or '- (sin afirmaciones marcadas)'}
"""
    path.write_text(md, encoding="utf-8")


# --------------------------------------------------------------------------- Main
def list_voices() -> int:
    res = client().voices.search(search="", page_size=100)
    for v in res.voices:
        labels = v.labels or {}
        if labels.get("language", "es") == "es" or "spanish" in (v.name or "").lower():
            print(f"{v.voice_id}  {v.name}  {labels}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Productor: scripts.json -> audio + guía CapCut")
    ap.add_argument("--scripts", type=Path, default=BASE_DIR / "scripts.json")
    ap.add_argument("--out", type=Path, default=BASE_DIR / "production.json")
    ap.add_argument("--all", action="store_true", help="procesar también guiones no aprobados")
    ap.add_argument("--force", action="store_true", help="regenerar aunque el mp3 ya exista (gasta créditos)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list-voices", action="store_true")
    args = ap.parse_args()

    if args.list_voices:
        return list_voices()

    try:
        data = json.loads(args.scripts.read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"No existe {args.scripts}. Corre primero guionista_agent.py.")
    scripts = data.get("scripts", [])
    todo = [s for s in scripts if args.all or s.get("status") == "approved"]
    skipped = len(scripts) - len(todo)
    if skipped:
        log(f"{skipped} guion(es) sin aprobar se omiten. Revisa claims_to_verify y pon "
            f'"status": "approved" en scripts.json, o usa --all.')
    if not todo:
        return 1

    AUDIO_DIR.mkdir(exist_ok=True)
    pending = [s for s in todo if args.force or not (AUDIO_DIR / f"{s['topic_id']}.mp3").exists()]
    chars = sum(len(s["voiceover_text"]) for s in pending)
    log(f"{len(pending)} locución(es) a generar, {chars} caracteres · voz={VOICE_ID} modelo={MODEL_ID}")
    if args.dry_run:
        return 0

    el = client() if pending else None
    manifest = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "voice_id": VOICE_ID, "model_id": MODEL_ID, "videos": []}
    from elevenlabs.core.api_error import ApiError

    for s in todo:
        vid = s["topic_id"]
        mp3, srt = AUDIO_DIR / f"{vid}.mp3", AUDIO_DIR / f"{vid}.srt"
        guide, align_file = AUDIO_DIR / f"{vid}_edicion.md", AUDIO_DIR / f"{vid}.alignment.json"

        if s in pending:
            log(f"generando {vid} ({len(s['voiceover_text'])} caracteres)")
            try:
                res = el.text_to_speech.convert_with_timestamps(
                    VOICE_ID, text=s["voiceover_text"], model_id=MODEL_ID, output_format=OUTPUT_FORMAT,
                )
            except ApiError as e:
                log(f"  ERROR ElevenLabs {e.status_code}: {e.body}")
                if e.status_code in (401, 403):
                    sys.exit("API key inválida o sin permiso de text-to-speech.")
                continue
            mp3.write_bytes(base64.b64decode(res.audio_base_64))
            align = res.alignment
            align_file.write_text(json.dumps({
                "characters": align.characters if align else [],
                "start": align.character_start_times_seconds if align else [],
                "end": align.character_end_times_seconds if align else [],
            }, ensure_ascii=False), encoding="utf-8")
        else:
            log(f"{vid}: mp3 ya existe, reuso audio y alineamiento (usa --force para regenerar)")

        try:
            a = json.loads(align_file.read_text(encoding="utf-8"))
        except FileNotFoundError:
            a = {"characters": [], "start": [], "end": []}
        warnings = []
        if "".join(a["characters"]) == s["voiceover_text"] and a["end"]:
            starts, ends = a["start"], a["end"]
            segments = timed_segments(s, starts, ends)
            write_srt(srt, subtitle_blocks(s["voiceover_text"], starts, ends))
            duration = round(ends[-1], 2)
        else:
            warnings.append("alineamiento no coincide con el texto; tiempos estimados del Guionista y sin SRT")
            segments, duration = s["segments"], s["estimated_duration_s"]

        if not (MIN_SECONDS <= duration <= MAX_SECONDS):
            warnings.append(f"duración real {duration:.1f} s fuera de {MIN_SECONDS}-{MAX_SECONDS} s")
        real_wps = round(s["word_count"] / duration, 2) if duration else None
        write_edit_guide(guide, s, segments, duration, mp3, srt)
        manifest["videos"].append({
            "topic_id": vid, "title": s["title"], "audio": str(mp3.relative_to(BASE_DIR)),
            "subtitles": str(srt.relative_to(BASE_DIR)) if srt.exists() else None,
            "edit_guide": str(guide.relative_to(BASE_DIR)),
            "duration_s": duration, "estimated_duration_s": s["estimated_duration_s"],
            "real_words_per_second": real_wps,
            "segments": segments, "caption": s["caption"], "hashtags": s["hashtags"],
            "affiliate": s["affiliate"], "warnings": warnings,
            "status": "audio_ready",   # -> "edited" cuando exportes el video de CapCut
            "video_file": None,        # ruta al .mp4 exportado; la usa el Publisher
        })
        log(f"  {vid}: {duration:.1f} s reales (estimado {s['estimated_duration_s']} s, {real_wps} palabras/s)"
            + (f" · {'; '.join(warnings)}" if warnings else ""))

    # Conserva entradas previas y lo que hayas marcado a mano (status, video_file).
    try:
        prev = {v["topic_id"]: v for v in json.loads(args.out.read_text(encoding="utf-8")).get("videos", [])}
    except (FileNotFoundError, json.JSONDecodeError):
        prev = {}
    for v in manifest["videos"]:
        old = prev.pop(v["topic_id"], None)
        if old and old.get("video_file"):
            v["status"], v["video_file"] = old["status"], old["video_file"]
    manifest["videos"] = list(prev.values()) + manifest["videos"]
    args.out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    wps = [v["real_words_per_second"] for v in manifest["videos"] if v["real_words_per_second"]]
    if wps:
        log(f"calibración: tu voz va a ~{sum(wps) / len(wps):.2f} palabras/s → export GUIONISTA_WPS={sum(wps) / len(wps):.2f}")
    log(f"{len(manifest['videos'])} video(s) -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
