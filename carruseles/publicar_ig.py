"""Publica en Instagram un carrusel de la cola usando imágenes ya subidas a Google Drive (públicas).
Uso:
  python carruseles/publicar_ig.py next [mediodia|noche] -> siguiente slug aprobado y pendiente de ese horario (o NADA)
  python carruseles/publicar_ig.py mp4 <slug>      -> (formato reel) imprime sha256:...:ruta del MP4
  python carruseles/publicar_ig.py jpg <slug>      -> (carrusel) genera carruseles/out/jpg/<slug>_N.jpg e imprime sha256:...:ruta (para el conector de Drive)
  python carruseles/publicar_ig.py publish <slug> <id1,id2,...>  -> crea el carrusel con los IDs de Drive y lo publica
"""
import hashlib, json, sys, time
from datetime import datetime, timezone
from pathlib import Path
import requests
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
COLA = BASE / "carruseles" / "cola.json"
G = "https://graph.facebook.com/v21.0"


def cola():
    return json.loads(COLA.read_text())


def save(c):
    COLA.write_text(json.dumps(c, ensure_ascii=False, indent=2))


def item(c, slug):
    return next(i for i in c["items"] if i["slug"] == slug)


def main():
    cmd = sys.argv[1]
    c = cola()
    if cmd == "next":
        slot = sys.argv[2] if len(sys.argv) > 2 else None
        from datetime import datetime
        from zoneinfo import ZoneInfo
        hoy = datetime.now(ZoneInfo("America/Guayaquil")).strftime("%Y-%m-%d")
        # "fecha" = día programado: no se publica antes de esa fecha (hora de Ecuador)
        nxt = next((i["slug"] for i in c["items"] if i.get("approved") and i["status"] == "listo"
                    and (slot is None or i.get("slot") == slot) and i.get("fecha", hoy) <= hoy), None)
        print(nxt or "NADA"); return
    slug = sys.argv[2]; it = item(c, slug)
    if cmd == "mp4":
        pth = BASE / it["video"]
        print(f"sha256:{hashlib.sha256(pth.read_bytes()).hexdigest()}:{pth}"); return
    if cmd == "jpg":
        out = BASE / "carruseles" / "out" / "jpg"; out.mkdir(parents=True, exist_ok=True)
        for k, s in enumerate(it["slides"], 1):
            p = out / f"{slug}_{k}.jpg"
            Image.open(BASE / s).convert("RGB").save(p, quality=92)
            print(f"{k} sha256:{hashlib.sha256(p.read_bytes()).hexdigest()}:{p}")
        return
    if cmd == "publish":
        assert it.get("approved"), "no aprobado"
        ids = sys.argv[3].split(",")
        t = json.loads((BASE / ".tokens.json").read_text())["instagram"]; A = {"access_token": t["access_token"]}
        if it.get("formato") == "reel":
            cid = requests.post(f"{G}/{t['user_id']}/media", params=A, timeout=60, json={
                "media_type": "REELS", "share_to_feed": True, "caption": it["caption"],
                "video_url": f"https://drive.usercontent.google.com/download?id={ids[0]}&export=download&confirm=t"}).json()
            if "id" not in cid: sys.exit(f"reel: {cid}")
            return finish(c, it, slug, cid, ids, t, A)
        kids = []
        for fid in ids:
            r = requests.post(f"{G}/{t['user_id']}/media", params=A, timeout=60, json={
                "image_url": f"https://drive.usercontent.google.com/download?id={fid}&export=download", "is_carousel_item": True}).json()
            if "id" not in r: sys.exit(f"ítem {fid}: {r}")
            kids.append(r["id"])
        cid = requests.post(f"{G}/{t['user_id']}/media", params=A, timeout=60, json={
            "media_type": "CAROUSEL", "children": ",".join(kids), "caption": it["caption"]}).json()
        if "id" not in cid: sys.exit(f"carrusel: {cid}")
        return finish(c, it, slug, cid, ids, t, A)


def finish(c, it, slug, cid, ids, t, A):
    if True:
        for _ in range(30):
            st = requests.get(f"{G}/{cid['id']}", params={**A, "fields": "status_code"}, timeout=30).json().get("status_code")
            if st in ("FINISHED", "ERROR"): break
            time.sleep(15)
        if st != "FINISHED": sys.exit(f"estado {st}")
        pub = requests.post(f"{G}/{t['user_id']}/media_publish", params=A, timeout=60, json={"creation_id": cid["id"]}).json()
        if "id" not in pub: sys.exit(f"publicar: {pub}")
        m = requests.get(f"{G}/{pub['id']}", params={**A, "fields": "permalink,timestamp"}, timeout=30).json()
        it.update(status="publicado", media_id=pub["id"], permalink=m.get("permalink"), at=m.get("timestamp"), drive_ids=ids)
        save(c)
        prod = json.loads((BASE / "production.json").read_text())
        fmt = it.get("formato", "carrusel")
        prod["videos"].append({"topic_id": f"{'r' if fmt == 'reel' else 'c'}-{slug}", "title": f"{fmt.capitalize()}: {slug}", "format": fmt, "status": "published",
                               "approved": True, "video_file": it.get("video"), "slides": it.get("slides", []), "caption": it["caption"].split("\n")[0],
                               "publish": {"instagram": {"status": "PUBLISHED", "media_id": pub["id"], "permalink": m.get("permalink"), "at": m.get("timestamp")}}})
        (BASE / "production.json").write_text(json.dumps(prod, ensure_ascii=False, indent=2))
        print("PUBLICADO", m.get("permalink"))


if __name__ == "__main__":
    main()
