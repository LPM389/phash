"""Punto de entrada: python -m tfg <orden>.

Trabajo Fin de Estudios, Grado en Ingeniería Informática (UNIR).
Autor: LPM. Licencia: MIT.

Cada orden ejecuta un paso del estudio. «todo» los encadena (elegir la muestra,
calcular las huellas y analizar); «analisis» repite solo el análisis, sin descargar.
"""
import argparse

from . import config, datos, experimentos, figuras, modelos, revision


def main():
    # Paso 1: definir las órdenes disponibles y sus opciones
    p = argparse.ArgumentParser(prog="python -m tfg", description=__doc__)
    p.add_argument("--datos", default="datos", help="carpeta de datos (por defecto: datos)")
    p.add_argument("--resultados", default="resultados", help="carpeta de resultados")
    s = p.add_subparsers(dest="orden", required=True)
    a = s.add_parser("muestra", help="elige las imágenes de la muestra")
    a.add_argument("--n", type=int, required=True)
    a.add_argument("--particiones", nargs="+", default=list(config.PARTICIONES))
    a.add_argument("--carpeta", help="usar imágenes de una carpeta local en lugar de Open Images")
    a = s.add_parser("huellas", help="descarga cada imagen y calcula sus huellas")
    a.add_argument("--n-robustez", type=int, help="imágenes a las que se aplican las transformaciones")
    a.add_argument("--procesos", type=int)
    s.add_parser("robustez", help="experimento A")
    s.add_parser("colisiones", help="experimento B")
    s.add_parser("volteo", help="comprobación del bit 8 con las imágenes volteadas verticalmente")
    s.add_parser("bits", help="posiciones de la huella que se apartan del modelo y relaciones entre ellas")
    s.add_parser("revision", help="prepara la página para revisar a ojo los pares cercanos")
    s.add_parser("contraste", help="comparación con los modelos, incertidumbre, figuras y resumen")
    s.add_parser("analisis", help="todos los experimentos y análisis a partir de las huellas ya calculadas")
    s.add_parser("modelos", help="imprime la tabla de los modelos de referencia")
    a = s.add_parser("todo", help="muestra + huellas + experimentos + contraste")
    a.add_argument("--n", type=int, required=True)
    a.add_argument("--n-robustez", type=int)
    a.add_argument("--procesos", type=int)
    a.add_argument("--particiones", nargs="+", default=list(config.PARTICIONES))
    a.add_argument("--carpeta")
    x = p.parse_args()

    # Paso 2: agrupar los pasos del análisis para poder encadenarlos
    def analizar():
        experimentos.registrar_entorno(x.resultados)
        experimentos.contraste(x.resultados)
        experimentos.incertidumbre(x.resultados)
        experimentos.licencias(x.datos, x.resultados)
        experimentos.tiempos(x.datos, x.resultados)
        figuras.todas(x.resultados)
        experimentos.resumen_md(x.resultados)

    def analisis():
        experimentos.robustez(x.datos, x.resultados)
        experimentos.colisiones(x.datos, x.resultados)
        experimentos.volteo(x.datos, x.resultados)
        experimentos.bits(x.datos, x.resultados)
        revision.preparar(x.resultados)
        analizar()

    # Paso 3: ejecutar la orden pedida
    if x.orden == "muestra":
        datos.preparar_muestra(x.n, x.datos, x.particiones, x.carpeta)
    elif x.orden == "huellas":
        datos.calcular_huellas(x.datos, x.n_robustez, x.procesos)
    elif x.orden == "robustez":
        experimentos.robustez(x.datos, x.resultados)
    elif x.orden == "colisiones":
        experimentos.colisiones(x.datos, x.resultados)
    elif x.orden == "volteo":
        experimentos.volteo(x.datos, x.resultados)
    elif x.orden == "bits":
        experimentos.bits(x.datos, x.resultados)
    elif x.orden == "revision":
        revision.preparar(x.resultados)
    elif x.orden == "contraste":
        analizar()
    elif x.orden == "analisis":
        analisis()
    elif x.orden == "modelos":
        print("umbral  " + "  ".join(f"{n:>32}" for n in modelos.NOMBRES.values()))
        for u in config.UMBRALES:
            print(f"{u:>6}  " + "  ".join(f"{modelos.cola(m, u):>32.4e}" for m in modelos.NOMBRES))
    elif x.orden == "todo":
        datos.preparar_muestra(x.n, x.datos, x.particiones, x.carpeta)
        datos.calcular_huellas(x.datos, x.n_robustez, x.procesos)
        analisis()


if __name__ == "__main__":
    main()
