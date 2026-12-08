"""Si la variable IG_ACCESS_TOKEN (token de usuario del sistema) existe y es válida, la guarda en .tokens.json
para que el publicador y el analista la usen. Solo la adopta si tiene permiso de publicar; nunca imprime el token."""
import json, os, sys
from pathlib import Path
import requests

tok = os.getenv("IG_ACCESS_TOKEN")
f = Path(__file__).resolve().parent / ".tokens.json"
if not tok or not f.exists(): sys.exit(0)
d = json.loads(f.read_text())
if d.get("instagram", {}).get("access_token") == tok: print("token IG: ya adoptado"); sys.exit(0)
r = requests.get("https://graph.facebook.com/v21.0/me/permissions", params={"access_token": tok}, timeout=30).json()
ok = {p["permission"] for p in r.get("data", []) if p.get("status") == "granted"}
if "instagram_content_publish" not in ok:
    print("token IG nuevo NO adoptado (sin instagram_content_publish):", r.get("error", {}).get("message", sorted(ok))); sys.exit(0)
d.setdefault("instagram", {})["access_token"] = tok
d["instagram"]["fuente"] = "usuario del sistema (IG_ACCESS_TOKEN)"
f.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print("token IG nuevo adoptado. Permisos:", ", ".join(sorted(ok)))
