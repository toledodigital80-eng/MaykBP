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

Cada PNG lleva al lado un JSON con el sitio de cada finca en pantalla, que usa `../rotulos/` para colocar los textos del storyboard.

## El vídeo entero, de principio a fin

```bash
python3 ../tiempos.py                                  # coloca la voz y mueve con ella cada suceso
ve/bin/python posiciones.py                            # sitio de los rótulos y de las luces, y lista de sucesos para los sonidos
ve/bin/python pelicula.py fotogramas 1 4               # 1.029 fotogramas; se puede cortar y seguir. Cerca de hora y cuarto con 4 núcleos
./unir.sh fotogramas                                   # proyecto/assets/mapa.mp4
python3 ../sonido/musica.py && python3 ../sonido/efectos.py && python3 ../sonido/mezcla.py
python3 ../proyecto/generar.py && ../proyecto/exportar.sh
```

El plan de tiempos se escribe a mano en `../tiempos-plan.json`, con la voz prevista. Si existen `../voz.mp3` y `../voz-palabras.json`, `tiempos.py` lo ajusta todo a la voz real y guarda el resultado en `../tiempos.json`.

- `motor.py`: relieve, cielo, bruma y modelos. `escena.py`: luz, cámara, almacén, casas y acabado. `guion.py`: qué pasa en cada segundo.
- `../rotulos/vinetas.mjs` pone los textos y `../rotulos/hoja.mjs` monta `storyboard.jpg`.
