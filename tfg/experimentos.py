"""Experimentos A (robustez) y B (colisiones) y contraste con los modelos.

Trabajo Fin de Estudios, Grado en Ingeniería Informática (UNIR).
Autor: LPM. Licencia: MIT.

En pocas palabras: cada función responde a una pregunta a partir de las huellas ya
calculadas (datos/huellas.csv) y deja la respuesta en la carpeta de resultados.

* robustez       ¿cuánto cambia la huella de una imagen al modificarla? (experimento A)
* colisiones     ¿a qué distancia quedan las huellas de imágenes distintas? (experimento B)
* volteo         ¿se invierte el bit 8 al poner la imagen boca abajo?
* bits           ¿qué posiciones de la huella se apartan del modelo y cuáles van emparejadas?
* concentracion  ¿los pares cercanos se reparten entre muchas imágenes o los acumulan unas pocas?
* contraste      ¿cuántos pares cercanos hay frente a los que predice cada modelo?
* incertidumbre  ¿cuánto cambia ese recuento de unas imágenes a otras?
* licencias, tiempos, registrar_entorno y resumen_md: datos de apoyo para la memoria.
"""
import csv
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np

from . import __version__, config, datos, huellas, modelos, revision

B = config.BITS


# Escribe una tabla (cabecera y filas) en un fichero CSV
def _escribir(ruta, cabecera, filas):
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cabecera)
        w.writerows(filas)


# Cociente entre los pares observados y los que predice un modelo (pares * p): cuántas veces más pares
# cercanos hay de los que el modelo espera. Si el modelo espera menos de un par, se deja vacío: con tan
# pocos pares esperados la muestra no permite contrastar el modelo
def _cociente(observados, pares, p):
    if pares * p < config.MIN_PARES_ESPERADOS:
        return ""
    return f"{observados / pares / p:.3f}"


def registrar_entorno(dir_res):
    """Guarda las versiones usadas, para poder repetir la ejecución."""
    import imagehash, PIL, scipy
    info = {"version_codigo": __version__, "python": sys.version.split()[0], "plataforma": platform.platform(),
            "procesadores": os.cpu_count(),
            "numpy": np.__version__, "pillow": PIL.__version__, "scipy": scipy.__version__,
            "imagehash": imagehash.__version__, "semilla": config.SEMILLA,
            "transformaciones": {k: list(v) for k, v in config.TRANSFORMACIONES.items()}}
    Path(dir_res, "entorno.json").write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")


# --- Experimento A -----------------------------------------------------------

def robustez(dir_datos, dir_res):
    """Distancia entre cada imagen y sus versiones transformadas."""
    dir_res = Path(dir_res)
    dir_res.mkdir(parents=True, exist_ok=True)
    # Paso 1: quedarse con las imágenes a las que se aplicaron las transformaciones
    filas = [r for r in datos.leer_huellas(dir_datos) if r[f"h_{next(iter(config.TRANSFORMACIONES))}"]]
    if not filas:
        raise SystemExit("No hay imágenes con transformaciones calculadas.")
    orig = huellas.a_uint64([r["h_orig"] for r in filas])
    resumen, histos = [], []
    # Paso 2: para cada transformación, distancia entre la huella original y la transformada, y su resumen:
    # media, cuántas imágenes conservan la huella y cuántas dejarían de reconocerse con cada umbral
    for t, (familia, parametro) in config.TRANSFORMACIONES.items():
        d = huellas.contar_bits(orig ^ huellas.a_uint64([r[f"h_{t}"] for r in filas])).astype(np.int64)
        h = np.bincount(d, minlength=B + 1)
        fila = [t, familia, parametro, len(d), f"{d.mean():.4f}", f"{d.mean() / B:.4f}", int(np.median(d)),
                int(np.percentile(d, 95)), int(d.max()), f"{(d == 0).mean():.6f}"]
        # proporción de imágenes transformadas que NO se reconocerían con umbral u
        fila += [f"{(d > u).mean():.6f}" for u in config.UMBRALES]
        resumen.append(fila)
        histos.append([t] + h.tolist())
    # Paso 3: guardar el resumen y el histograma de distancias de cada transformación
    _escribir(dir_res / "exp_a_resumen.csv",
              ["transformacion", "familia", "parametro", "n", "media_bits", "media_norm", "mediana", "p95", "max",
               "prop_identica"] + [f"no_detectada_t{u}" for u in config.UMBRALES], resumen)
    _escribir(dir_res / "exp_a_histogramas.csv", ["transformacion"] + [f"d{i}" for i in range(B + 1)], histos)
    print(f"Experimento A: {len(filas)} imágenes x {len(config.TRANSFORMACIONES)} transformaciones.")


# --- Experimento B -----------------------------------------------------------

def colisiones(dir_datos, dir_res, bloque=256):
    """Distancia de Hamming entre todos los pares de imágenes distintas."""
    dir_res = Path(dir_res)
    dir_res.mkdir(parents=True, exist_ok=True)
    # Paso 1: leer las huellas, quitar los duplicados exactos y preparar los datos para comparar
    todas = datos.leer_huellas(dir_datos)
    filas = _sin_duplicados(todas)
    n = len(filas)
    h = huellas.a_uint64([r["h_orig"] for r in filas])
    aux = huellas.a_palabras([r["h_aux"] for r in filas])
    with open(Path(dir_datos) / "muestra.csv", newline="", encoding="utf-8") as f:
        en_muestra = sum(1 for _ in csv.DictReader(f))
    # grupo de cada imagen según su posición en la muestra (para valorar la incertidumbre)
    K, U = config.GRUPOS, config.UMBRALES[-1]
    grupo = np.array([int(r["orden"]) * K // max(en_muestra, 1) for r in filas], dtype=np.int64)
    # cuenta[s, g, h, d]: pares con distancia d <= U entre una imagen del grupo g y otra del h (g <= h);
    # s = 0, todos los pares; s = 1, los marcados como posible casi duplicado por la huella auxiliar
    cuenta = np.zeros((2, K * K * (U + 1)), dtype=np.int64)
    histo = np.zeros(B + 1, dtype=np.int64)
    cercanos = []
    t0 = time.time()
    # Paso 2: comparar cada imagen con todas las posteriores, por bloques para no agotar la memoria.
    # De cada bloque se anota el histograma de distancias y, para los pares de hasta 20 bits,
    # su distancia con la huella auxiliar y a qué grupos de imágenes pertenecen
    for k, a in enumerate(range(0, n, bloque)):
        if k and k % 50 == 0:
            print(f"  experimento B: {a}/{n} imágenes comparadas con las posteriores ({time.time() - t0:.0f} s)",
                  flush=True)
        b = min(a + bloque, n)
        # cada fila del bloque contra todas las posteriores: cada par se cuenta una vez
        d = huellas.contar_bits(h[a:b, None] ^ h[None, a:]).astype(np.uint8)
        d[np.tril_indices(b - a, 0, d.shape[1])] = 255  # excluye i >= j
        histo += np.bincount(d.ravel(), minlength=256)[: B + 1]
        # pares de hasta U bits: distancia con la huella auxiliar y recuento por grupos
        ii, jj = np.nonzero(d <= U)
        dd = d[ii, jj].astype(np.int64)
        gi, gj = a + ii, a + jj
        d_aux = huellas.contar_bits(aux[gi] ^ aux[gj]).sum(axis=1, dtype=np.int64)
        marcado = d_aux <= config.UMBRAL_AUX_CASI_DUPLICADO
        celda = (grupo[gi] * K + grupo[gj]) * (U + 1) + dd
        cuenta[0] += np.bincount(celda, minlength=cuenta.shape[1])
        cuenta[1] += np.bincount(celda[marcado], minlength=cuenta.shape[1])
        cerca = dd <= config.UMBRAL_LISTADO
        for par in zip(gi[cerca].tolist(), gj[cerca].tolist(), dd[cerca].tolist(), d_aux[cerca].tolist()):
            if len(cercanos) < config.MAX_PARES_LISTADOS:
                cercanos.append(par)
    # Paso 3: comprobar que no se ha perdido ni repetido ningún par
    pares = n * (n - 1) // 2
    assert int(histo.sum()) == pares, "el recuento de pares no cuadra"
    cuenta = cuenta.reshape(2, K, K, U + 1)
    assert (cuenta[0].sum(axis=(0, 1)) == histo[: U + 1]).all(), "el recuento por grupos no cuadra"
    segundos = time.time() - t0

    # Paso 4: guardar los resultados: histograma, lista de pares cercanos, recuento por grupos
    # y resumen de la estructura de las huellas
    _escribir(dir_res / "exp_b_histograma.csv", ["distancia", "pares"], [[i, int(c)] for i, c in enumerate(histo)])

    # pares cercanos, con la distancia de la huella auxiliar de 256 bits
    def url(r):
        return (r.get("url_original") or config.URL_IMAGEN.format(particion=r["particion"], id=r["id"])
                if r["particion"] != "local" else r["id"])
    lista, n_cd = [], 0
    for i, j, dist, d_aux in sorted(cercanos, key=lambda x: x[2]):
        cd = d_aux <= config.UMBRAL_AUX_CASI_DUPLICADO
        n_cd += cd
        lista.append([dist, d_aux, "si" if cd else "no", filas[i]["id"], filas[j]["id"], url(filas[i]), url(filas[j])])
    _escribir(dir_res / "exp_b_pares_cercanos.csv",
              ["distancia", "distancia_aux_256", "posible_casi_duplicado", "id_a", "id_b", "url_a", "url_b"], lista)

    # recuento por grupos de imágenes (solo las celdas con algún par) y tamaño de cada grupo
    g, hh, dist = np.nonzero(cuenta[0])
    _escribir(dir_res / "exp_b_grupos.csv", ["grupo_a", "grupo_b", "distancia", "pares", "marcados_aux"],
              [[int(x), int(y), int(z), int(cuenta[0, x, y, z]), int(cuenta[1, x, y, z])] for x, y, z in zip(g, hh, dist)])
    _escribir(dir_res / "exp_b_grupos_imagenes.csv", ["grupo", "imagenes"],
              [[k, int(c)] for k, c in enumerate(np.bincount(grupo, minlength=K))])

    # estructura de las huellas
    bits = huellas.a_bits([r["h_orig"] for r in filas], B)
    pesos = bits.sum(axis=1)
    _escribir(dir_res / "exp_b_bits.csv", ["posicion", "proporcion_unos"],
              [[k, f"{p:.6f}"] for k, p in enumerate(bits.mean(axis=0))])
    dist = np.arange(B + 1)
    media = float((histo * dist).sum() / pares)
    desv = float(((histo * dist ** 2).sum() / pares - media ** 2) ** 0.5)
    presentes = dist[histo > 0]
    resumen = {"imagenes_en_muestra": en_muestra, "imagenes_no_procesadas": en_muestra - len(todas),
               "imagenes_procesadas": len(todas), "duplicados_exactos_eliminados": len(todas) - n,
               "imagenes": n, "pares": pares, "media_bits": media, "desviacion_bits": desv,
               "media_norm": media / B, "desviacion_norm": desv / B,
               "distancia_min": int(presentes.min()), "distancia_max": int(presentes.max()),
               "pares_con_distancia_impar": int(histo[1::2].sum()),
               "huellas_distintas": int(len(np.unique(h))),
               "huellas_con_peso_distinto_de_32": int((pesos != B // 2).sum()),
               "proporcion_unos_bit_0": float(bits[:, 0].mean()),
               "pares_listados": len(lista), "pares_listados_posible_casi_duplicado": int(n_cd),
               "umbral_listado": config.UMBRAL_LISTADO,
               "pares_hasta_umbral_listado": int(histo[: config.UMBRAL_LISTADO + 1].sum()),
               "segundos_calculo": round(segundos, 1)}
    Path(dir_res, "exp_b_resumen.json").write_text(json.dumps(resumen, indent=2), encoding="utf-8")
    print(f"Experimento B: {n} imágenes, {pares} pares, media {media:.3f} bits, mínima {resumen['distancia_min']} "
          f"({segundos:.0f} s).")
    if resumen["pares_hasta_umbral_listado"] != len(lista):
        print(f"  AVISO: hay {resumen['pares_hasta_umbral_listado']} pares con distancia de hasta "
              f"{config.UMBRAL_LISTADO} bits y solo se han listado {len(lista)} (límite MAX_PARES_LISTADOS).")
    concentracion(dir_res)


def concentracion(dir_res):
    """¿Los pares cercanos se reparten entre muchas imágenes o los acumulan unas pocas?

    Para cada imagen se cuenta en cuántos pares cercanos (los de exp_b_pares_cercanos.csv,
    de hasta UMBRAL_LISTADO bits) aparece. Con eso se anotan dos cosas:

    * cuántos pares tocan a alguna de las imágenes que más se repiten;
    * cuántos pares están aislados: sus dos imágenes no aparecen en ningún otro par.
    """
    dir_res = Path(dir_res)
    with open(dir_res / "exp_b_pares_cercanos.csv", newline="", encoding="utf-8") as f:
        pares = [(r["id_a"], r["id_b"]) for r in csv.DictReader(f)]
    # Paso 1: en cuántos pares aparece cada imagen
    veces = {}
    for a, b in pares:
        veces[a] = veces.get(a, 0) + 1
        veces[b] = veces.get(b, 0) + 1
    # Paso 2: las imágenes que más se repiten (a igual número de pares, por orden de identificador)
    k = config.IMAGENES_MAS_REPETIDAS
    repetidas = set(sorted(veces, key=lambda i: (-veces[i], i))[:k])
    resumen = {"umbral": config.UMBRAL_LISTADO, "pares": len(pares),
               "imagenes_en_algun_par": len(veces),
               "imagenes_en_un_solo_par": sum(1 for v in veces.values() if v == 1),
               "maximo_de_pares_de_una_imagen": max(veces.values(), default=0),
               "imagenes_mas_repetidas": k,
               "pares_con_alguna_de_las_mas_repetidas": sum(1 for a, b in pares if a in repetidas or b in repetidas),
               "pares_aislados": sum(1 for a, b in pares if veces[a] == 1 and veces[b] == 1)}
    Path(dir_res, "exp_b_concentracion.json").write_text(json.dumps(resumen, indent=2), encoding="utf-8")
    print(f"Concentración: {resumen['pares_con_alguna_de_las_mas_repetidas']} de {len(pares)} pares tocan a alguna de las "
          f"{k} imágenes más repetidas; {resumen['pares_aislados']} pares aislados.")


def _sin_duplicados(todas):
    """Quita los duplicados exactos (mismo SHA-256 del fichero), conservando el primero."""
    vistas, filas = set(), []
    for r in todas:
        if r["sha256"] not in vistas:
            vistas.add(r["sha256"])
            filas.append(r)
    return filas


# --- Comprobación del bit 8 --------------------------------------------------

def volteo(dir_datos, dir_res):
    """Compara la huella de cada imagen con la de la misma imagen volteada verticalmente.

    Sirve para comprobar la conjetura sobre la posición 8 de la huella
    (coeficiente de frecuencia vertical más baja): si vale 1 más a menudo
    porque la parte superior de las fotografías suele ser más clara, al voltear
    las imágenes la proporción debe invertirse.
    """
    dir_res = Path(dir_res)
    dir_res.mkdir(parents=True, exist_ok=True)
    filas = [r for r in _sin_duplicados(datos.leer_huellas(dir_datos)) if r.get("h_volteo")]
    if not filas:
        print("Volteo: no hay huellas de imágenes volteadas (huellas.csv de una versión anterior).")
        return
    # Para cada posición: proporción de unos en las originales, en las volteadas y en cuántas imágenes cambia
    o = huellas.a_bits([r["h_orig"] for r in filas], B)
    v = huellas.a_bits([r["h_volteo"] for r in filas], B)
    po, pv, cambia = o.mean(axis=0), v.mean(axis=0), (o != v).mean(axis=0)
    _escribir(dir_res / "exp_volteo_bits.csv",
              ["posicion", "fila_dct", "columna_dct", "proporcion_unos_original", "proporcion_unos_volteada",
               "proporcion_que_cambia"],
              [[k, k // config.TAM_HASH, k % config.TAM_HASH, f"{po[k]:.6f}", f"{pv[k]:.6f}", f"{cambia[k]:.6f}"]
               for k in range(B)])
    d = (o != v).sum(axis=1)
    k8 = config.TAM_HASH  # posición 8: fila 1, columna 0 de la DCT
    resumen = {"imagenes": len(filas), "posicion": k8,
               "proporcion_unos_original": float(po[k8]), "proporcion_unos_volteada": float(pv[k8]),
               "proporcion_que_cambia": float(cambia[k8]),
               "distancia_media_original_volteada_bits": float(d.mean()),
               "distancia_media_original_volteada_norm": float(d.mean() / B)}
    Path(dir_res, "exp_volteo_resumen.json").write_text(json.dumps(resumen, indent=2), encoding="utf-8")
    print(f"Volteo: {len(filas)} imágenes; la posición {k8} vale 1 en el {100 * po[k8]:.1f} % de las originales "
          f"y en el {100 * pv[k8]:.1f} % de las volteadas.")


# --- Tiempos -----------------------------------------------------------------

def tiempos(dir_datos, dir_res):
    """Suma las sesiones de cálculo de huellas y escribe resultados/tiempos.json."""
    sesiones = datos.leer_tiempos(dir_datos)
    if not sesiones:
        return
    seg = sum(float(s["segundos"]) for s in sesiones)
    hechas = sum(int(s["correctas"]) + int(s["errores"]) for s in sesiones)
    info = {"sesiones": len(sesiones), "primera_sesion": sesiones[0]["inicio"], "ultima_sesion": sesiones[-1]["fin"],
            "imagenes_correctas": sum(int(s["correctas"]) for s in sesiones),
            "de_ellas_con_transformaciones": sum(int(s["con_transformaciones"]) for s in sesiones),
            "intentos_con_error": sum(int(s["errores"]) for s in sesiones),
            "segundos_huellas": round(seg, 1), "horas_huellas": round(seg / 3600, 2),
            "imagenes_por_segundo": round(hechas / max(seg, 1e-9), 2),
            "procesos": sorted({int(s["procesos"]) for s in sesiones}),
            "versiones": sorted({s["versiones"] for s in sesiones})}
    ruta_b = Path(dir_res) / "exp_b_resumen.json"
    if ruta_b.exists():
        info["segundos_experimento_b"] = json.loads(ruta_b.read_text(encoding="utf-8")).get("segundos_calculo")
    Path(dir_res, "tiempos.json").write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Tiempos: {info['horas_huellas']} h de cálculo de huellas en {len(sesiones)} sesiones "
          f"({info['imagenes_por_segundo']} img/s).")


# --- Contraste ---------------------------------------------------------------

def contraste(dir_res):
    """Pares observados bajo cada umbral frente a los que predice cada modelo.

    El cociente (observados entre esperados) solo se da donde el modelo espera
    al menos un par; por debajo quedan los recuentos, sin cociente.
    """
    dir_res = Path(dir_res)
    # Paso 1: leer el histograma, los pares marcados como posible copia y, si ya existe, la revisión visual
    histo = np.array([int(r["pares"]) for r in csv.DictReader(open(dir_res / "exp_b_histograma.csv"))])
    pares = int(histo.sum())
    cuenta, _ = _leer_grupos(dir_res)
    marcados = cuenta[1].sum(axis=(0, 1))  # posibles casi duplicados (huella auxiliar) por distancia
    manual = revision.estimar(dir_res)     # reparto estimado con la revisión visual, si ya se ha hecho
    filas = []
    for u in config.UMBRALES:
        # Paso 2 (para cada umbral): pares observados, con y sin las posibles copias, y por cada modelo
        # los pares que predice y el cociente entre lo observado y lo predicho
        obs = int(histo[: u + 1].sum())
        sin = obs - int(marcados[: u + 1].sum())
        fila = [u, obs, f"{obs / pares:.4e}", sin, f"{sin / pares:.4e}"]
        for m in modelos.NOMBRES:
            p = modelos.cola(m, u)
            fila += [f"{p:.4e}", f"{p * pares:.4g}", _cociente(obs, pares, p), _cociente(sin, pares, p)]
        if manual is not None:
            if u <= config.UMBRAL_LISTADO and all(manual[d]["completo"] for d in manual if d <= u):
                misma = sum(manual[d]["misma"] for d in manual if d <= u)
                escena = sum(manual[d]["escena"] for d in manual if d <= u)
                fila += [f"{misma:.1f}", f"{escena:.1f}", f"{obs - misma:.1f}", f"{obs - misma - escena:.1f}"]
                for m in modelos.NOMBRES:
                    p = modelos.cola(m, u)
                    fila += [_cociente(obs - misma, pares, p), _cociente(obs - misma - escena, pares, p)]
            else:
                fila += [""] * (4 + 2 * len(modelos.NOMBRES))
        filas.append(fila)
    # Paso 3: escribir la tabla
    cab = ["umbral", "pares_observados", "tasa_observada", "pares_sin_casi_duplicados", "tasa_sin_casi_duplicados"]
    for m in modelos.NOMBRES:
        cab += [f"p_{m}", f"esperados_{m}", f"cociente_obs_{m}", f"cociente_sin_cd_{m}"]
    if manual is not None:
        cab += ["rev_misma_fotografia", "rev_misma_escena", "rev_pares_sin_misma_fotografia", "rev_pares_sin_relacion"]
        for m in modelos.NOMBRES:
            cab += [f"rev_cociente_sin_misma_{m}", f"rev_cociente_sin_relacion_{m}"]
    _escribir(dir_res / "contraste.csv", cab, filas)
    print(f"Contraste con los modelos sobre {pares} pares en {dir_res / 'contraste.csv'}"
          + ("" if manual is None else " (con la revisión visual)"))


def _leer_grupos(dir_res):
    """Recuento por grupos que deja el experimento B: cuenta[s, g, h, d] e imágenes de cada grupo."""
    dir_res = Path(dir_res)
    if not (dir_res / "exp_b_grupos.csv").exists():
        raise SystemExit("Falta exp_b_grupos.csv: vuelve a ejecutar «python -m tfg colisiones» con esta versión.")
    K, U = config.GRUPOS, config.UMBRALES[-1]
    cuenta = np.zeros((2, K, K, U + 1), dtype=np.int64)
    for r in csv.DictReader(open(dir_res / "exp_b_grupos.csv")):
        celda = int(r["grupo_a"]), int(r["grupo_b"]), int(r["distancia"])
        cuenta[(0,) + celda], cuenta[(1,) + celda] = int(r["pares"]), int(r["marcados_aux"])
    tam = np.array([int(r["imagenes"]) for r in csv.DictReader(open(dir_res / "exp_b_grupos_imagenes.csv"))])
    return cuenta, tam


# --- Incertidumbre -----------------------------------------------------------

# Pares de hasta u bits que hay entre las imágenes de un conjunto de grupos (una submuestra o un bloque):
# los de cada grupo consigo mismo más los de cada grupo con los demás del conjunto
def _pares_dentro(acum, grupos, u):
    return int(acum[grupos][:, grupos, u].sum())


def incertidumbre(dir_res):
    """Cuánto cambia el recuento de pares cercanos de unas imágenes a otras.

    Los pares no son independientes (cada imagen interviene en muchos), así que
    la incertidumbre no se valora sobre los pares, sino repitiendo el recuento
    con imágenes distintas. La muestra ya está dividida, por orden, en grupos
    disjuntos de imágenes, y se cuenta lo mismo a dos tamaños:

    * submuestras: los pares que hay dentro de cada grupo (entre imágenes del
      mismo grupo). Con 100.000 imágenes son 20 repeticiones del experimento
      con 5.000 imágenes cada una, el tamaño del piloto.
    * bloques: lo mismo juntando varios grupos seguidos. Con 100.000 imágenes
      son 4 repeticiones con 25.000 imágenes; tienen más pares que una
      submuestra y sirven para los umbrales bajos.

    Si las repeticiones dan valores parecidos, el resultado no depende de unas
    pocas imágenes. De cada tamaño se anotan el menor y el mayor recuento y los
    cocientes correspondientes con el modelo de peso fijo con el bit DC
    constante (solo si el modelo espera al menos un par en cada repetición).

    Se hace para todos los pares y excluyendo los marcados por la huella auxiliar.
    """
    dir_res = Path(dir_res)
    # Paso 1: leer el recuento de pares por grupos de imágenes que dejó el experimento B
    cuenta, tam = _leer_grupos(dir_res)
    K = len(tam)
    n = int(tam.sum())
    total_pares = n * (n - 1) / 2
    # a qué parte de la muestra pertenece cada grupo: en las submuestras, cada grupo es una parte;
    # en los bloques, cada parte reúne varios grupos seguidos
    niveles = {"submuestras": np.arange(K), "bloques": np.arange(K) * config.BLOQUES // K}
    filas, detalle = [], {nivel: [] for nivel in niveles}
    for serie, c in (("todos", cuenta[0]), ("sin_marcados", cuenta[0] - cuenta[1])):
        acum = np.cumsum(c, axis=2)  # pares con distancia <= d entre cada par de grupos
        # Paso 2: pares de hasta cada umbral dentro de cada submuestra y de cada bloque
        partes = {}
        for nivel, parte in niveles.items():
            ids = [int(q) for q in np.unique(parte) if tam[parte == q].sum() > 1]
            imagenes = np.array([int(tam[parte == q].sum()) for q in ids], dtype=np.int64)
            pares_parte = imagenes * (imagenes - 1) / 2
            dentro = np.array([[_pares_dentro(acum, parte == q, u) for u in config.UMBRALES] for q in ids],
                              dtype=np.int64).reshape(len(ids), len(config.UMBRALES))
            partes[nivel] = (pares_parte, dentro)
            for k, q in enumerate(ids):
                detalle[nivel].append([serie, q, int(imagenes[k]), int(pares_parte[k])] + dentro[k].tolist())
        # Paso 3: para cada umbral, el recuento en toda la muestra y el menor y el mayor entre las repeticiones
        for j, u in enumerate(config.UMBRALES):
            p = modelos.cola("peso_fijo_dc", u)
            C = int(acum[:, :, u].sum())
            fila = [serie, u, C, _cociente(C, total_pares, p)]
            for pares_parte, dentro in partes.values():
                if not len(pares_parte):
                    fila += [""] * 5
                    continue
                fila += [int(dentro[:, j].min()), int(dentro[:, j].max())]
                if pares_parte.min() * p < config.MIN_PARES_ESPERADOS:
                    fila += [""] * 3
                else:
                    coc = dentro[:, j] / pares_parte / p
                    fila += [f"{coc.min():.3f}", f"{np.median(coc):.3f}", f"{coc.max():.3f}"]
            filas.append(fila)
    # Paso 4: escribir el resumen y el detalle de cada submuestra y de cada bloque
    cab = ["serie", "umbral", "pares", "cociente_peso_fijo_dc"]
    for nivel in niveles:
        cab += [f"{nivel}_pares_min", f"{nivel}_pares_max", f"{nivel}_cociente_dc_min",
                f"{nivel}_cociente_dc_mediana", f"{nivel}_cociente_dc_max"]
    _escribir(dir_res / "exp_b_incertidumbre.csv", cab, filas)
    umbrales = [f"pares_t{u}" for u in config.UMBRALES]
    _escribir(dir_res / "exp_b_submuestras.csv", ["serie", "grupo", "imagenes", "pares_del_grupo"] + umbrales,
              detalle["submuestras"])
    _escribir(dir_res / "exp_b_bloques.csv", ["serie", "bloque", "imagenes", "pares_del_bloque"] + umbrales,
              detalle["bloques"])
    print(f"Incertidumbre: {len(detalle['submuestras']) // 2} submuestras y {len(detalle['bloques']) // 2} "
          f"bloques de imágenes.")


# --- Estructura de las huellas: posiciones y relaciones entre ellas ----------

def bits(dir_datos, dir_res):
    """Qué posiciones de la huella se apartan del reparto uniforme y cuáles están relacionadas entre sí.

    Referencia: en el modelo de peso fijo con el bit DC constante, cada una de
    las otras 63 posiciones vale 1 con probabilidad 31/63 y dos posiciones
    cualesquiera tienen correlación -1/62 (como la suma de las 63 es fija,
    si una vale 1 las demás tienen algo menos de sitio para valer 1).

    Con decenas de miles de imágenes casi cualquier diferencia con esos valores
    se distingue del azar, así que lo que se anota es su tamaño: cuánto se
    aparta cada posición y qué correlación tiene cada pareja.
    """
    dir_res = Path(dir_res)
    dir_res.mkdir(parents=True, exist_ok=True)
    filas = _sin_duplicados(datos.leer_huellas(dir_datos))
    # Paso 1: frecuencia con que cada posición vale 1, comparada con la del modelo (31/63)
    x = huellas.a_bits([r["h_orig"] for r in filas], B).astype(np.float64)
    n, T = len(x), config.TAM_HASH
    p = x.mean(axis=0)
    p0 = (B // 2 - 1) / (B - 1)                 # 31/63
    _escribir(dir_res / "exp_bits_posiciones.csv",
              ["posicion", "fila_dct", "columna_dct", "proporcion_unos", "esperada", "diferencia"],
              [[k, k // T, k % T, f"{p[k]:.6f}", f"{(1.0 if k == 0 else p0):.6f}",
                f"{p[k] - (1.0 if k == 0 else p0):+.6f}"] for k in range(B)])
    # Paso 2: correlación entre cada pareja de posiciones, comparada con la del modelo (-1/62)
    # relación entre posiciones (se deja fuera la 0, que es constante)
    q11 = x.T @ x / n                            # proporción de imágenes con un 1 en las dos posiciones
    cov = q11 - np.outer(p, p)
    desv = np.sqrt(p * (1 - p))
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.where(np.outer(desv, desv) > 0, cov / np.outer(desv, desv), 0.0)
    r0 = -1 / (B - 2)                            # -1/62
    parejas = [(j, k) for j in range(1, B) for k in range(j + 1, B)]
    parejas.sort(key=lambda jk: -abs(r[jk] - r0))
    _escribir(dir_res / "exp_bits_parejas.csv",
              ["posicion_a", "posicion_b", "fila_a", "columna_a", "fila_b", "columna_b", "correlacion",
               "correlacion_esperada"],
              [[j, k, j // T, j % T, k // T, k % T, f"{r[j, k]:+.4f}", f"{r0:+.4f}"] for j, k in parejas])
    _escribir(dir_res / "exp_bits_correlaciones.csv", ["posicion"] + list(range(B)),
              [[j] + [f"{r[j, k]:+.4f}" for k in range(B)] for j in range(B)])
    # Paso 3: resumen con las posiciones y las parejas que más se apartan del modelo
    fuera = sorted(range(1, B), key=lambda k: -abs(p[k] - p0))
    resumen = {
        "imagenes": n, "proporcion_esperada": p0,
        # cuántas posiciones se apartan de 31/63 en más de cada diferencia (0.01 = un punto porcentual)
        "posiciones_a_mas_de": {f"{d:g}": int(sum(abs(p[k] - p0) > d for k in range(1, B)))
                                for d in config.DIFERENCIAS_POSICION},
        "posiciones_mas_alejadas": [{"posicion": k, "fila_dct": k // T, "columna_dct": k % T,
                                     "proporcion_unos": round(float(p[k]), 4)} for k in fuera[:10]],
        "correlacion_esperada": r0, "parejas_de_posiciones": len(parejas),
        # cuántas parejas tienen una correlación mayor, en valor absoluto, que cada valor
        "parejas_con_correlacion_mayor_de": {f"{c:g}": int(sum(abs(r[jk]) > c for jk in parejas))
                                             for c in config.CORRELACIONES},
        "parejas_mas_relacionadas": [{"posiciones": [j, k], "correlacion": round(float(r[j, k]), 4)}
                                     for j, k in parejas[:10]]}
    Path(dir_res, "exp_bits_resumen.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    pos, par = resumen["posiciones_a_mas_de"], resumen["parejas_con_correlacion_mayor_de"]
    print(f"Bits: posiciones a más de {' / '.join(pos)} de la proporción del modelo: "
          f"{' / '.join(str(v) for v in pos.values())} de 63; parejas con correlación mayor de {' / '.join(par)} "
          f"en valor absoluto: {' / '.join(str(v) for v in par.values())} de {len(parejas)}.")


# --- Licencias ---------------------------------------------------------------

def licencias(dir_datos, dir_res):
    """Recuento de las imágenes procesadas según la licencia que figura en la lista oficial."""
    with open(Path(dir_datos) / "muestra.csv", newline="", encoding="utf-8") as f:
        lic = {r["id"]: r["licencia"] for r in csv.DictReader(f)}
    cuenta = {}
    for r in datos.leer_huellas(dir_datos):
        clave = lic.get(r["id"], "") or "(sin dato)"
        cuenta[clave] = cuenta.get(clave, 0) + 1
    _escribir(Path(dir_res) / "licencias.csv", ["licencia", "imagenes"], sorted(cuenta.items(), key=lambda kv: -kv[1]))
    print("Licencias: " + "; ".join(f"{v} imágenes con {k}" for k, v in sorted(cuenta.items(), key=lambda kv: -kv[1])))


def resumen_md(dir_res):
    """Junta los números principales en un único fichero de texto."""
    dir_res = Path(dir_res)
    L = ["# Resumen de resultados", ""]
    e = json.loads((dir_res / "entorno.json").read_text(encoding="utf-8"))
    L += ["Entorno: " + ", ".join(f"{k} {e[k]}" for k in ("python", "numpy", "pillow", "scipy", "imagehash")), ""]
    for nombre, titulo in (("tiempos.json", "Tiempos"), ("exp_b_resumen.json", "Experimento B (colisiones)"),
                           ("exp_b_concentracion.json", "Concentración de los pares cercanos en pocas imágenes"),
                           ("exp_volteo_resumen.json", "Imágenes volteadas verticalmente (posición 8)"),
                           ("exp_bits_resumen.json", "Posiciones de la huella y relaciones entre ellas"),
                           ("exp_b_incertidumbre.csv", "Incertidumbre: recuento por submuestras y por bloques de imágenes"),
                           ("revision/revision_resumen.csv", "Revisión visual de los pares cercanos"),
                           ("licencias.csv", "Licencias de las imágenes procesadas")):
        if (dir_res / nombre).exists():
            L += [f"## {titulo}", "", "```", (dir_res / nombre).read_text(encoding="utf-8"), "```", ""]
    for nombre, titulo in (("contraste.csv", "Contraste con los modelos"),
                           ("exp_a_resumen.csv", "Experimento A (robustez)"),
                           ("exp_b_bits.csv", "Proporción de unos por posición"),
                           ("exp_volteo_bits.csv", "Proporción de unos por posición, original y volteada")):
        if (dir_res / nombre).exists():
            L += [f"## {titulo}", "", "```", (dir_res / nombre).read_text(encoding="utf-8").strip(), "```", ""]
    if (dir_res / "exp_b_pares_cercanos.csv").exists():
        lineas = (dir_res / "exp_b_pares_cercanos.csv").read_text(encoding="utf-8").strip().splitlines()
        L += ["## Pares más cercanos (primeros 40)", "", "```"] + lineas[:41] + ["```", ""]
    (dir_res / "RESUMEN.md").write_text("\n".join(L), encoding="utf-8")
    print(f"Resumen en {dir_res / 'RESUMEN.md'}")
