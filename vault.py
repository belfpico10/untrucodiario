"""
Bóveda de tokens: guarda .tokens.json cifrado en tokens.enc (sí va a git) para que la
tarea diaria, que arranca en una máquina limpia, recupere y renueve los tokens.

La clave NO va a git: variable de entorno TOKENS_KEY (configurada por el dueño en el entorno).
Uso:
  python vault.py keygen          # genera una clave nueva en .vault_key (local, ignorada por git)
  python vault.py unpack          # tokens.enc -> .tokens.json
  python vault.py pack            # .tokens.json -> tokens.enc
"""
import os, sys
from pathlib import Path
from cryptography.fernet import Fernet

BASE = Path(__file__).resolve().parent
PLAIN, ENC, KEYFILE = BASE / ".tokens.json", BASE / "tokens.enc", BASE / ".vault_key"


def key() -> bytes:
    k = os.getenv("TOKENS_KEY") or os.getenv("TOKEN_KEY") or (KEYFILE.read_text().strip() if KEYFILE.exists() else "")
    if not k:
        sys.exit("Falta TOKENS_KEY")
    return k.encode()


def main(cmd: str) -> None:
    if cmd == "keygen":
        KEYFILE.write_text(Fernet.generate_key().decode()); KEYFILE.chmod(0o600)
        print(f"Clave guardada en {KEYFILE}")
    elif cmd == "pack":
        ENC.write_bytes(Fernet(key()).encrypt(PLAIN.read_bytes())); print("tokens.enc actualizado")
    elif cmd == "unpack":
        PLAIN.write_bytes(Fernet(key()).decrypt(ENC.read_bytes())); PLAIN.chmod(0o600); print(".tokens.json restaurado")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
