"""Evaluación empírica de pHash sobre imágenes benignas de Open Images.

Código desarrollado como parte del Trabajo Fin de Estudios del Grado en
Ingeniería Informática de la Universidad Internacional de La Rioja (UNIR).
Autor: LPM. Licencia: MIT.

Cómo leer el código, en el orden en que se usa:

* config.py            qué se mide y con qué parámetros (semilla, transformaciones, umbrales)
* datos.py             qué imágenes forman la muestra y cómo se calculan y guardan sus huellas
* transformaciones.py  las modificaciones que se aplican a las imágenes (experimento A)
* huellas.py           cálculo de la huella y de la distancia entre huellas
* modelos.py           lo que predice la teoría, para compararlo con lo observado
* experimentos.py      los experimentos y el análisis de sus resultados
* revision.py          revisión a ojo de los pares de imágenes con huellas muy parecidas
* figuras.py           las gráficas de la memoria
* __main__.py          las órdenes que se escriben en la terminal (python -m tfg ...)
"""
__version__ = "0.4.2"
