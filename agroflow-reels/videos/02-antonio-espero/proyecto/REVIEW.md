# Revisión · vídeo 2

- `hyperframes check --safe-zone reels`: 0 avisos.
- Fotogramas revisados: 1, 6, 9.5, 14.5, 16.8, 19.5, 21.5, 25, 27.9, 30, 34, 35.75 s y cuatro del `final.mp4`.
- Corregido antes del render: cortes de subtítulos que dejaban palabras sueltas ("TRES", "EL", "ESTA"), la pastilla del cierre que se partía en dos líneas y tapaba la pregunta, y el contraste del texto resaltado.
- Audio: −14,8 LUFS integrados, pico −1,4 dBFS. Medido, no escuchado.
- Animación pintada: 864 fotogramas a 24 fps, ~2,4 s por fotograma sin GPU (unos 35 min). Se rehace con `node render.mjs --soft-gl --clip --fps=24 --out=out/animacion.mp4` en `animacion/` y se copia a `proyecto/assets/`.
