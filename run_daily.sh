#!/usr/bin/env bash
# Tarea diaria: recupera tokens, publica en Instagram los videos APROBADOS, renueva TikTok,
# mide resultados y guarda todo (tokens cifrados incluidos) en git.
set -uo pipefail
cd "$(dirname "$0")"
pip install -q requests >/dev/null 2>&1 || true
python vault.py unpack || exit 1
python adopt_token.py || echo "AVISO: no se pudo revisar IG_ACCESS_TOKEN"
python publisher_agent.py --platform instagram || echo "publisher: nada aprobado o error"
python -c "import publisher_agent as p; p.tiktok_token(); print('token de TikTok vigente')" || echo "AVISO: no se pudo renovar TikTok"
python analyst_agent.py || echo "analista: error"
python vault.py pack
rm -f .tokens.json
git add tokens.enc production.json analytics.json reporte_analista.md 2>/dev/null
git commit -qm "Tarea diaria $(TZ=America/Guayaquil date +%F)" && git push -q origin HEAD:main
