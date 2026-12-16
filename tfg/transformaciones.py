"""Transformaciones del experimento A (robustez).

Trabajo Fin de Estudios, Grado en Ingeniería Informática (UNIR).
Autor: LPM. Licencia: MIT.

En pocas palabras: cada función toma una imagen y devuelve una versión modificada
(más comprimida, recortada, de otro tamaño o con ruido) que una persona seguiría
reconociendo como la misma. El experimento A mide cuánto cambia la huella con cada una.

Todas reciben y devuelven una imagen PIL en modo RGB.
"""
import hashlib
import io

import numpy as np
from PIL import Image

from . import config

LANCZOS = Image.Resampling.LANCZOS


def jpeg(img, calidad):
    """Recomprime en JPEG con la calidad indicada (resto de opciones por defecto de Pillow)."""
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=int(calidad))
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def recorte(img, fraccion):
    """Elimina la misma fracción del ancho y del alto por cada uno de los cuatro lados."""
    w, h = img.size
    dx, dy = round(w * fraccion), round(h * fraccion)
    return img.crop((dx, dy, w - dx, h - dy))


def escala(img, factor):
    """Cambia el tamaño manteniendo la proporción, con remuestreo Lanczos."""
    w, h = img.size
    return img.resize((max(1, round(w * factor)), max(1, round(h * factor))), LANCZOS)


def ruido(img, sigma, id_imagen):
    """Suma ruido gaussiano independiente por píxel y canal y satura a [0, 255].

    El generador se inicializa con el identificador de la imagen y la semilla
    global, así que el resultado es el mismo en cada ejecución.
    """
    # Paso 1: semilla propia de esta imagen y de este nivel de ruido, para poder repetir el resultado
    clave = f"{config.SEMILLA}:{id_imagen}:{sigma}".encode()
    semilla = int.from_bytes(hashlib.sha256(clave).digest()[:8], "big")
    rng = np.random.default_rng(semilla)
    # Paso 2: sumar a cada píxel un valor al azar y recortar al rango válido (de 0 a 255)
    a = np.asarray(img, dtype=np.float32)
    a = a + rng.normal(0.0, float(sigma), a.shape).astype(np.float32)
    return Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8), "RGB")


def volteo_vertical(img):
    """Imagen volteada de arriba abajo.

    No es una transformación del experimento A: se usa solo para comprobar la
    conjetura sobre el bit 8 de la huella (parte superior más clara que la
    inferior en la mayoría de las fotografías).
    """
    return img.transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def aplicar(img, nombre, id_imagen):
    # Busca a qué transformación corresponde el nombre (por ejemplo, «jpeg_30») y la aplica
    familia, parametro = config.TRANSFORMACIONES[nombre]
    if familia == "jpeg":
        return jpeg(img, parametro)
    if familia == "recorte":
        return recorte(img, parametro)
    if familia == "escala":
        return escala(img, parametro)
    if familia == "ruido":
        return ruido(img, parametro, id_imagen)
    raise ValueError(nombre)
