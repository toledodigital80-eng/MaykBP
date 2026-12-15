# Biblioteca de imágenes agro (AGROFLOW™)

Esta carpeta es la biblioteca de imágenes de Maykel para montar vídeos
(Reels, TikTok, Shorts, LinkedIn) dirigidos a empresas agrícolas en España.

## Estructura
- `biblioteca/<categoria>/` — las fotos (.jpg), unas 50 por categoría.
- `biblioteca/indice.json` y `biblioteca/indice.csv` — una fila por foto con:
  `archivo`, `categoria`, `busqueda`, `formato` (vertical / horizontal / cuadrada),
  `ancho`, `alto`, `descripcion`, `autor`, `fuente`, `pagina`, `licencia`.
- `categorias.json` — categorías y términos de búsqueda (se pueden ampliar).
- `descargar_biblioteca.py` — descarga o amplía la biblioteca.

Categorías: campos, animales, naves, fincas, maquinaria, riego, cultivos,
agricultores, agrotech, paisajes.

## Cómo usarla al crear un vídeo
1. Lee `biblioteca/indice.json` y filtra por `categoria`, `formato` y palabras de
   `descripcion`/`busqueda` que encajen con cada escena del guion.
2. Para vídeo vertical 9:16 (1080x1920) prioriza `formato: vertical`; si usas
   una horizontal, recórtala al centro o aplícale un zoom lento (efecto Ken Burns).
3. No repitas la misma foto en un vídeo y evita las que usaste en los últimos vídeos.
4. Si no hay foto adecuada, amplía la biblioteca:
   `python3 descargar_biblioteca.py --categorias <cat> --por-categoria 70`
   (o añade términos nuevos en `categorias.json`).
5. Copia las fotos elegidas a la carpeta del proyecto de vídeo (p. ej.
   `public/` en Remotion); no muevas los originales.

## Licencias (importante)
- Por defecto las fotos vienen de Openverse (Creative Commons): todas permiten
  uso comercial y modificación, pero NO todas son libres de crédito.
- Mira el campo `licencia` del índice:
  - "sin atribución obligatoria" (CC0 / dominio público): úsala sin más.
  - "requiere atribución" (CC BY / BY-SA): copia el texto del campo `atribucion`
    en la descripción del post o en un crédito final del vídeo.
- Si un vídeo no puede llevar créditos, usa solo fotos sin atribución obligatoria.
- Pixabay/Pexels (si hay clave): uso libre, sin atribución obligatoria.
- No presentar a las personas de las fotos como clientes reales ni usar
  marcas/logos visibles como si avalaran AGROFLOW™.

## Descargar o ampliar
```
python3 descargar_biblioteca.py                       # sin clave (Openverse)
python3 descargar_biblioteca.py --solo-sin-atribucion # solo CC0/dominio público
export PIXABAY_API_KEY="..."                          # opcional, más fotos libres
```
Openverse sin clave permite unas 200 búsquedas al día: la biblioteca completa
usa unas 100. Si se corta por el límite, vuelve a ejecutar al día siguiente:
continúa donde lo dejó sin repetir fotos.
