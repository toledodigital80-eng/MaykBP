# Vídeo 2 en Blender

Versión 3D realista hecha solo con código: Blender 5.3 (módulo `bpy` de PyPI) y Cycles, sin imágenes generadas con IA.

- `persona.py`: monta personas a partir de los datos CC0 de MakeHuman (`assets/`), con esqueleto, gestos y cinemática inversa.
- `cabeza.py`: piel, arrugas, barba, pelo, cejas, bigote, gorra y gafas. `ropa.py`: camisa, vaqueros, chaqueta y telas.
- `reparto.py`: Antonio y el comercial (rasgos, ropa, móvil).
- `finca.py`: tierra, almendros, hierba, colinas, riego y luz del sol; en el atardecer la luz sale de la misma foto del cielo que se ve (`foto=` del plano F en `planos.py`). `cielos.py`: cielos fotográficos con nubes que se mueven.
- `oficina.py` y `e1.py`: la oficina con el presupuesto sin enviar, el reloj y el polvo. `e1.py rayos` calcula aparte los rayos de sol que entran por la persiana, y `componer.py` los suma. `papeles.py` dibuja los papeles.
- `planos.py`: cámara, luz, actuación y desenfoque de movimiento de cada plano.
- `componer.py`: une fondo, cielo, viento, personajes, hojas y polvo, y da el color final a 30 fps.

## Uso

    python3.13 -m venv v && v/bin/pip install bpy pillow numpy opencv-python-headless
    V=v/bin/python bash fotos.sh A1,B2,D3      # hoja de prueba rápida en out/prueba/h.jpg
    V=v/bin/python bash render.sh              # render completo: unas 6 h y media con 4 núcleos y 9 GB (la oficina, dos horas); se puede parar y relanzar
    V=v/bin/python bash render.sh D2           # rehace solo un plano (antes, borra sus archivos en out/final)
    SALIDA=out/final v/bin/python componer.py  # vuelve a componer y deja la pista en ../proyecto/assets/animacion.mp4
    bash ../proyecto/exportar.sh               # subtítulos, voz y música: deja ../final.mp4

Los datos de `assets/` son CC0 (ver `assets/LICENSE.txt`).
