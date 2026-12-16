# Evaluación empírica de pHash sobre imágenes benignas

Código del Trabajo Fin de Estudios «Análisis técnico y evaluación empírica del
hashing perceptual en client-side scanning», Grado en Ingeniería Informática,
Universidad Internacional de La Rioja (UNIR). Autor: LPM.

Mide tres cosas sobre pHash (64 bits, librería ImageHash 4.3.2) con imágenes de
Open Images:

- **Experimento A (robustez):** cuánto cambia la huella de una imagen al
  recomprimirla, recortarla, reescalarla o añadirle ruido.
- **Experimento B (colisiones):** cómo se reparten las distancias de Hamming
  entre todos los pares de imágenes distintas.
- **Contraste:** cuánto se aparta lo observado de tres modelos de referencia
  (binomial, peso fijo y peso fijo con el bit DC constante).

No se guarda ninguna imagen: cada una se descarga, se calculan su SHA-256 y sus
huellas, y se descarta.

## Instalación

Hace falta Python 3.9 o posterior (probado con 3.9 y 3.13).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover tests      # debe terminar en OK
```

`requirements.txt` solo fija la versión de ImageHash, que define el algoritmo
evaluado. Para repetir el experimento con exactamente las mismas versiones con
las que se obtuvieron los resultados (Python 3.9 a 3.12), instala en su lugar
`pip install -r requirements-exactos.txt`.

## Uso

Prueba piloto con 5.000 imágenes (unos minutos):

```bash
python -m tfg todo --n 5000
```

Ejecución completa, con las transformaciones solo en las primeras 20.000:

```bash
python -u -m tfg todo --n 100000 --n-robustez 20000
```

Es una ejecución larga. En macOS conviene lanzarla con `caffeinate -i` delante
para que el equipo no entre en reposo. Se puede interrumpir con Ctrl+C y
reanudar con la misma orden: las imágenes ya anotadas no se repiten, las que
dieron error se reintentan y, si el proceso murió a mitad de una escritura, la
línea incompleta se descarta.

`todo` encadena estos pasos, que también se pueden lanzar por separado:

| Orden | Qué hace | Salida |
|---|---|---|
| `muestra --n N` | Descarga las listas de identificadores y elige N con semilla fija | `datos/muestra.csv` |
| `huellas` | Descarga cada imagen y calcula sus huellas | `datos/huellas.csv`, `datos/errores.csv`, `datos/tiempos.csv` |
| `robustez` | Experimento A | `resultados/exp_a_*.csv` |
| `colisiones` | Experimento B: histograma de distancias, pares cercanos, en cuántos de ellos aparece cada imagen (`exp_b_concentracion.json`) y recuento por grupos de imágenes | `resultados/exp_b_*` |
| `volteo` | Compara cada huella con la de la imagen volteada verticalmente (posición 8) | `resultados/exp_volteo_*` |
| `bits` | Posiciones de la huella que se apartan del modelo y relaciones entre posiciones | `resultados/exp_bits_*` |
| `revision` | Selecciona los pares cercanos que se revisan a ojo y genera la página para hacerlo | `resultados/revision/` |
| `contraste` | Comparación con los modelos, incertidumbre, licencias, tiempos, figuras y resumen | `resultados/contraste.csv`, `resultados/exp_b_incertidumbre.csv`, `resultados/exp_b_submuestras.csv`, `resultados/exp_b_bloques.csv`, `resultados/licencias.csv`, `resultados/tiempos.json`, `resultados/figuras/`, `resultados/RESUMEN.md` |
| `analisis` | Todo lo anterior desde `robustez`, sin volver a descargar nada | — |
| `modelos` | Imprime la tabla teórica | — |

### Contraste con los modelos

Para cada umbral, `contraste.csv` da los pares observados, los que predice
cada modelo y el cociente entre ambos: cuántas veces más pares cercanos hay de
los que el modelo espera. El cociente solo se calcula donde el modelo espera
al menos un par en la muestra; por debajo quedan los recuentos, sin cociente.

### Revisión visual de los pares cercanos

Un par de imágenes con huellas a 10 bits o menos puede ser la misma
fotografía en dos ficheros (casi duplicado) o dos imágenes distintas. La
huella auxiliar de 256 bits marca los candidatos, pero la decisión se toma
mirando las imágenes:

1. `python -m tfg analisis` (o `revision`) deja en `resultados/revision/` la
   selección (`revision_pares.csv`) y la página `revision.html`. De cada
   estrato (distancia y marca) se revisan todos los pares si no pasan de 400
   y, si pasan, 400 elegidos al azar.
2. Se abre `revision.html` en el navegador. Muestra cada par en orden
   aleatorio y sin indicar su distancia; se clasifica con las teclas 1 a 4
   (misma fotografía, misma escena o serie, imágenes distintas, duda). Las
   imágenes se cargan desde su ubicación pública y no se guardan.
3. Se exporta `clasificacion.csv`, se deja en `resultados/revision/` y se
   ejecuta `python -m tfg contraste`: `contraste.csv` incorpora las columnas
   `rev_*` y `revision/revision_resumen.csv` el detalle por estrato.

### Incertidumbre

Los pares no son observaciones independientes, porque cada imagen interviene
en muchos. Por eso la incertidumbre no se valora sobre los pares, sino
repitiendo el recuento con imágenes distintas. La muestra se divide, por
orden, en 20 grupos disjuntos de imágenes:

- `exp_b_submuestras.csv` da el recuento dentro de cada grupo: 20
  repeticiones del experimento con muestras 20 veces menores (con 100.000
  imágenes, 5.000 cada una, el tamaño del piloto).
- `exp_b_bloques.csv` da lo mismo juntando los grupos de cinco en cinco: 4
  repeticiones con 25.000 imágenes, que tienen pares suficientes en los
  umbrales bajos.
- `exp_b_incertidumbre.csv` resume, para cada umbral, el menor y el mayor
  recuento entre las submuestras y entre los bloques, y los cocientes
  correspondientes.

De cada imagen se guardan la huella de 64 bits, una huella auxiliar de 256
bits, la huella de la imagen volteada verticalmente y, en las primeras
`--n-robustez` imágenes, las de las 18 versiones transformadas.

La muestra pequeña es siempre el comienzo de la grande, de modo que una
ejecución con más imágenes aprovecha las huellas ya calculadas. Si
`datos/huellas.csv` procede de una versión anterior del programa (otras
columnas), se conserva con el nombre `huellas_anterior_<fecha>.csv` y las
huellas se calculan de nuevo, para no mezclar filas de versiones distintas.

Para trabajar con imágenes que ya estén en disco: `python -m tfg todo --n 500 --carpeta ruta/a/imagenes`.

## Cómo está organizado el código

| Fichero | Qué hace | Dónde se explica en la memoria |
|---|---|---|
| `tfg/config.py` | Reúne los parámetros: semilla, transformaciones, umbrales | 4.3 y 5.4 |
| `tfg/datos.py` | Elige la muestra, descarga cada imagen y guarda sus huellas | 5.2 y 5.4 |
| `tfg/transformaciones.py` | Modifica las imágenes para el experimento A | 4.3.3 |
| `tfg/huellas.py` | Calcula la huella (con ImageHash) y la distancia entre huellas | 3.2.3 y 5.4 |
| `tfg/modelos.py` | Calcula lo que predicen los tres modelos de referencia | 3.5 |
| `tfg/experimentos.py` | Experimentos A y B, contraste con los modelos e incertidumbre | 4.3 y 6 |
| `tfg/revision.py` | Prepara la revisión a ojo de los pares cercanos | 4.3.4 |
| `tfg/figuras.py` | Dibuja las figuras | 6 |
| `tfg/__main__.py` | Órdenes de la terminal | 5.4 |
| `tests/test_basico.py` | Pruebas automáticas | 5.5 |

Dentro de cada fichero, las funciones largas llevan comentarios «Paso 1, Paso 2...»
que describen qué se hace en cada tramo.

## Parámetros

Todos están en `tfg/config.py`: semilla, particiones, transformaciones y
umbrales. `resultados/entorno.json` guarda las versiones de las librerías con
las que se obtuvo cada resultado.

| Transformación | Niveles |
|---|---|
| Compresión JPEG (Pillow) | calidad 90, 70, 50, 30 y 10 |
| Recorte, igual por los cuatro lados | 2 %, 5 %, 10 % y 20 % de cada lado |
| Reescalado (Lanczos) | factores 0,25, 0,5, 0,75, 1,5 y 2 |
| Ruido gaussiano por píxel y canal | desviación típica 2, 5, 10 y 20 |

## Datos y licencias

- Imágenes: [Open Images](https://storage.googleapis.com/openimages/web/index.html),
  particiones de validación y test. Las imágenes figuran con licencia CC BY 2.0;
  la licencia de cada una queda anotada en `datos/muestra.csv`.
- pHash: librería [ImageHash](https://github.com/JohannesBuchner/imagehash) de
  Johannes Buchner (licencia BSD de dos cláusulas), usada sin modificar.
- Este código: licencia MIT (ver `LICENSE`).
