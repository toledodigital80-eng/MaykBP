# Instrucciones para Claude Code — Vídeos y Reels de Maykel (AGROFLOW™)

## Voz en off para Reels y vídeos

Cada vez que un vídeo lleve narración, usa SIEMPRE la voz oficial de AGROFLOW™.

### Voz oficial

- **Herramienta:** Creative Claw → `generate_speech`
- **Character:** "Voz AGROFLOW" — `character_id: 67e427ae-2e77-4c4f-97e1-065407a91cc1`
- **Modelo:** `speech/elevenlabs-v4` (no cambiar de modelo dentro del mismo vídeo)
- **Perfil:** hombre de unos 40 años, acento castellano neutro, cálido, cercano y seguro. Tono de asesor de confianza, nunca de vendedor.
- Si no encuentras el Character, búscalo con `list_characters` por el nombre "Voz AGROFLOW". No diseñes ni clones otra voz sin preguntarme.

### Cómo montar la voz

1. Escribe el guion en español de España: frases cortas, sin tecnicismos, hablando de lo que gana el empresario agro.
2. Genera la locución con la Voz AGROFLOW.
3. Pon la voz en el vídeo con `add_audio_to_video` y mézclala con la música (`mix_audio`): la voz siempre por encima.
4. Añade subtítulos en español con `add_subtitles` (mucha gente ve los Reels sin sonido).
5. Si Creative Claw falla o no tiene créditos, usa como alternativa la locución de **Artlist** (`generate_voiceover`) con una voz masculina española parecida, y avísame.

## Música para Reels y vídeos

Cada vez que hagas un vídeo o Reel, añade música de fondo sin que te lo pida.

### Orden de herramientas

1. **Creative Claw** (primera opción)
   - Genera la pista con la skill `creativeclaw-generate-music`.
   - Para mezclar la música con el vídeo o la voz, usa `creativeclaw-edit-media`.
2. **Abracadabrax AI Background Music Generator** (si Creative Claw falla, no tiene saldo o no está conectado)
   - Pídele una pista instrumental describiendo el ambiente y que es para un Reel.
3. **Artlist** (solo si te pido una canción existente con licencia en lugar de música generada)
   - Busca con `search_music` y descarga con `download_track`.

### Reglas de la música

- Siempre **instrumental**, para que no tape la voz ni los subtítulos.
- La duración tiene que coincidir con la del vídeo (normalmente 15–60 s). Que acabe limpia, sin cortes bruscos.
- Volumen de fondo: la voz siempre por encima (música aprox. -18 a -22 dB bajo la voz).
- Nada de música con copyright de artistas conocidos.

### Estilo según el contenido

| Tipo de vídeo | Estilo de música |
|---|---|
| Contenido AGROFLOW™ / empresas agro | Tecnológico, moderno, motivador, sin saturar |
| Testimonios o casos de cliente | Cálido, cercano, acústico |
| Tips rápidos / consejos | Ritmo enérgico, beat ligero |
| Campo, cultivos, maquinaria en acción | Orgánico, épico suave, sensación de progreso |
| Llamada a la acción (Diagnóstico Comercial Agro Gratuito) | Ascendente, con un final que remate el mensaje |

### Antes de generar

Dime en una sola línea:
- qué estilo vas a usar,
- con qué herramienta,
- y cuántos créditos va a costar.

Si no te respondo y el coste es bajo, sigue adelante.
