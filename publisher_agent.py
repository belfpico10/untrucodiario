"""
Agente 4 — Publisher (canal "IA Práctica")

Lee production.json y publica los videos con "status": "edited" y "video_file" en
TikTok y/o Instagram Reels. Guarda el resultado por plataforma en production.json.

TikTok (Content Posting API, open.tiktokapis.com):
  --tiktok-mode inbox   (default) sube el video a tu bandeja de TikTok como borrador.
                        Terminas en la app: caption, privacidad y divulgación comercial.
                        Scope: video.upload.
  --tiktok-mode direct  publica directo. Scope: video.publish. Pide en consola privacidad
                        (sin valor por defecto) y divulgación comercial, como exigen las
                        Content Sharing Guidelines. Mientras tu app no pase la auditoría
                        de TikTok, solo publica en SELF_ONLY y con la cuenta en privado.

Instagram (Instagram API with Instagram Login, graph.instagram.com):
  Reel con subida resumible desde archivo local. Requiere cuenta profesional
  (Business o Creator) y permiso instagram_business_content_publish.
  Límite de Meta: 50 publicaciones por cuenta cada 24 h.

Uso:
    python publisher_agent.py --auth-tiktok            # una vez: obtiene tokens de TikTok
    python publisher_agent.py --dry-run                # muestra qué publicaría
    python publisher_agent.py --platform tiktok
    python publisher_agent.py --platform instagram
    python publisher_agent.py                          # ambas

Variables de entorno:
    TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET, TIKTOK_REDIRECT_URI   (para --auth-tiktok y refresh)
    IG_USER_ID, IG_ACCESS_TOKEN        token de larga duración (60 días; se refresca solo)
    IG_API_VERSION                     default v27.0
    PUBLISHER_AIGC                     "1" (default) marca el video como contenido IA en TikTok
    PUBLISHER_DISCLOSURE               texto que se añade al caption si hay afiliado

Tokens: se guardan en .tokens.json (no lo subas a git).
"""

from __future__ import annotations

import argparse
import json
import os
import secrets
import sys
import time
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE_DIR = Path(__file__).resolve().parent
TOKENS_FILE = BASE_DIR / ".tokens.json"

TT_API = "https://open.tiktokapis.com"
IG_VERSION = os.getenv("IG_API_VERSION", "v21.0")
# Unified login (token EAA…): graph.facebook.com; Instagram Login (token IG…): graph.instagram.com
IG_HOST = os.getenv("IG_HOST", "graph.facebook.com")
IG_API = f"https://{IG_HOST}/{IG_VERSION}"
IG_UPLOAD = f"https://rupload.facebook.com/ig-api-upload/{IG_VERSION}"

MB = 1024 * 1024
TT_CHUNK = 10 * MB            # TikTok: chunks de 5-64 MB; el último puede llegar a 128 MB
TT_SINGLE_MAX = 64 * MB

IS_AIGC = os.getenv("PUBLISHER_AIGC", "1") == "1"
DISCLOSURE = os.getenv(
    "PUBLISHER_DISCLOSURE",
    "Link de afiliado en mi perfil: si compras, puedo recibir una comisión sin costo extra para ti.",
)


def log(msg: str) -> None:
    print(f"[publisher] {msg}", file=sys.stderr)


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# --------------------------------------------------------------------------- Tokens
def load_tokens() -> dict:
    try:
        return json.loads(TOKENS_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_tokens(t: dict) -> None:
    TOKENS_FILE.write_text(json.dumps(t, indent=2), encoding="utf-8")
    try:
        TOKENS_FILE.chmod(0o600)
    except OSError:
        pass


def tiktok_auth() -> int:
    """Flujo OAuth manual: abre la URL, autoriza, pega la URL de redirección."""
    key, secret, redirect = (os.getenv(k) for k in ("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_REDIRECT_URI"))
    if not (key and secret and redirect):
        sys.exit("Define TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET y TIKTOK_REDIRECT_URI (debe estar registrada en tu app).")
    state = secrets.token_urlsafe(16)
    url = "https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode({
        "client_key": key, "response_type": "code", "scope": "user.info.basic,video.upload,video.publish",
        "redirect_uri": redirect, "state": state,
    })
    print(f"1) Abre y autoriza:\n{url}\n2) Pega aquí la URL completa a la que te redirigió:")
    back = urllib.parse.urlparse(input("> ").strip())
    q = urllib.parse.parse_qs(back.query)
    if q.get("state", [""])[0] != state:
        sys.exit("El 'state' no coincide; vuelve a intentarlo.")
    code = q.get("code", [""])[0]
    r = requests.post(f"{TT_API}/v2/oauth/token/", timeout=30, data={
        "client_key": key, "client_secret": secret, "code": code,
        "grant_type": "authorization_code", "redirect_uri": redirect,
    }, headers={"Content-Type": "application/x-www-form-urlencoded"})
    store_tiktok_token(r)
    print("Tokens de TikTok guardados en .tokens.json. Scopes:", load_tokens()["tiktok"].get("scope"))
    return 0


def store_tiktok_token(r: requests.Response) -> None:
    d = r.json()
    if "access_token" not in d:
        sys.exit(f"TikTok OAuth falló: {d}")
    t = load_tokens()
    t["tiktok"] = {
        "access_token": d["access_token"], "refresh_token": d["refresh_token"],
        "expires_at": time.time() + d.get("expires_in", 0), "scope": d.get("scope"),
        "open_id": d.get("open_id"),
    }
    save_tokens(t)


def tiktok_token() -> str:
    t = load_tokens().get("tiktok")
    if not t:
        sys.exit("Sin tokens de TikTok. Corre: python publisher_agent.py --auth-tiktok")
    if time.time() < t["expires_at"] - 300:
        return t["access_token"]
    app = load_tokens().get("tiktok_app", {})
    key = os.getenv("TIKTOK_CLIENT_KEY") or app.get("client_key")
    secret = os.getenv("TIKTOK_CLIENT_SECRET") or app.get("client_secret")
    if not (key and secret):
        sys.exit("El token de TikTok expiró y faltan TIKTOK_CLIENT_KEY/SECRET para refrescarlo.")
    log("refrescando token de TikTok")
    r = requests.post(f"{TT_API}/v2/oauth/token/", timeout=30, data={
        "client_key": key, "client_secret": secret,
        "grant_type": "refresh_token", "refresh_token": t["refresh_token"],
    }, headers={"Content-Type": "application/x-www-form-urlencoded"})
    store_tiktok_token(r)   # TikTok rota el refresh_token: se guarda el nuevo
    return load_tokens()["tiktok"]["access_token"]


def ig_credentials() -> tuple[str, str]:
    t = load_tokens().get("instagram", {})
    user_id = os.getenv("IG_USER_ID") or t.get("user_id")
    token = t.get("access_token") or os.getenv("IG_ACCESS_TOKEN")
    if not (user_id and token):
        sys.exit("Define IG_USER_ID e IG_ACCESS_TOKEN (token de larga duración de Instagram Login).")
    # Refresca si tiene más de ~50 días (Meta: válido 60 días, refrescable tras 24 h).
    if IG_HOST == "graph.instagram.com" and time.time() - t.get("refreshed_at", 0) > 50 * 86400:
        r = requests.get("https://graph.instagram.com/refresh_access_token", timeout=30,
                         params={"grant_type": "ig_refresh_token", "access_token": token})
        if r.ok and "access_token" in r.json():
            token = r.json()["access_token"]
            all_t = load_tokens()
            all_t["instagram"] = {"user_id": user_id, "access_token": token, "refreshed_at": time.time()}
            save_tokens(all_t)
            log("token de Instagram refrescado")
        else:
            log(f"no se pudo refrescar el token de Instagram ({r.status_code}); sigo con el actual")
    return user_id, token


# --------------------------------------------------------------------------- Caption
def build_caption(v: dict, max_len: int) -> str:
    tags = " ".join("#" + h.lstrip("#") for h in v.get("hashtags", []))
    parts = [v.get("caption", "").strip()]
    if v.get("affiliate", {}).get("id") not in (None, "none"):
        parts.append(DISCLOSURE)
    parts.append(tags)
    caption = "\n\n".join(p for p in parts if p)
    return caption[:max_len]


def ask(prompt: str, options: list[str]) -> str:
    """Selección manual sin valor por defecto."""
    print(prompt)
    for i, o in enumerate(options, 1):
        print(f"  {i}) {o}")
    while True:
        a = input("> ").strip()
        if a.isdigit() and 1 <= int(a) <= len(options):
            return options[int(a) - 1]
        print("Elige un número de la lista.")


# --------------------------------------------------------------------------- TikTok
def tt_post(path: str, token: str, body: dict) -> dict:
    r = requests.post(f"{TT_API}{path}", json=body, timeout=60, headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"})
    d = r.json()
    err = d.get("error", {})
    if err.get("code") != "ok":
        raise RuntimeError(f"TikTok {path}: {err.get('code')} — {err.get('message')} (log_id {err.get('log_id')})")
    return d.get("data", {})


def tt_source_info(size: int) -> dict:
    if size <= TT_SINGLE_MAX:
        return {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1}
    return {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": TT_CHUNK, "total_chunk_count": size // TT_CHUNK}


def tt_upload(upload_url: str, path: Path, info: dict) -> None:
    size, chunk, n = info["video_size"], info["chunk_size"], info["total_chunk_count"]
    with path.open("rb") as f:
        for i in range(n):
            start = i * chunk
            end = size - 1 if i == n - 1 else start + chunk - 1   # el último absorbe el resto
            f.seek(start)
            data = f.read(end - start + 1)
            r = requests.put(upload_url, data=data, timeout=300, headers={
                "Content-Type": "video/mp4", "Content-Length": str(len(data)),
                "Content-Range": f"bytes {start}-{end}/{size}"})
            if r.status_code not in (200, 201, 206):
                raise RuntimeError(f"subida a TikTok falló en chunk {i + 1}/{n}: {r.status_code} {r.text[:200]}")


def tt_wait(token: str, publish_id: str, timeout_s: int = 600) -> dict:
    done = {"PUBLISH_COMPLETE", "SEND_TO_USER_INBOX", "FAILED"}
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        d = tt_post("/v2/post/publish/status/fetch/", token, {"publish_id": publish_id})
        if d.get("status") in done:
            return d
        time.sleep(10)
    return {"status": "TIMEOUT"}


def publish_tiktok(v: dict, video: Path, mode: str) -> dict:
    token = tiktok_token()
    info = tt_source_info(video.stat().st_size)

    if mode == "inbox":
        data = tt_post("/v2/post/publish/inbox/video/init/", token, {"source_info": info})
    else:
        creator = tt_post("/v2/post/publish/creator_info/query/", token, {})
        max_dur = creator.get("max_video_post_duration_sec")
        if max_dur and v.get("duration_s") and v["duration_s"] > max_dur:
            raise RuntimeError(f"el video dura {v['duration_s']} s y la cuenta permite {max_dur} s")
        print(f"\nPublicando en TikTok como @{creator.get('creator_username')}: {v['title']}")
        commercial = ask("¿Este video promociona una marca o producto?", ["No", "Sí"]) == "Sí"
        brand_organic = brand_content = False
        if commercial:
            kind = ask("¿Qué tipo de promoción?", ["Tu marca (propia)", "Contenido de marca (tercero)", "Ambos"])
            brand_organic = kind in ("Tu marca (propia)", "Ambos")
            brand_content = kind in ("Contenido de marca (tercero)", "Ambos")
            if brand_content:
                print("Se etiquetará como 'Paid partnership'. Al publicar aceptas la Branded Content Policy "
                      "y la Music Usage Confirmation de TikTok.")
            else:
                print("Se etiquetará como 'Promotional content'. Al publicar aceptas la Music Usage Confirmation de TikTok.")
        else:
            print("Al publicar aceptas la Music Usage Confirmation de TikTok.")
        options = list(creator.get("privacy_level_options", []))
        if brand_content and "SELF_ONLY" in options:
            options.remove("SELF_ONLY")   # el contenido de marca no puede ser privado
        privacy = ask("Privacidad:", options)
        post_info = {
            "title": build_caption(v, 2200), "privacy_level": privacy,
            "disable_comment": creator.get("comment_disabled", False),
            "disable_duet": creator.get("duet_disabled", False),
            "disable_stitch": creator.get("stitch_disabled", False),
            "video_cover_timestamp_ms": 1000,
            "brand_content_toggle": brand_content, "brand_organic_toggle": brand_organic,
            "is_aigc": IS_AIGC,
        }
        if ask("¿Confirmas la publicación?", ["Publicar", "Cancelar"]) == "Cancelar":
            return {"status": "cancelled", "at": now()}
        data = tt_post("/v2/post/publish/video/init/", token, {"post_info": post_info, "source_info": info})

    tt_upload(data["upload_url"], video, info)
    result = tt_wait(token, data["publish_id"])
    out = {"status": result.get("status"), "publish_id": data["publish_id"], "mode": mode, "at": now()}
    if result.get("fail_reason"):
        out["fail_reason"] = result["fail_reason"]
    if result.get("publicaly_available_post_id"):
        out["post_ids"] = result["publicaly_available_post_id"]
    if mode == "inbox" and out["status"] == "SEND_TO_USER_INBOX":
        out["caption_to_paste"] = build_caption(v, 2200)
    return out


# --------------------------------------------------------------------------- Instagram
def ig_check(r: requests.Response, what: str) -> dict:
    d = r.json() if r.content else {}
    if not r.ok or "error" in d:
        raise RuntimeError(f"Instagram {what}: {r.status_code} {d.get('error', d)}")
    return d


def ig_wait(container_id: str, token: str) -> str:
    """Meta recomienda consultar una vez por minuto, máximo 5 minutos."""
    status = "IN_PROGRESS"
    for _ in range(5):
        time.sleep(60)
        d = ig_check(requests.get(f"{IG_API}/{container_id}", timeout=30,
                                  params={"fields": "status_code", "access_token": token}), "status")
        status = d.get("status_code", "UNKNOWN")
        if status in ("FINISHED", "ERROR", "EXPIRED", "PUBLISHED"):
            break
    return status


def publish_instagram(v: dict, video: Path, prev: dict | None) -> dict:
    user_id, token = ig_credentials()
    auth = {"access_token": token}
    container_id = (prev or {}).get("container_id") if (prev or {}).get("status") == "IN_PROGRESS" else None

    if not container_id:
        d = ig_check(requests.post(f"{IG_API}/{user_id}/media", params=auth, timeout=60, json={
            "media_type": "REELS", "upload_type": "resumable",
            "caption": build_caption(v, 2200), "share_to_feed": True, "thumb_offset": 1000,
        }), "crear contenedor")
        container_id = d["id"]
        upload_url = d.get("uri") or f"{IG_UPLOAD}/{container_id}"
        data = video.read_bytes()
        # Probado: "OAuth" falla con ProcessingFailedError; "Bearer" funciona.
        ig_check(requests.post(upload_url, data=data, timeout=600, headers={
            "Authorization": f"Bearer {token}", "offset": "0", "file_size": str(len(data))}), "subir video")
    else:
        log(f"  retomando contenedor {container_id}")

    status = ig_wait(container_id, token)
    out = {"status": status, "container_id": container_id, "at": now()}
    if status != "FINISHED":
        if status == "IN_PROGRESS":
            log("  Instagram sigue procesando; vuelve a correr el Publisher para publicarlo (el contenedor dura 24 h)")
        return out
    d = ig_check(requests.post(f"{IG_API}/{user_id}/media_publish", params=auth, timeout=60,
                               json={"creation_id": container_id}), "publicar")
    out.update(status="PUBLISHED", media_id=d.get("id"))
    return out


# --------------------------------------------------------------------------- Main
def main() -> int:
    ap = argparse.ArgumentParser(description="Publisher: production.json -> TikTok / Instagram")
    ap.add_argument("--production", type=Path, default=BASE_DIR / "production.json")
    ap.add_argument("--platform", choices=["tiktok", "instagram", "all"], default="all")
    ap.add_argument("--tiktok-mode", choices=["inbox", "direct"], default="inbox")
    ap.add_argument("--only", help="publicar solo este topic_id")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--auth-tiktok", action="store_true")
    args = ap.parse_args()

    if args.auth_tiktok:
        return tiktok_auth()

    try:
        manifest = json.loads(args.production.read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"No existe {args.production}. Corre primero productor_agent.py.")

    platforms = ["tiktok", "instagram"] if args.platform == "all" else [args.platform]
    done_states = {"tiktok": {"PUBLISH_COMPLETE", "SEND_TO_USER_INBOX"}, "instagram": {"PUBLISHED", "MANUAL"}}
    # regla de la agencia: nada sale sin "approved": true puesto por el dueño
    queue = [v for v in manifest.get("videos", [])
             if v.get("status") in ("edited", "published") and v.get("video_file") and v.get("approved") is True
             and (not args.only or v["topic_id"] == args.only)]
    if not queue:
        log('nada que publicar: hace falta "status": "edited", "video_file" y "approved": true (aprobación del dueño)')
        return 1

    for v in queue:
        video = (BASE_DIR / v["video_file"]).resolve()
        if not video.exists():
            log(f"{v['topic_id']}: no existe {video}")
            continue
        v.setdefault("publish", {})
        for p in platforms:
            prev = v["publish"].get(p)
            if prev and prev.get("status") in done_states[p]:
                continue
            if args.dry_run:
                log(f"[dry-run] {v['topic_id']} -> {p}" + (f" ({args.tiktok_mode})" if p == "tiktok" else "")
                    + f"\n  caption:\n{build_caption(v, 2200)}")
                continue
            log(f"{v['topic_id']} -> {p}")
            try:
                res = publish_tiktok(v, video, args.tiktok_mode) if p == "tiktok" else publish_instagram(v, video, prev)
            except (RuntimeError, requests.RequestException) as e:
                res = {"status": "ERROR", "error": str(e), "at": now()}
            v["publish"][p] = res
            log(f"  {p}: {res.get('status')}" + (f" — {res.get('error') or res.get('fail_reason')}"
                                                   if res.get("error") or res.get("fail_reason") else ""))
            if res.get("caption_to_paste"):
                print(f"\nEl video está en tu bandeja de TikTok. Caption para pegar:\n\n{res['caption_to_paste']}\n")
            # guarda después de cada intento para no perder estado si algo se corta
            args.production.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        if all(v["publish"].get(p, {}).get("status") in done_states[p] for p in platforms):
            v["status"] = "published"

    args.production.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
