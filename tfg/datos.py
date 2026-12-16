"""Selección de la muestra y cálculo de las huellas de cada imagen.

Trabajo Fin de Estudios, Grado en Ingeniería Informática (UNIR).
Autor: LPM. Licencia: MIT.

Las imágenes no se guardan: cada una se descarga, se le calculan el SHA-256 y
las huellas, y se descarta. En disco solo quedan identificadores y huellas.

En pocas palabras, el módulo hace dos cosas:

1. Elegir qué imágenes forman la muestra (preparar_muestra).
2. Descargar cada imagen, calcular sus huellas y anotarlas en datos/huellas.csv
   (calcular_huellas). Es la parte lenta; se puede cortar y reanudar sin perder nada.
"""
import csv
import hashlib
import io
import multiprocessing as mp
import random
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

from . import __version__, config, huellas, transformaciones

CAMPOS_MUESTRA = ["orden", "id", "particion", "licencia", "url_original"]
# h_volteo: huella de la imagen volteada verticalmente (todas las imágenes).
CAMPOS_HUELLAS = (["orden", "id", "particion", "sha256", "ancho", "alto", "peso", "h_orig", "h_aux", "h_volteo"]
                  + [f"h_{t}" for t in config.TRANSFORMACIONES])
# Una fila por sesión de cálculo de huellas (una ejecución interrumpida y
# reanudada deja varias); sirve para informar del tiempo empleado.
CAMPOS_TIEMPOS = ["inicio", "fin", "segundos", "procesos", "pendientes", "correctas", "con_transformaciones",
                  "errores", "img_por_s", "completa", "versiones"]
AGENTE = {"User-Agent": "tfg-phash/0.2 (TFG UNIR; uso academico)"}


# Descarga una dirección de internet. Si falla, espera un poco y lo vuelve a intentar (hasta 4 veces).
# Devuelve el contenido o, si se indica un destino, lo guarda en ese fichero.
def _descargar(url, destino=None, intentos=4):
    ultimo = None
    for i in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=60) as r:
                if destino is None:
                    return r.read()
                with open(destino, "wb") as f:
                    while True:
                        bloque = r.read(1 << 20)
                        if not bloque:
                            break
                        f.write(bloque)
                return None
        except Exception as e:  # red: se reintenta
            ultimo = e
            time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"No se pudo descargar {url}: {ultimo}")


# --- 1. Muestra --------------------------------------------------------------

def preparar_muestra(n, dir_datos, particiones=config.PARTICIONES, carpeta=None):
    """Elige n imágenes al azar (semilla fija) y escribe datos/muestra.csv.

    Se baraja la lista completa y ordenada de identificadores y se toman los n
    primeros, de modo que una muestra pequeña es siempre el comienzo de una
    mayor obtenida con la misma semilla.
    """
    dir_datos = Path(dir_datos)
    dir_datos.mkdir(parents=True, exist_ok=True)
    # Paso 1: reunir la lista completa de imágenes disponibles (de una carpeta local o de Open Images)
    filas = []
    if carpeta:  # imágenes locales (pruebas o descarga hecha por otra vía)
        for p in sorted(Path(carpeta).rglob("*")):
            if p.suffix.lower() in (".jpg", ".jpeg", ".png"):
                filas.append({"id": p.stem, "particion": "local", "licencia": "", "url_original": str(p.resolve())})
    else:
        for part in particiones:
            destino = dir_datos / f"lista_{part}.csv"
            if not destino.exists():
                print(f"Descargando la lista de identificadores de '{part}'...")
                _descargar(config.URL_LISTAS[part], destino)
            with open(destino, newline="", encoding="utf-8") as f:
                for fila in csv.DictReader(f):
                    filas.append({"id": fila["ImageID"], "particion": part,
                                  "licencia": fila.get("License", ""),
                                  "url_original": fila.get("OriginalURL", "")})
    # Paso 2: ordenar la lista y barajarla con la semilla fija, para que el resultado sea siempre el mismo
    filas.sort(key=lambda r: (r["particion"], r["id"]))
    random.Random(config.SEMILLA).shuffle(filas)
    # Paso 3: quedarse con las n primeras y escribirlas en muestra.csv
    if n > len(filas):
        raise SystemExit(f"Se piden {n} imágenes y solo hay {len(filas)} disponibles.")
    with open(dir_datos / "muestra.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_MUESTRA)
        w.writeheader()
        for i, fila in enumerate(filas[:n]):
            w.writerow({"orden": i, **fila})
    print(f"Muestra de {n} imágenes (de {len(filas)} disponibles) en {dir_datos / 'muestra.csv'}")


# --- 2. Huellas --------------------------------------------------------------

def _procesar(tarea):
    """Trabajo de un proceso: obtiene la imagen y devuelve su fila de huellas."""
    fila, con_transformaciones = tarea
    try:
        # Paso 1: obtener el fichero de la imagen (del disco o descargándolo)
        if fila["particion"] == "local":
            datos = Path(fila["url_original"]).read_bytes()
        else:
            datos = _descargar(config.URL_IMAGEN.format(particion=fila["particion"], id=fila["id"]))
        # Paso 2: abrir la imagen y calcular sus huellas: la de 64 bits, la auxiliar de 256 bits y la de la
        # imagen volteada. El SHA-256 del fichero sirve para detectar duplicados exactos
        img = Image.open(io.BytesIO(datos)).convert("RGB")
        h = huellas.phash_hex(img)
        salida = {"orden": fila["orden"], "id": fila["id"], "particion": fila["particion"],
                  "sha256": hashlib.sha256(datos).hexdigest(), "ancho": img.width, "alto": img.height,
                  "peso": bin(int(h, 16)).count("1"), "h_orig": h,
                  "h_aux": huellas.phash_hex(img, config.TAM_HASH_AUX),
                  "h_volteo": huellas.phash_hex(transformaciones.volteo_vertical(img))}
        # Paso 3: si la imagen entra en el experimento A, la huella de cada una de sus versiones transformadas
        for t in config.TRANSFORMACIONES:
            salida[f"h_{t}"] = (huellas.phash_hex(transformaciones.aplicar(img, t, fila["id"]))
                                if con_transformaciones else "")
        return salida, None
    except Exception as e:
        # Si algo falla (descarga, fichero dañado...), se devuelve el error para anotarlo; la imagen no se sustituye
        return None, {"orden": fila["orden"], "id": fila["id"], "error": f"{type(e).__name__}: {e}"}


def calcular_huellas(dir_datos, n_robustez=None, procesos=None):
    """Recorre la muestra y escribe datos/huellas.csv. Se puede interrumpir y reanudar.

    n_robustez: número de imágenes (las primeras de la muestra) a las que se
    aplican además las transformaciones del experimento A. Por defecto, todas.
    """
    dir_datos = Path(dir_datos)
    # Paso 1: ver qué imágenes de la muestra faltan por procesar (así se puede reanudar una ejecución cortada)
    muestra = list(csv.DictReader(open(dir_datos / "muestra.csv", newline="", encoding="utf-8")))
    ruta, ruta_err = dir_datos / "huellas.csv", dir_datos / "errores.csv"
    hechas = _preparar_reanudacion(ruta)
    pendientes = [(r, n_robustez is None or int(r["orden"]) < n_robustez)
                  for r in muestra if r["id"] not in hechas]
    print(f"{len(hechas)} imágenes ya procesadas; quedan {len(pendientes)}.")
    if not pendientes:
        return
    # Paso 2: preparar los ficheros de salida y el registro de tiempos de esta sesión
    nuevo, nuevo_err = not ruta.exists(), not ruta_err.exists()
    procesos = procesos or max(2, (mp.cpu_count() or 2) * 2)
    inicio, t0, ok, con_tr, mal, completa = time.strftime("%Y-%m-%d %H:%M:%S"), time.time(), 0, 0, 0, False
    primera_tr = f"h_{next(iter(config.TRANSFORMACIONES))}"
    ruta_t, en_curso = dir_datos / "tiempos.csv", dir_datos / "tiempos_en_curso.csv"
    if en_curso.exists():  # la sesión anterior se cortó sin poder anotarse: se recupera su último registro
        with open(en_curso, newline="", encoding="utf-8") as f:
            cortadas = list(csv.DictReader(f))
        _escribir_sesiones(ruta_t, cortadas, "a")
        en_curso.unlink()

    def sesion():
        seg = time.time() - t0
        return {"inicio": inicio, "fin": time.strftime("%Y-%m-%d %H:%M:%S"), "segundos": f"{seg:.1f}",
                "procesos": procesos, "pendientes": len(pendientes), "correctas": ok, "con_transformaciones": con_tr,
                "errores": mal, "img_por_s": f"{(ok + mal) / max(seg, 1e-9):.2f}",
                "completa": "si" if completa else "no", "versiones": _versiones()}

    try:
        # Paso 3: repartir las imágenes entre varios procesos y anotar cada resultado según llega
        with open(ruta, "a", newline="", encoding="utf-8") as f, \
                open(ruta_err, "a", newline="", encoding="utf-8") as fe, \
                mp.Pool(procesos) as pool:
            w = csv.DictWriter(f, fieldnames=CAMPOS_HUELLAS)
            we = csv.DictWriter(fe, fieldnames=["orden", "id", "error"])
            if nuevo:
                w.writeheader()
            if nuevo_err:
                we.writeheader()
            for salida, error in pool.imap_unordered(_procesar, pendientes, chunksize=4):
                if salida:
                    w.writerow(salida)
                    ok += 1
                    con_tr += bool(salida[primera_tr])
                else:
                    we.writerow(error)
                    mal += 1
                # Cada 200 imágenes se asegura en disco lo escrito y se muestra el avance
                if (ok + mal) % 200 == 0:
                    f.flush()
                    fe.flush()
                    _escribir_sesiones(en_curso, [sesion()], "w")
                    ritmo = (ok + mal) / (time.time() - t0)
                    resto = (len(pendientes) - ok - mal) / max(ritmo, 1e-9) / 60
                    print(f"  {ok + mal}/{len(pendientes)}  ({ritmo:.1f} img/s, faltan ~{resto:.0f} min, {mal} errores)",
                          flush=True)
        completa = True
    finally:  # la sesión se anota también si se interrumpe (Ctrl+C)
        _escribir_sesiones(ruta_t, [sesion()], "a")
        if en_curso.exists():
            en_curso.unlink()
    print(f"Hecho: {ok} correctas y {mal} con error (ver {ruta_err}).")
    if mal:
        print("  Las imágenes con error no quedan anotadas como hechas: al volver a lanzar la misma orden "
              "se reintentan solo esas.")


def _preparar_reanudacion(ruta):
    """Deja huellas.csv listo para seguir añadiendo filas y devuelve los ids ya hechos.

    * Si el fichero es de una versión anterior del programa (otras columnas),
      se aparta con otro nombre y se empieza de nuevo: no se mezclan filas
      calculadas con versiones distintas.
    * Si la última línea quedó a medias (proceso matado o corte de corriente a
      mitad de escritura), se descarta; esa imagen se vuelve a procesar.
    """
    if not ruta.exists():
        return set()
    with open(ruta, newline="", encoding="utf-8") as f:
        cabecera = f.readline().rstrip("\r\n")
    if cabecera != ",".join(CAMPOS_HUELLAS):
        copia = ruta.with_name(f"huellas_anterior_{time.strftime('%Y%m%d_%H%M%S')}.csv")
        ruta.rename(copia)
        print(f"{ruta.name} es de una versión anterior del programa: se conserva como {copia.name} "
              "y las huellas se calculan de nuevo desde el principio.")
        return set()
    crudo = ruta.read_bytes()
    if not crudo.endswith(b"\n"):
        with open(ruta, "rb+") as f:
            f.truncate(crudo.rfind(b"\n") + 1)
        print(f"Se ha descartado una última línea incompleta de {ruta.name}; esa imagen se repite.")
    with open(ruta, newline="", encoding="utf-8") as f:
        return {r["id"] for r in csv.DictReader(f)}


# Texto con las versiones de Python y de las librerías, para dejar constancia en el registro de tiempos
def _versiones():
    import imagehash, numpy, PIL, scipy
    return (f"python {sys.version.split()[0]}; numpy {numpy.__version__}; pillow {PIL.__version__}; "
            f"scipy {scipy.__version__}; imagehash {imagehash.__version__}; tfg {__version__}")


def _escribir_sesiones(ruta, sesiones, modo):
    """Añade (modo "a") o reescribe (modo "w") filas de sesión en un fichero de tiempos.

    tiempos_en_curso.csv se reescribe cada 200 imágenes con el estado de la
    sesión en marcha; si el proceso muere sin poder cerrar (kill -9, corte de
    corriente), la siguiente ejecución lo pasa a tiempos.csv.
    """
    cabecera = modo == "w" or not ruta.exists()
    with open(ruta, modo, newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_TIEMPOS)
        if cabecera:
            w.writeheader()
        w.writerows(sesiones)


def leer_huellas(dir_datos):
    """Filas de huellas.csv ordenadas por su posición en la muestra.

    Se ignora una fila final incompleta (ejecución cortada y no reanudada).
    """
    ruta = Path(dir_datos) / "huellas.csv"
    with open(ruta, newline="", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    if filas and not ruta.read_bytes().endswith(b"\n"):
        filas.pop()
    filas.sort(key=lambda r: int(r["orden"]))
    return filas


def leer_tiempos(dir_datos):
    """Sesiones de cálculo de huellas anotadas en tiempos.csv (lista vacía si no existe)."""
    ruta = Path(dir_datos) / "tiempos.csv"
    if not ruta.exists():
        return []
    with open(ruta, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
