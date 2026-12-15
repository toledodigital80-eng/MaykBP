# REVIEW · Reel 4 "El mensaje de las 23:04"

- **Guion elegido:** A (de STORYLINES.md). No construidos: B "La IA no sabe de olivos" y C "Del campo a la ficha".
- **Decisiones:** pilar IA aplicada al agro; chat, ficha, agenda y llamada dibujados como pantallas planas a tamaño de héroe; todos los datos marcados "ejemplo"; una sola CTA (Comenta DIAGNÓSTICO); logo ME solo en el último plano.
- **Medido:** `hyperframes check --safe-zone reels` sin errores; render 1080x1920, 30 fps, H.264 + AAC, 34 s. Sonido comprobado con ffmpeg (golpes en 0.2 s, 3.4 s…; pico −4 dBTP), **medido, no escuchado**.
- **Mirado:** fotogramas 0, 3, 7, 9.3, 11.8, 13.6, 18.6, 22.6, 27 y 33 s. Corregido: borde de subtítulos que se comía las letras (ahora contorno por sombra de 6 px).
- **Avisos que se quedan a propósito:** `outside_safe_zone` (Reels) en titular (y=190) y banda baja (hasta y≈1600): siguen la zona segura del kit AGROFLOW (120 px arriba, 220 px abajo) en lugar de la banda más estrecha de HyperFrames. `timeline_track_too_dense` en subtítulos (24 bloques en un archivo).
- **Sin música:** no hay fuente de música libre en esta sesión (sin cuenta HeyGen). Añadir audio libre desde Instagram al publicar o una pista libre de derechos.
- **Plano más flojo:** 0–3.3 s, el chat quieto antes de que entren los otros chats. Con más tiempo: adelantar la pila a 2.5 s.
- **Editar:** cambiar textos en `generar.py` y ejecutar `python3 generar.py`, o editar `compositions/*.html` directamente.
