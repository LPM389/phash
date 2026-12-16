"""Figuras de la memoria.

Trabajo Fin de Estudios, Grado en Ingeniería Informática (UNIR).
Autor: LPM. Licencia: MIT.

En pocas palabras: cada función lee una tabla de resultados y dibuja una figura de
la memoria. Todas comparten colores y tipos de trazo, para que se distingan igual
en pantalla que en una impresión en gris.
"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from . import config, modelos

B = config.BITS
TINTA, TINTA2, REJILLA = "#0b0b0b", "#52514e", "#e4e3df"
# color, marcador y trazo distintos por serie: se distinguen también en gris
ESTILO = {
    "binomial": dict(color="#2a78d6", marker="o", linestyle="-"),
    "peso_fijo": dict(color="#eb6834", marker="s", linestyle="--"),
    "peso_fijo_dc": dict(color="#1baf7a", marker="^", linestyle=":"),
}
AZULES = ["#86b6ef", "#5598e7", "#2a78d6", "#1c5cab", "#0d366b"]
OBS = "#52514e"

# Estilo común de todas las figuras: tipo de letra, rejilla y ejes
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TINTA2, "axes.labelcolor": TINTA,
    "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "xtick.color": TINTA2, "ytick.color": TINTA2, "text.color": TINTA,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": REJILLA,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 200,
    "figure.facecolor": "white", "axes.facecolor": "white", "lines.linewidth": 1.4, "lines.markersize": 4,
})


# Guarda la figura en un fichero; si se indica, coloca debajo una leyenda común a los paneles
def _guardar(fig, ruta, leyenda_de=None):
    if leyenda_de is not None:
        marcas, nombres = leyenda_de.get_legend_handles_labels()
        fig.legend(marcas, nombres, loc="lower center", ncol=len(nombres), fontsize=7.5)
        fig.tight_layout(rect=(0, 0.07, 1, 1))
    else:
        fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)
    print(f"  {ruta}")


# Distancias a las que un modelo da probabilidad mayor que cero, junto con esa probabilidad
def _soporte(modelo):
    p = np.array([float(x) for x in modelos.pmf(modelo)])
    d = np.arange(B + 1)
    return d[p > 0], p[p > 0]


def figura_modelos(dir_fig):
    """Distribución de la distancia según cada modelo de referencia."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.1))
    for m, nombre in modelos.NOMBRES.items():
        d, p = _soporte(m)
        a1.plot(d, p, label=nombre, **ESTILO[m])
        u = np.array(config.UMBRALES)
        a2.plot(u, [modelos.cola(m, int(t)) for t in u], label=nombre, **ESTILO[m])
    a1.set(xlim=(12, 52), xlabel="Distancia de Hamming d (bits)", ylabel="P(distancia = d)",
           title="Distribución completa")
    a2.set(yscale="log", xlabel="Umbral t (bits)", ylabel="P(distancia ≤ t)", title="Cola inferior")
    a2.set_xticks(config.UMBRALES)
    _guardar(fig, Path(dir_fig) / "fig_modelos.png", a1)


# Figura del experimento B. Izquierda: histograma observado y los tres modelos.
# Derecha: proporción de pares por debajo de cada umbral (la cola inferior)
def figura_distribucion(dir_res, dir_fig):
    histo = np.array([int(r["pares"]) for r in csv.DictReader(open(Path(dir_res) / "exp_b_histograma.csv"))])
    pares = histo.sum()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.1))
    d = np.arange(B + 1)
    a1.bar(d[histo > 0], histo[histo > 0] / pares, width=1.2, color="#c9c8c2")
    for m, nombre in modelos.NOMBRES.items():
        dm, pm = _soporte(m)
        a1.plot(dm, pm, label=nombre, **{**ESTILO[m], "linewidth": 1.0, "markersize": 3})
    a1.set(xlim=(10, 54), xlabel="Distancia de Hamming d (bits)", ylabel="Proporción de pares",
           title="Distribución entre imágenes distintas")
    u = np.array(config.UMBRALES)
    acum = np.array([histo[: t + 1].sum() for t in u]) / pares
    for m, nombre in modelos.NOMBRES.items():
        a2.plot(u, [modelos.cola(m, int(t)) for t in u], label=nombre, **ESTILO[m])
    visto = acum > 0
    a2.plot(u[visto], acum[visto], color=OBS, marker="D", linestyle="-", linewidth=1.8, markersize=5)
    a1.plot([], [], color=OBS, marker="D", linestyle="-", linewidth=1.8, markersize=5, label="Observado")
    a2.axhline(1 / pares, color=TINTA2, linewidth=0.8, linestyle=(0, (1, 2)))
    a2.annotate("1 par", (u[-1], 1 / pares), ha="right", va="bottom", fontsize=7, color=TINTA2)
    a2.set(yscale="log", xlabel="Umbral t (bits)", ylabel="Proporción de pares con d ≤ t",
           title="Cola inferior")
    a2.set_xticks(config.UMBRALES)
    _guardar(fig, Path(dir_fig) / "fig_exp_b.png", a1)


# Figura del experimento A: un panel por familia de transformaciones, con el porcentaje
# de versiones que no se reconocerían según el umbral
def figura_robustez(dir_res, dir_fig):
    filas = list(csv.DictReader(open(Path(dir_res) / "exp_a_resumen.csv", encoding="utf-8")))
    fig, ejes = plt.subplots(2, 2, figsize=(7.2, 5.4), sharex=True, sharey=True)
    for eje, familia in zip(ejes.ravel(), config.ETIQUETAS_FAMILIA):
        grupo = [r for r in filas if r["familia"] == familia]
        marcas = ["o", "s", "^", "D", "v"]
        for k, r in enumerate(grupo):
            y = [100 * float(r[f"no_detectada_t{u}"]) for u in config.UMBRALES]
            eje.plot(config.UMBRALES, y, color=AZULES[k], marker=marcas[k], label=str(r["parametro"]))
        eje.set(title=config.ETIQUETAS_FAMILIA[familia], ylim=(-2, 102))
        eje.set_xticks(config.UMBRALES)
        eje.legend(fontsize=7, ncol=2, loc="best")
    for eje in ejes[-1]:
        eje.set_xlabel("Umbral t (bits)")
    for eje in ejes[:, 0]:
        eje.set_ylabel("Versiones no reconocidas (%)")
    _guardar(fig, Path(dir_fig) / "fig_exp_a.png")


# Figura con la proporción de imágenes en las que vale 1 cada posición de la huella
def figura_bits(dir_res, dir_fig):
    p = [float(r["proporcion_unos"]) for r in csv.DictReader(open(Path(dir_res) / "exp_b_bits.csv"))]
    fig, eje = plt.subplots(figsize=(7.2, 2.6))
    eje.bar(range(B), p, width=0.7, color="#2a78d6")
    eje.axhline(0.5, color=TINTA2, linewidth=0.8, linestyle="--")
    eje.set(xlabel="Posición del bit en la huella (0 = coeficiente DC)", ylabel="Proporción de unos",
            ylim=(0, 1.02), xlim=(-1, B))
    eje.set_xticks(range(0, B, 8))
    _guardar(fig, Path(dir_fig) / "fig_bits.png")


# Genera todas las figuras para las que ya existen resultados
def todas(dir_res):
    dir_fig = Path(dir_res) / "figuras"
    dir_fig.mkdir(parents=True, exist_ok=True)
    figura_modelos(dir_fig)
    if (Path(dir_res) / "exp_b_histograma.csv").exists():
        figura_distribucion(dir_res, dir_fig)
        figura_bits(dir_res, dir_fig)
    if (Path(dir_res) / "exp_a_resumen.csv").exists():
        figura_robustez(dir_res, dir_fig)
