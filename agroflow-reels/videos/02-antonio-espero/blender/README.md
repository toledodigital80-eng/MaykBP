# Vídeo 2 en Blender

Versión 3D realista hecha solo con código: Blender 5.3 (módulo `bpy` de PyPI) y Cycles, sin imágenes generadas con IA.

- `persona.py`: monta personas a partir de los datos CC0 de MakeHuman (`assets/`), con esqueleto, gestos y cinemática inversa.
- `reparto.py`: Antonio y el comercial (rasgos, ropa, gorra, bigote, gafas, móvil).
- `finca.py`: suelo, almendros, colinas, riego y cielo físico.
- `oficina.py` y `e1.py`: la oficina con el presupuesto y el polvo.
- `planos.py`: cámara, luz y actuación de cada plano.
- `componer.py`: une fondos y personajes, pasa de 15 a 30 fps, añade cámara, hojas y color.

## Uso

    python3.13 -m venv v && v/bin/pip install bpy pillow numpy opencv-python-headless
    V=v/bin/python bash fotos.sh A1,B2,D3      # hoja de prueba en out/h.jpg
    V=v/bin/python bash render.sh              # render completo (unas 2-3 h con 4 núcleos; se puede relanzar)
    v/bin/python componer.py                   # deja la pista en ../proyecto/assets/animacion.mp4

Para repetir un plano, borra `out/capa_<plano>` y `out/placa_<plano>.png` y relanza.
Los datos de `assets/` son CC0 (ver `assets/LICENSE.txt`).
