"""Parámetros del estudio. Todo lo que afecta a los resultados está aquí.

Trabajo Fin de Estudios, Grado en Ingeniería Informática (UNIR).
Autor: LPM. Licencia: MIT.
"""

# Semilla: número fijo con el que se baraja la lista de imágenes y se genera el ruido.
# Con la misma semilla, cualquiera obtiene exactamente la misma muestra.
SEMILLA = 20261114

# --- Datos -----------------------------------------------------------------
# Listas oficiales de identificadores de Open Images (particiones de validación
# y test) y ubicación pública de las imágenes (bucket S3 mantenido por CVDF).
URL_LISTAS = {
    "validation": "https://storage.googleapis.com/openimages/2018_04/validation/validation-images-with-rotation.csv",
    "test": "https://storage.googleapis.com/openimages/2018_04/test/test-images-with-rotation.csv",
}
URL_IMAGEN = "https://open-images-dataset.s3.amazonaws.com/{particion}/{id}.jpg"
PARTICIONES = ("validation", "test")

# --- Huella ----------------------------------------------------------------
# pHash de ImageHash con sus valores por defecto: 64 bits.
# La imagen se reduce a 32 x 32 píxeles (TAM_HASH * FACTOR_ALTAS) y la huella se forma con
# un bloque de 8 x 8 valores: 64 bits en total.
TAM_HASH = 8
FACTOR_ALTAS = 4
BITS = TAM_HASH * TAM_HASH
# Huella auxiliar de 256 bits; solo se usa para ayudar a separar los casi
# duplicados de las colisiones entre imágenes realmente distintas.
TAM_HASH_AUX = 16

# --- Experimento A: transformaciones --------------------------------------
# nombre -> (familia, parámetro)
# Las 18 modificaciones del experimento A, agrupadas en cuatro familias.
TRANSFORMACIONES = {
    "jpeg_90": ("jpeg", 90), "jpeg_70": ("jpeg", 70), "jpeg_50": ("jpeg", 50),
    "jpeg_30": ("jpeg", 30), "jpeg_10": ("jpeg", 10),
    "recorte_02": ("recorte", 0.02), "recorte_05": ("recorte", 0.05),
    "recorte_10": ("recorte", 0.10), "recorte_20": ("recorte", 0.20),
    "escala_025": ("escala", 0.25), "escala_050": ("escala", 0.50),
    "escala_075": ("escala", 0.75), "escala_150": ("escala", 1.50),
    "escala_200": ("escala", 2.00),
    "ruido_02": ("ruido", 2), "ruido_05": ("ruido", 5),
    "ruido_10": ("ruido", 10), "ruido_20": ("ruido", 20),
}
ETIQUETAS_FAMILIA = {
    "jpeg": "Compresión JPEG (calidad)",
    "recorte": "Recorte (fracción por lado)",
    "escala": "Reescalado (factor)",
    "ruido": "Ruido gaussiano (desviación típica)",
}

# --- Umbrales --------------------------------------------------------------
# Umbrales que se analizan: 0, 2, 4, ..., 20 bits. Con un umbral t, dos imágenes «coinciden»
# si sus huellas difieren en t bits o menos.
UMBRALES = tuple(range(0, 21, 2))
# Los pares con distancia menor o igual que este valor se guardan uno a uno
# para poder revisarlos.
UMBRAL_LISTADO = 10
MAX_PARES_LISTADOS = 200_000
# Un par cercano se marca como posible casi duplicado si además su distancia
# con la huella auxiliar de 256 bits no supera este valor. Es una heurística:
# la decisión final se toma mirando las imágenes.
UMBRAL_AUX_CASI_DUPLICADO = 64

# --- Contraste con los modelos ---------------------------------------------
# El cociente entre los pares observados y los que predice un modelo solo se
# calcula si el modelo espera al menos este número de pares. Si espera menos de
# un par, la muestra no permite contrastarlo y el cociente no significa nada.
MIN_PARES_ESPERADOS = 1.0

# --- Incertidumbre ---------------------------------------------------------
# La muestra se divide, siguiendo su orden (que es aleatorio), en este número
# de grupos disjuntos de imágenes. Con 100.000 imágenes cada grupo tiene 5.000,
# el tamaño del piloto, y el primer grupo es el propio piloto.
GRUPOS = 20
# Los grupos se juntan además, por orden, en este número de bloques mayores
# (con 100.000 imágenes, 4 bloques de 25.000). Tienen más pares que un grupo y
# sirven para los umbrales bajos, donde un grupo solo tiene un puñado de pares.
BLOQUES = 4

# --- Concentración de los pares cercanos -----------------------------------
# Para saber si los pares cercanos se reparten entre muchas imágenes o los
# acumulan unas pocas, se cuenta en cuántos pares aparece cada imagen y cuántos
# pares tocan a este número de imágenes, las que más se repiten.
IMAGENES_MAS_REPETIDAS = 100

# --- Estructura de las huellas ---------------------------------------------
# Se cuenta cuántas posiciones de la huella tienen una proporción de unos que
# se aparta de la del modelo en más de cada uno de estos valores (0,01 es un
# punto porcentual) y cuántas parejas de posiciones tienen una correlación
# mayor, en valor absoluto, que cada uno de los de la segunda lista.
DIFERENCIAS_POSICION = (0.01, 0.02)
CORRELACIONES = (0.1, 0.2)

# --- Revisión visual de los pares cercanos ---------------------------------
# Los pares de hasta UMBRAL_LISTADO bits se agrupan en estratos (distancia y
# marca de posible casi duplicado). De cada estrato se revisan todos los pares
# si no pasan de este número y, si pasan, una selección al azar de este tamaño.
# Con 400 pares, el margen de error de una proporción no supera los 5 puntos
# porcentuales con un 95 % de confianza: 1,96 * raíz(0,5 * 0,5 / 400) = 0,049.
MAX_REVISION_POR_ESTRATO = 400
CATEGORIAS_REVISION = ("misma", "escena", "distintas", "duda")
