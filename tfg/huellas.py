"""Cálculo de huellas pHash y distancias de Hamming.

Trabajo Fin de Estudios, Grado en Ingeniería Informática (UNIR).
Autor: LPM. Licencia: MIT.

En pocas palabras: aquí se calcula la huella de una imagen y se cuenta en cuántos
bits difieren dos huellas (distancia de Hamming). Las huellas se guardan como
texto hexadecimal y se convierten a números para poder comparar millones a la vez.

La huella se calcula con la función phash de la librería ImageHash
(J. Buchner, licencia BSD de dos cláusulas), sin modificarla.
"""
import imagehash
import numpy as np

from . import config


def phash_hex(img, tam=config.TAM_HASH):
    """Huella pHash como cadena hexadecimal (16 caracteres para 64 bits)."""
    return str(imagehash.phash(img, hash_size=tam, highfreq_factor=config.FACTOR_ALTAS))


def a_uint64(hexes):
    """Convierte una lista de huellas hexadecimales de 64 bits en un vector uint64."""
    return np.array([int(h, 16) for h in hexes], dtype=np.uint64)


def a_palabras(hexes):
    """Matriz (n, k) de uint64 para huellas de 64 * k bits (la auxiliar de 256 bits da k = 4)."""
    k = len(hexes[0]) // 16
    crudo = np.frombuffer(b"".join(bytes.fromhex(h) for h in hexes), dtype=np.uint64)
    return crudo.reshape(len(hexes), k)


def a_bits(hexes, bits):
    """Matriz (n, bits) de 0/1; la columna 0 es el bit más significativo."""
    n_bytes = bits // 8
    crudo = np.frombuffer(b"".join(bytes.fromhex(h) for h in hexes), dtype=np.uint8)
    return np.unpackbits(crudo.reshape(len(hexes), n_bytes), axis=1)


_TABLA = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)


def contar_bits(x):
    """Número de bits a 1 de cada elemento de un array uint64."""
    # NumPy 2 trae esta operación; con versiones anteriores se usa una tabla con los 256 valores de un byte
    if hasattr(np, "bitwise_count"):
        return np.bitwise_count(x)
    v = np.ascontiguousarray(x).view(np.uint8).reshape(x.shape + (8,))
    return _TABLA[v].sum(axis=-1, dtype=np.uint8)


def distancia_hex(a, b):
    """Distancia de Hamming entre dos huellas hexadecimales de la misma longitud."""
    return bin(int(a, 16) ^ int(b, 16)).count("1")
