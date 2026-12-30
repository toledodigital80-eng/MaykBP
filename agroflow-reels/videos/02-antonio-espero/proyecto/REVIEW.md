# Revisión · vídeo 2

- `hyperframes check --safe-zone reels`: 0 avisos.
- Fotogramas revisados: 1, 6, 9.5, 14.5, 16.8, 19.5, 21.5, 25, 27.9, 30, 34, 35.75 s y cuatro del `final.mp4`.
- Corregido antes del render: cortes de subtítulos que dejaban palabras sueltas ("TRES", "EL", "ESTA"), la pastilla del cierre que se partía en dos líneas y tapaba la pregunta, y el contraste del texto resaltado.
- Audio: −14,8 LUFS integrados, pico −1,4 dBFS. Medido, no escuchado.
- Animación pintada: 864 fotogramas a 24 fps, ~2,4 s por fotograma sin GPU (unos 35 min). Se rehace con `node render.mjs --soft-gl --clip --fps=24 --out=out/animacion.mp4` en `animacion/` y se copia a `proyecto/assets/`.

## Ajuste 1 (dibujos)

- Antonio con cara expresiva: ojos con pupila y parpadeo, cejas, párpado caído cuando está triste o cansado, boca que sonríe, se entristece, se abre al hablar y se sorprende.
- Movimiento: mira el móvil y lo baja con un suspiro (A); se lleva el móvil a la oreja, habla gesticulando, asiente al «te lo mando esta semana» y cuelga contento (B); cada mañana levanta el móvil, mira y lo baja, más abatido cada día (C); el comercial entra caminando, Antonio se sorprende, sonríe y se dan un apretón de manos que se mueve (D).
- Plano final: Antonio grande, de espaldas, mirando el atardecer; la firma ya no le tapa.
- Fotogramas revisados de cerca (caras) y con subtítulos. Check: 0 avisos. Audio −14,8 LUFS, pico −1,4 dBFS.

## Versión en Blender (la que se publica)

Los apartados de arriba son de la versión dibujada. Esta es 3D realista hecha con código (`../blender/`), con la misma voz, los mismos subtítulos y los mismos textos.

- `hyperframes check --safe-zone reels`: 0 errores y 0 avisos; contraste de texto 21 de 21.
- Revisión automática de los 1080 fotogramas: sin parpadeos, saltos, fotogramas rotos, líneas ni fotogramas en negro. El día y la noche acelerados y las sombras de la persiana cambian deprisa a propósito.
- Revisión a ojo: tiras y fotogramas sueltos de los 14 planos, los 23 grupos de subtítulos y el cierre. No se ha visto reproducido de principio a fin.
- Corregido: dedos dobles y manchas al mover las manos, mitad de los fotogramas de la oficina mal interpolados, una planta que atravesaba los archivadores, una línea en el cielo y sombras repetidas en el suelo cuando llega el comercial, un borrón bajo la visera en la llamada, y la firma, que tocaba la gorra.
- Textos dentro de la imagen: «PRESUPUESTO», «SIN ENVIAR» y «Llamar a Antonio» en la oficina.
- Música: la pista se apagaba en el segundo 27 y el cierre quedaba casi mudo. `montar_musica.py` repite dos compases y el acorde final cae al terminar la voz; con la voz suena igual que antes y al final sube 9 dB.
- Audio: −14,0 LUFS integrados, pico −1,6 dBFS. Medido, no escuchado.
- Exportar: `bash exportar.sh`.

## Mejora de luz (30 dic)

De una lista de 12 técnicas 3D, 8 ya estaban y 2 no hacen falta (en el vídeo no hay agua). Se han añadido las otras dos. Solo cambian 2 de los 14 planos: la oficina y el atardecer.

- **Atardecer:** la luz sale de la misma foto del cielo que se ve. La tierra, los almendros y la camisa recogen el naranja.
- **Oficina:** rayos de sol que entran por la persiana, cálidos de día y casi invisibles de noche. Van reforzados: con su intensidad natural apenas se verían. Se desplazan más despacio que el sol, porque a su velocidad real titilaban.
- De paso, corregido en el atardecer: unas rayas blancas en el cuello de la camisa, destellos blancos sueltos en las hojas y un hilo de luz al pie de la colina.
- Comprobado: 36 s, 1080 fotogramas, sin negros ni congelados. El sonido es idéntico al aprobado (−14,0 LUFS, pico −1,6 dBFS) y los otros 12 planos no cambian. HyperFrames: 0 errores, 0 avisos y contraste correcto en los 21 textos. Revisado por fotogramas y medidas, no reproducido entero.
- El código de la versión aprobada el 24 dic está en el commit `c64f2b5`.
