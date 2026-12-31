# Mapa 3D del vídeo 5

Dibuja la comarca con código, sin tarjeta gráfica. `datos/` (1,3 GB) no se sube: se rehace con estos pasos.

```bash
python3 -m venv ve && ve/bin/pip install rasterio numpy scipy opencv-python-headless pillow numba
mkdir -p datos
for n in 0 1 2; do ve/bin/python niveles.py $n z; ve/bin/python niveles.py $n foto; done
ve/bin/python hornear.py altura
for n in 0 1 2; do ve/bin/python hornear.py color $n; done
ve/bin/python hornear.py luz 158
ve/bin/python fincas.py && ve/bin/python rutas.py
```

Fotogramas sueltos (segundos, escala, muestras y prefijo de salida):

```bash
ve/bin/python guion.py 0.95,12.7,31 1 8 /tmp/v
```

Cada PNG lleva al lado un JSON con el sitio de cada finca en pantalla, que usa `../rotulos/` para colocar los textos. Los tiempos y la cámara están en `tiempos.json`.

- `motor.py`: relieve, cielo, bruma y modelos. `escena.py`: luz, cámara, almacén, casas y acabado. `guion.py`: qué pasa en cada segundo.
- `../rotulos/vinetas.mjs` pone los textos y `../rotulos/hoja.mjs` monta `storyboard.jpg`.
