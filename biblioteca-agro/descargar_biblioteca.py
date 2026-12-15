#!/usr/bin/env python3
"""
Biblioteca de imágenes agro para vídeos (AGROFLOW).

Descarga fotos de uso libre, las organiza por categorías y genera un índice
(indice.json + indice.csv) para que Claude Code elija imágenes al montar vídeos.

Fuentes:
  - Openverse (Creative Commons, incluye Wikimedia y Flickr): SIN clave, activa por defecto.
  - Pixabay: opcional, con PIXABAY_API_KEY (gratis en pixabay.com/api/docs).
  - Pexels: opcional, con PEXELS_API_KEY (si consigues una).

Uso:
  python3 descargar_biblioteca.py                         # 50 por categoría, todas
  python3 descargar_biblioteca.py --por-categoria 20
  python3 descargar_biblioteca.py --categorias campos,riego
  python3 descargar_biblioteca.py --orientacion vertical  # ideal para Reels/TikTok

Solo usa la biblioteca estándar de Python (no hace falta pip install).
Se puede volver a ejecutar: no repite imágenes ya descargadas.
"""
import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
UA = "AgroflowBiblioteca/1.0"


def pedir_json(url, cabeceras=None, reintentos=3):
    for intento in range(reintentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, **(cabeceras or {})})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                print("  Límite de la API alcanzado, espero 60 s...")
                time.sleep(60)
            elif e.code in (401, 403):
                sys.exit(f"Clave de API no válida ({e.code}). Revisa la variable de entorno.")
            else:
                time.sleep(2 * (intento + 1))
        except Exception:
            time.sleep(2 * (intento + 1))
    return None


def descargar(url, destino, reintentos=4):
    for intento in range(reintentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r, open(destino + ".part", "wb") as f:
                while True:
                    bloque = r.read(65536)
                    if not bloque:
                        break
                    f.write(bloque)
            os.replace(destino + ".part", destino)
            time.sleep(0.7)  # no saturar el servidor de imágenes
            return True
        except Exception as e:
            if os.path.exists(destino + ".part"):
                os.remove(destino + ".part")
            if isinstance(e, urllib.error.HTTPError) and e.code == 429 and intento < reintentos - 1:
                espera = 30 * (intento + 1)
                print(f"  Demasiadas descargas seguidas, espero {espera} s...")
                time.sleep(espera)
                continue
            print(f"  ! Error descargando {url}: {e}")
            return False
    return False


def buscar_pexels(clave, consulta, orientacion, cantidad):
    params = {"query": consulta, "per_page": min(80, max(cantidad, 15)), "page": 1}
    if orientacion == "vertical":
        params["orientation"] = "portrait"
    elif orientacion == "horizontal":
        params["orientation"] = "landscape"
    datos = pedir_json("https://api.pexels.com/v1/search?" + urllib.parse.urlencode(params),
                       {"Authorization": clave})
    resultados = []
    for p in (datos or {}).get("photos", []):
        resultados.append({
            "fuente": "pexels",
            "id_fuente": str(p["id"]),
            "url_descarga": p["src"].get("large2x") or p["src"]["original"],
            "ancho": p.get("width"),
            "alto": p.get("height"),
            "autor": p.get("photographer", ""),
            "pagina": p.get("url", ""),
            "descripcion": p.get("alt", "") or consulta,
            "licencia": "Pexels License (uso gratuito, comercial incluido, sin atribución obligatoria)",
        })
    return resultados


def buscar_pixabay(clave, consulta, orientacion, cantidad):
    params = {"key": clave, "q": consulta, "image_type": "photo", "safesearch": "true",
              "per_page": min(200, max(cantidad, 20))}
    if orientacion == "vertical":
        params["orientation"] = "vertical"
    elif orientacion == "horizontal":
        params["orientation"] = "horizontal"
    datos = pedir_json("https://pixabay.com/api/?" + urllib.parse.urlencode(params))
    resultados = []
    for h in (datos or {}).get("hits", []):
        resultados.append({
            "fuente": "pixabay",
            "id_fuente": str(h["id"]),
            "url_descarga": h.get("largeImageURL"),
            "ancho": h.get("imageWidth"),
            "alto": h.get("imageHeight"),
            "autor": h.get("user", ""),
            "pagina": h.get("pageURL", ""),
            "descripcion": h.get("tags", "") or consulta,
            "licencia": "Pixabay Content License (uso gratuito, comercial incluido)",
        })
    return resultados


def buscar_openverse(consulta, orientacion, cantidad, solo_sin_atribucion=False):
    """Openverse (WordPress/Creative Commons): sin clave. Límite anónimo aprox.
    20 peticiones/minuto y 200/día; 20 resultados por página."""
    resultados = []
    paginas = max(1, min(5, -(-cantidad // 20)))
    for pagina in range(1, paginas + 1):
        params = {"q": consulta, "page_size": 20, "page": pagina,
                  "size": "medium,large", "mature": "false"}
        if solo_sin_atribucion:
            params["license"] = "cc0,pdm"
        else:
            params["license_type"] = "commercial,modification"
        if orientacion == "vertical":
            params["aspect_ratio"] = "tall"
        elif orientacion == "horizontal":
            params["aspect_ratio"] = "wide"
        datos = pedir_json("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(params))
        time.sleep(3.2)  # respeta ~20 peticiones/minuto
        filas = (datos or {}).get("results", [])
        for h in filas:
            lic = (h.get("license") or "").lower()
            sin_atrib = lic in ("cc0", "pdm")
            resultados.append({
                "fuente": "openverse-" + (h.get("source") or "cc"),
                "id_fuente": str(h["id"]),
                "url_descarga": h.get("url"),
                "ancho": h.get("width"),
                "alto": h.get("height"),
                "autor": h.get("creator") or "",
                "pagina": h.get("foreign_landing_url") or "",
                "descripcion": h.get("title") or consulta,
                "licencia": f"CC {lic.upper()} {h.get('license_version') or ''}".strip()
                            + (" (sin atribución obligatoria)" if sin_atrib else " (requiere atribución)"),
                "atribucion": "" if sin_atrib else (h.get("attribution") or ""),
            })
        if len(filas) < 20 or len(resultados) >= cantidad:
            break
    return resultados


def formato(ancho, alto):
    if not ancho or not alto:
        return "desconocido"
    r = ancho / alto
    if r < 0.85:
        return "vertical"
    if r > 1.15:
        return "horizontal"
    return "cuadrada"


def main():
    ap = argparse.ArgumentParser(description="Descarga la biblioteca de imágenes agro.")
    ap.add_argument("--por-categoria", type=int, default=50)
    ap.add_argument("--categorias", default="", help="lista separada por comas (por defecto, todas)")
    ap.add_argument("--orientacion", choices=["todas", "vertical", "horizontal"], default="todas")
    ap.add_argument("--salida", default=os.path.join(AQUI, "biblioteca"))
    ap.add_argument("--solo-sin-atribucion", action="store_true",
                    help="en Openverse, solo fotos CC0 / dominio público (menos resultados)")
    ap.add_argument("--sin-openverse", action="store_true", help="no usar Openverse")
    args = ap.parse_args()

    clave_pexels = os.environ.get("PEXELS_API_KEY", "").strip()
    clave_pixabay = os.environ.get("PIXABAY_API_KEY", "").strip()
    usar_openverse = not args.sin_openverse
    if not (clave_pexels or clave_pixabay or usar_openverse):
        sys.exit("No hay ninguna fuente activa. Quita --sin-openverse o pon PIXABAY_API_KEY.")
    fuentes = [n for n, ok in (("Openverse", usar_openverse), ("Pixabay", clave_pixabay),
                               ("Pexels", clave_pexels)) if ok]
    print("Fuentes activas:", ", ".join(fuentes))

    with open(os.path.join(AQUI, "categorias.json"), encoding="utf-8") as f:
        categorias = json.load(f)
    if args.categorias:
        elegidas = [c.strip() for c in args.categorias.split(",") if c.strip()]
        faltan = [c for c in elegidas if c not in categorias]
        if faltan:
            sys.exit(f"Categorías desconocidas: {faltan}. Disponibles: {list(categorias)}")
        categorias = {c: categorias[c] for c in elegidas}

    os.makedirs(args.salida, exist_ok=True)
    ruta_indice = os.path.join(args.salida, "indice.json")
    indice = []
    if os.path.exists(ruta_indice):
        with open(ruta_indice, encoding="utf-8") as f:
            indice = json.load(f)
    vistos = {(i["fuente"], i["id_fuente"]) for i in indice}

    for cat, consultas in categorias.items():
        carpeta = os.path.join(args.salida, cat)
        os.makedirs(carpeta, exist_ok=True)
        ya = sum(1 for i in indice if i["categoria"] == cat)
        objetivo = args.por_categoria
        print(f"\n== {cat}: {ya} ya descargadas, objetivo {objetivo}")
        if ya >= objetivo:
            continue
        por_consulta = max(1, -(-(objetivo - ya) // len(consultas)))  # techo
        # Dos pasadas: primero reparto equitativo entre consultas, luego relleno.
        for pasada in (por_consulta, objetivo):
            for consulta in consultas:
                if ya >= objetivo:
                    break
                candidatos = []
                if clave_pixabay:
                    candidatos += buscar_pixabay(clave_pixabay, consulta, args.orientacion, pasada * 2)
                if usar_openverse and len(candidatos) < pasada * 2:
                    candidatos += buscar_openverse(consulta, args.orientacion, pasada * 2,
                                                   args.solo_sin_atribucion)
                if clave_pexels:
                    candidatos += buscar_pexels(clave_pexels, consulta, args.orientacion, pasada * 2)
                tomadas = 0
                for c in candidatos:
                    if ya >= objetivo or tomadas >= pasada:
                        break
                    clave = (c["fuente"], c["id_fuente"])
                    if clave in vistos or not c["url_descarga"]:
                        continue
                    slug = consulta.replace(" ", "-")
                    nombre = f"{cat}_{slug}_{c['fuente']}-{c['id_fuente']}.jpg"
                    destino = os.path.join(carpeta, nombre)
                    if descargar(c["url_descarga"], destino):
                        vistos.add(clave)
                        indice.append({
                            "archivo": f"{cat}/{nombre}",
                            "categoria": cat,
                            "busqueda": consulta,
                            "formato": formato(c["ancho"], c["alto"]),
                            **{k: v for k, v in c.items() if k != "url_descarga"},
                        })
                        ya += 1
                        tomadas += 1
                        print(f"  + {nombre}")
                time.sleep(0.4)
            # guarda tras cada pasada por si se corta
            with open(ruta_indice, "w", encoding="utf-8") as f:
                json.dump(indice, f, ensure_ascii=False, indent=1)
        print(f"   {cat}: {ya} imágenes")

    with open(ruta_indice, "w", encoding="utf-8") as f:
        json.dump(indice, f, ensure_ascii=False, indent=1)
    campos = ["archivo", "categoria", "busqueda", "formato", "ancho", "alto", "descripcion",
              "autor", "fuente", "id_fuente", "pagina", "licencia", "atribucion"]
    with open(os.path.join(args.salida, "indice.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(indice)
    print(f"\nListo: {len(indice)} imágenes en {args.salida}")
    print("Índices: biblioteca/indice.json y biblioteca/indice.csv")


if __name__ == "__main__":
    main()
