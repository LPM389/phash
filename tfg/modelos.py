"""Modelos de referencia para la distancia entre huellas no relacionadas.

Trabajo Fin de Estudios, Grado en Ingeniería Informática (UNIR).
Autor: LPM. Licencia: MIT.

En pocas palabras: cada modelo responde a la pregunta «si dos imágenes no tienen
nada que ver, ¿con qué probabilidad sus huellas difieren en d bits?». El programa
compara después esas probabilidades con lo que se observa en imágenes reales.

Tres modelos, todos para huellas de n = 64 bits:

* binomial: cada bit es independiente y vale 1 con probabilidad 1/2.
  La distancia d sigue una B(64, 1/2).
* peso fijo: cada huella tiene exactamente n/2 unos (consecuencia de comparar
  con la mediana) y, por lo demás, todas las colocaciones son igual de
  probables. La distancia solo toma valores pares, d = 2k, con
  P(d = 2k) = C(32, k)^2 / C(64, 32).
* peso fijo con bit DC constante: igual que el anterior, pero el primer bit
  vale siempre 1, de modo que quedan 63 posiciones con 31 unos.
  P(d = 2k) = C(32, k) * C(31, k) / C(63, 31).

Se usa aritmética entera exacta (math.comb) y solo se pasa a coma flotante al
final, para no perder precisión en las colas.
"""
from fractions import Fraction
from math import comb

NOMBRES = {
    "binomial": "Binomial B(64, 1/2)",
    "peso_fijo": "Peso fijo (32 unos)",
    "peso_fijo_dc": "Peso fijo con bit DC constante",
}


def pmf(modelo, n=64):
    """Lista p[d] para d = 0..n con la probabilidad exacta de cada distancia."""
    m = n // 2
    # Modelo 1: cada bit sale a cara o cruz, sin relación con los demás
    if modelo == "binomial":
        return [Fraction(comb(n, d), 2 ** n) for d in range(n + 1)]
    p = [Fraction(0)] * (n + 1)
    # Modelo 2: toda huella tiene exactamente 32 unos; por eso la distancia siempre es par
    if modelo == "peso_fijo":
        total = comb(n, m)
        for k in range(m + 1):
            p[2 * k] = Fraction(comb(m, k) ** 2, total)
        return p
    # Modelo 3: además, el primer bit vale siempre 1; quedan 31 unos para 63 posiciones
    if modelo == "peso_fijo_dc":
        total = comb(n - 1, m - 1)
        for k in range(m):
            p[2 * k] = Fraction(comb(m, k) * comb(m - 1, k), total)
        return p
    raise ValueError(modelo)


def cola(modelo, t, n=64):
    """P(d <= t): probabilidad de que un par no relacionado quede bajo el umbral."""
    return float(sum(pmf(modelo, n)[: t + 1]))


def media_y_desviacion(modelo, n=64):
    p = pmf(modelo, n)
    mu = sum(d * q for d, q in enumerate(p))
    var = sum(d * d * q for d, q in enumerate(p)) - mu * mu
    return float(mu), float(var) ** 0.5
