"""
Bóveda de tokens: guarda .tokens.json cifrado en tokens.enc (sí va a git) para que la
tarea diaria, que arranca en una máquina limpia, recupere y renueve los tokens.
Cifrado con openssl (AES-256-CBC + PBKDF2), sin dependencias de Python.

La clave NO va a git: variable de entorno TOKENS_KEY (o TOKEN_KEY), o .vault_key local.
Uso:
  python vault.py keygen | pack | unpack
"""
import os, secrets, subprocess, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
PLAIN, ENC, KEYFILE = BASE / ".tokens.json", BASE / "tokens.enc", BASE / ".vault_key"


def key() -> str:
    k = os.getenv("TOKENS_KEY") or os.getenv("TOKEN_KEY") or (KEYFILE.read_text().strip() if KEYFILE.exists() else "")
    if not k:
        sys.exit("Falta TOKENS_KEY")
    return k.strip()


def ssl(args, src, dst):
    env = dict(os.environ, VAULT_PASS=key())
    r = subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-salt", *args,
                        "-pass", "env:VAULT_PASS", "-in", str(src), "-out", str(dst)], env=env, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"openssl falló (¿clave incorrecta?): {r.stderr.strip()}")


def main(cmd: str) -> None:
    if cmd == "keygen":
        KEYFILE.write_text(secrets.token_urlsafe(32)); KEYFILE.chmod(0o600); print(f"Clave guardada en {KEYFILE}")
    elif cmd == "pack":
        ssl([], PLAIN, ENC); print("tokens.enc actualizado")
    elif cmd == "unpack":
        ssl(["-d"], ENC, PLAIN); PLAIN.chmod(0o600); print(".tokens.json restaurado")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
