# Un Truco Diario — agencia de contenido automatizada

**Idioma: responder SIEMPRE al dueño en español** (todos los mensajes, sin excepción).

Canal de Instagram/TikTok **@untrucodiario** ("Un Truco Diario | Dinero y Productividad"): un video corto diario (40-55 s) con un truco práctico de dinero o productividad para profesionales de LATAM. Monetización futura: afiliados y curso propio. Zona horaria del dueño: Ecuador (America/Guayaquil).

## Flujo (agencia)
Analista → Estratega/Scout → Guionista → Editor → **aprobación del dueño** → Publisher.
Nada se publica sin aprobación explícita del dueño.

| Pieza | Archivo |
|---|---|
| Analista (métricas y ranking) | `analyst_agent.py` → `analytics.json`, `reporte_analista.md` |
| Scout de temas | `scout_agent.py` → `topics.json` |
| Guionista | `guionista_agent.py` → `scripts.json` |
| Productor de voz (API ElevenLabs) | `productor_agent.py` |
| Editor (render) | `videos/render_light.py` (kit visual) + un `videos/render_<tema>.py` por video (ver `render_48h.py`, `render_fondo.py`) |
| Publisher | `publisher_agent.py` (Instagram listo; TikTok pendiente de credenciales) |
| Cola de videos | `production.json` (`status: edited` + `video_file` = listo; `publish.instagram.status: PUBLISHED`) |

## Antes de generar
Validar cada guion/carrusel contra `GUIA_GANCHOS.md` (checklist de 10 puntos). Máximo 60 videos con voz al mes.

## Reglas de estilo (detalle en `ESTILO.md`)
- Fondo claro, personaje caricatura basado en la foto del dueño; tarjeta blanca arriba con textos animados; subtítulos con palabra activa.
- Poses sobrias y profesionales; evitar dedo índice junto a la cara, guiños, cabeza inclinada.
- Solo movimiento de cámara sobre ilustraciones fijas (no animar con video, por costo).
- Voz: ElevenLabs Sebastian `Sk6HUnnfU78EAgS3Mgu3`, modelo `eleven_v4`, 1 toma.
- Cierre sin mencionar IA: "Sígueme: cada día te dejo un truco nuevo para tu trabajo y tu dinero."
- Verificar con fuentes cualquier dato o cifra antes de usarlo en un guion.
- Reutilizar escenas de `assets/` (banco s_*.png) y generar solo las que falten (≈760 créditos c/u, 1 toma).

## ElevenLabs
Flow de trabajo: `ZgXwE4YkOMFGTB9mk1QX`. Personaje maestro: generación `3VoTpWOTnMKnGXVGfvQC` (nodo `i0Ta7Zbcy80OqUBpnida`); foto real: asset `kuAxRUvZVlZDAHaGL1vc` (nodo `285J1cF6qI88Hme9igUT`). Tiempos por palabra: transcribir la locución con `eleven_scribe_v1` (gratis).

## Instagram (Graph API, inicio de sesión unificado)
- Host `graph.facebook.com`, token como parámetro `access_token` (el encabezado vía proxy no funciona).
- Subida resumible a la `uri` que devuelve el contenedor, con `Authorization: Bearer <token>` (con "OAuth" falla).
- IG user id: `17841453853061751`. Token: variable `IG_ACCESS_TOKEN` (o `.tokens.json` local, nunca en git).
- Token de usuario del sistema (portfolio "Un Truco Diario", app Untrucodiario Publisher, sin caducidad) con `instagram_manage_insights`: el Analista ve alcance, vistas, guardados, compartidos y retención. Variable `IG_ACCESS_TOKEN` del entorno; `adopt_token.py` lo pasa a `tokens.enc`.

## Automatización diaria
- `run_daily.sh`: descifra tokens (`vault.py unpack`, clave en la variable `TOKEN_KEY` (o `TOKENS_KEY`)), publica en Instagram solo videos con `"approved": true`, renueva el token de TikTok (rota el refresh_token), corre el Analista, vuelve a cifrar (`tokens.enc`, sí va a git) y hace push.
- TikTok: app sin auditar → solo puede publicar en cuentas privadas (`unaudited_client_can_only_post_to_private_accounts`). Hasta la auditoría, TikTok se sube a mano. Entorno cloud: `untrucodiario`.
- Carruseles en Instagram desde la sesión: convertir láminas a JPG, subirlas a Google Drive (conector) compartidas "cualquiera con el enlace", y crear los ítems con `image_url=https://drive.usercontent.google.com/download?id=<ID>&export=download` (`is_carousel_item`), luego `media_type=CAROUSEL` + `media_publish`. Probado el 2026-12-05. La subida directa de videos (rupload) falla desde el 29/11 con ProcessingFailedError; en su lugar los videos/Reels se publican igual que las imágenes: MP4 en Drive público y `video_url=https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t` con `media_type=REELS` (probado el 2026-12-06). `carruseles/reel.py <slug>` convierte un carrusel en Reel sin voz.
