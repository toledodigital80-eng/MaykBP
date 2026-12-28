# «Presupuestos al viento» en Blender

Corto vertical (1080×1920, 24 fps, 24,5 s) para AGROFLOW™. Todo sale del código: geometría, materiales, luz y sonido. No usa modelos, fotos ni samples externos.

| Archivo | Qué hace |
|---|---|
| `world.py` | Cortijo, tejas, olivos, terreno, sierra, papeles que se pliegan en avión, furgoneta, cielo |
| `shots.py` | Cámara, animación y luz de los planos A, B, C1, C2 y D |
| `post.py` | Acabado de óleo, textos y tarjeta final |
| `audio.py` | Viento, contraventana, papel, grillos, motor, pájaros y música |
| `render.sh` | Render completo; si se corta, sigue donde iba |

```bash
python3.13 -m venv .venv && .venv/bin/pip install bpy==5.3.1 opencv-python-headless scipy pillow
PY=.venv/bin/python ./render.sh
.venv/bin/python audio.py out/audio.wav
.venv/bin/python post.py out/frames ../../higgsfield/animacion_blender_agroflow.mp4 out/audio.wav
```

- Los textos están en `CAPS` y `card()` de `post.py`: cambiarlos no obliga a volver a renderizar el 3D.
- Para abrir un plano en Blender: `python shots.py A 1 0 --save plano_A.blend`.
- Los textos usan la tipografía Inter (`fonts-inter`).
