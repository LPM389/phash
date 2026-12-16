"""Comprobaciones básicas: python -m unittest discover tests

Trabajo Fin de Estudios, Grado en Ingeniería Informática (UNIR).
Autor: LPM. Licencia: MIT.

Qué se comprueba, por grupos:

* Modelos           las probabilidades de cada modelo suman 1 y coinciden con una simulación
* Huellas           las huellas tienen 32 unos y la distancia rápida coincide con la calculada bit a bit
* Transformaciones  dan el tamaño esperado y siempre el mismo resultado
* Volteo            el bit 8 sigue a la luminosidad vertical y se invierte al voltear la imagen
* Reanudacion       una ejecución cortada se reanuda sin perder ni repetir imágenes
* Analisis          el contraste, la incertidumbre, el estudio de los bits y la revisión dan lo que deben
"""
import contextlib
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from tfg import config, datos, experimentos, huellas, modelos, revision, transformaciones


def imagen(semilla, lado=256):
    rng = np.random.default_rng(semilla)
    base = rng.integers(0, 256, (12, 12, 3), dtype=np.uint8)
    return Image.fromarray(base, "RGB").resize((lado, lado), Image.Resampling.BICUBIC)


def degradado(arriba_clara, lado=256):
    """Imagen gris que pasa de claro a oscuro de arriba abajo (o al revés)."""
    v = np.linspace(255, 0, lado) if arriba_clara else np.linspace(0, 255, lado)
    a = np.repeat(v[:, None], lado, axis=1).astype(np.uint8)
    return Image.fromarray(np.stack([a, a, a], axis=2))


def bit(img, posicion):
    return int(huellas.a_bits([huellas.phash_hex(img)], 64)[0, posicion])


class Modelos(unittest.TestCase):
    def test_suman_uno(self):
        for m in modelos.NOMBRES:
            self.assertEqual(sum(modelos.pmf(m)), 1)

    def test_peso_fijo_solo_distancias_pares(self):
        for m in ("peso_fijo", "peso_fijo_dc"):
            self.assertTrue(all(p == 0 for p in modelos.pmf(m)[1::2]))

    def test_medias(self):
        self.assertAlmostEqual(modelos.media_y_desviacion("binomial")[0], 32)
        self.assertAlmostEqual(modelos.media_y_desviacion("binomial")[1], 4)
        self.assertAlmostEqual(modelos.media_y_desviacion("peso_fijo")[0], 32)

    def test_peso_fijo_por_simulacion(self):
        rng = np.random.default_rng(1)
        a = np.zeros((200_000, 64), dtype=np.uint8)
        a[:, :32] = 1
        b = rng.permuted(a, axis=1)
        d = (a != b).sum(axis=1)
        self.assertAlmostEqual((d <= 24).mean(), modelos.cola("peso_fijo", 24), delta=0.003)


class Huellas(unittest.TestCase):
    def test_peso_32_y_bit_dc(self):
        for s in range(50):
            h = huellas.phash_hex(imagen(s))
            self.assertEqual(bin(int(h, 16)).count("1"), 32)
            self.assertEqual(h[0] in "89abcdef", True)  # primer bit a 1

    def test_distancias(self):
        hs = [huellas.phash_hex(imagen(s)) for s in range(20)]
        v = huellas.a_uint64(hs)
        d = huellas.contar_bits(v[:, None] ^ v[None, :])
        for i in range(20):
            for j in range(20):
                self.assertEqual(int(d[i, j]), huellas.distancia_hex(hs[i], hs[j]))
        self.assertTrue((d % 2 == 0).all())
        self.assertEqual(huellas.a_bits(hs, 64).sum(axis=1).tolist(), [32] * 20)


class Transformaciones(unittest.TestCase):
    def test_todas_devuelven_rgb_y_son_reproducibles(self):
        img = imagen(3)
        for t in config.TRANSFORMACIONES:
            a = transformaciones.aplicar(img, t, "abc")
            b = transformaciones.aplicar(img, t, "abc")
            self.assertEqual(a.mode, "RGB")
            self.assertEqual(a.tobytes(), b.tobytes())

    def test_tamanos(self):
        img = imagen(4, 200)
        self.assertEqual(transformaciones.aplicar(img, "recorte_05", "x").size, (180, 180))
        self.assertEqual(transformaciones.aplicar(img, "escala_150", "x").size, (300, 300))


class Volteo(unittest.TestCase):
    def test_posicion_8_sigue_a_la_luminosidad_vertical(self):
        # posición 8 = fila 1, columna 0 de la DCT: frecuencia vertical más baja
        self.assertEqual(bit(degradado(True), 8), 1)    # parte superior más clara
        self.assertEqual(bit(degradado(False), 8), 0)   # parte inferior más clara

    def test_voltear_invierte_la_posicion_8(self):
        self.assertEqual(bit(transformaciones.volteo_vertical(degradado(True)), 8), 0)
        img = imagen(5)
        dos_veces = transformaciones.volteo_vertical(transformaciones.volteo_vertical(img))
        self.assertEqual(dos_veces.tobytes(), img.tobytes())


class Reanudacion(unittest.TestCase):
    """Cálculo de huellas sobre una carpeta local: reanudación y registro de tiempos."""

    def setUp(self):
        self.callado = contextlib.redirect_stdout(io.StringIO())  # sin mensajes de progreso en la salida
        self.callado.__enter__()
        self.addCleanup(self.callado.__exit__, None, None, None)
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.datos = base / "datos"
        (base / "img").mkdir()
        for s in range(10):
            imagen(s, 96).save(base / "img" / f"i{s:02d}.png")
        datos.preparar_muestra(10, self.datos, carpeta=base / "img")

    def tearDown(self):
        self.tmp.cleanup()

    def _filas(self, nombre="huellas.csv"):
        with open(self.datos / nombre, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def test_columnas_y_tiempos(self):
        datos.calcular_huellas(self.datos, n_robustez=4, procesos=2)
        filas = self._filas()
        self.assertEqual(len(filas), 10)
        self.assertEqual(list(filas[0]), datos.CAMPOS_HUELLAS)
        self.assertTrue(all(len(r["h_volteo"]) == 16 for r in filas))        # volteo en todas
        self.assertEqual(sum(bool(r["h_jpeg_90"]) for r in filas), 4)        # transformaciones solo en 4
        sesiones = self._filas("tiempos.csv")
        self.assertEqual(len(sesiones), 1)
        self.assertEqual((sesiones[0]["correctas"], sesiones[0]["con_transformaciones"], sesiones[0]["completa"]),
                         ("10", "4", "si"))

    def test_linea_final_incompleta_se_descarta_y_se_repite(self):
        datos.calcular_huellas(self.datos, procesos=2)
        antes = {r["id"]: r for r in self._filas()}
        ruta = self.datos / "huellas.csv"
        ruta.write_bytes(ruta.read_bytes()[:-40])                            # corte a mitad de la última fila
        self.assertEqual(len(datos.leer_huellas(self.datos)), 9)             # la fila a medias no se lee
        datos.calcular_huellas(self.datos, procesos=2)
        despues = {r["id"]: r for r in self._filas()}
        self.assertEqual(len(self._filas()), 10)                             # ni se pierde ni se duplica
        self.assertEqual(antes, despues)                                     # y el resultado es el mismo
        self.assertEqual(self._filas("tiempos.csv")[1]["pendientes"], "1")

    def test_fichero_de_version_anterior_se_aparta(self):
        ruta = self.datos / "huellas.csv"
        antiguas = [c for c in datos.CAMPOS_HUELLAS if c != "h_volteo"]
        ruta.write_text(",".join(antiguas) + "\r\n", encoding="utf-8")
        datos.calcular_huellas(self.datos, procesos=2)
        self.assertEqual(len(list(self.datos.glob("huellas_anterior_*.csv"))), 1)
        self.assertEqual(len(self._filas()), 10)
        self.assertEqual(list(self._filas()[0]), datos.CAMPOS_HUELLAS)


def huellas_al_azar(n, semilla):
    """Matriz (n, 64) de bits con el primero a 1 y otros 31 unos colocados al azar (modelo de peso fijo con DC)."""
    rng = np.random.default_rng(semilla)
    resto = np.zeros((n, 63), dtype=np.uint8)
    resto[:, :31] = 1
    return np.hstack([np.ones((n, 1), dtype=np.uint8), rng.permuted(resto, axis=1)])


def escribir_datos(carpeta, bits, semilla=0):
    """Deja en la carpeta un muestra.csv y un huellas.csv con las huellas dadas, sin imágenes."""
    rng = np.random.default_rng(semilla)
    carpeta.mkdir(parents=True, exist_ok=True)
    hexs = [bytes(f).hex() for f in np.packbits(bits, axis=1)]
    aux = rng.integers(0, 256, (len(bits), 32), dtype=np.uint8)
    with open(carpeta / "huellas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=datos.CAMPOS_HUELLAS, restval="")
        w.writeheader()
        for i, h in enumerate(hexs):
            w.writerow({"orden": i, "id": f"im{i:06d}", "particion": "local", "sha256": f"{i:064x}", "ancho": 100,
                        "alto": 100, "peso": 32, "h_orig": h, "h_aux": bytes(aux[i]).hex(), "h_volteo": h})
    with open(carpeta / "muestra.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=datos.CAMPOS_MUESTRA, restval="")
        w.writeheader()
        for i in range(len(hexs)):
            w.writerow({"orden": i, "id": f"im{i:06d}", "particion": "local", "licencia": "CC BY 2.0"})
    return hexs


class Analisis(unittest.TestCase):
    """Contraste, incertidumbre, estructura de las huellas y revisión, sobre huellas generadas al azar."""

    def setUp(self):
        self.callado = contextlib.redirect_stdout(io.StringIO())
        self.callado.__enter__()
        self.addCleanup(self.callado.__exit__, None, None, None)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.datos, self.res = Path(self.tmp.name) / "datos", Path(self.tmp.name) / "res"

    def _csv(self, nombre):
        with open(self.res / nombre, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def test_submuestras_y_bloques_coinciden_con_el_calculo_directo(self):
        n, u, K, Q = 400, 20, config.GRUPOS, config.BLOQUES
        hexs = escribir_datos(self.datos, huellas_al_azar(n, 7))
        experimentos.colisiones(self.datos, self.res)
        experimentos.incertidumbre(self.res)
        d = np.array([[huellas.distancia_hex(a, b) for b in hexs] for a in hexs])
        grupo = np.arange(n) * K // n   # grupo de cada imagen
        bloque = grupo * Q // K         # bloque de cada imagen

        def pares(mascara):  # pares con distancia <= u entre las imágenes seleccionadas
            return int((d[np.ix_(mascara, mascara)] <= u).sum() - mascara.sum()) // 2  # se descuenta la diagonal

        sub = [r for r in self._csv("exp_b_submuestras.csv") if r["serie"] == "todos"]
        self.assertEqual([int(r[f"pares_t{u}"]) for r in sub], [pares(grupo == g) for g in range(K)])
        blo = [r for r in self._csv("exp_b_bloques.csv") if r["serie"] == "todos"]
        self.assertEqual([int(r["imagenes"]) for r in blo], [n // Q] * Q)
        self.assertEqual([int(r[f"pares_t{u}"]) for r in blo], [pares(bloque == q) for q in range(Q)])
        fila = next(r for r in self._csv("exp_b_incertidumbre.csv") if r["serie"] == "todos" and int(r["umbral"]) == u)
        self.assertEqual(int(fila["pares"]), pares(np.ones(n, bool)))
        en_bloques = [pares(bloque == q) for q in range(Q)]
        self.assertEqual((int(fila["bloques_pares_min"]), int(fila["bloques_pares_max"])), (min(en_bloques), max(en_bloques)))
        # el cociente de un bloque es su recuento entre los pares que espera el modelo en ese bloque
        esperados = (n // Q) * (n // Q - 1) / 2 * modelos.cola("peso_fijo_dc", u)
        self.assertAlmostEqual(float(fila["bloques_cociente_dc_max"]), max(en_bloques) / esperados, delta=0.001)

    def test_cociente_solo_si_el_modelo_espera_al_menos_un_par(self):
        n = 400
        escribir_datos(self.datos, huellas_al_azar(n, 9))
        experimentos.colisiones(self.datos, self.res)
        experimentos.contraste(self.res)
        pares, con, sin = n * (n - 1) // 2, 0, 0
        for r in self._csv("contraste.csv"):
            for m in modelos.NOMBRES:
                esperados = modelos.cola(m, int(r["umbral"])) * pares
                self.assertEqual(r[f"cociente_obs_{m}"] != "", esperados >= config.MIN_PARES_ESPERADOS)
                if r[f"cociente_obs_{m}"]:
                    self.assertAlmostEqual(float(r[f"cociente_obs_{m}"]), int(r["pares_observados"]) / esperados, delta=0.001)
                con, sin = con + (r[f"cociente_obs_{m}"] != ""), sin + (r[f"cociente_obs_{m}"] == "")
        self.assertTrue(con and sin)  # la prueba cubre los dos casos

    def test_bits_reproduce_el_modelo_de_peso_fijo(self):
        escribir_datos(self.datos, huellas_al_azar(5000, 8))
        experimentos.bits(self.datos, self.res)
        r = json.loads((self.res / "exp_bits_resumen.json").read_text(encoding="utf-8"))
        self.assertAlmostEqual(r["proporcion_esperada"], 31 / 63)
        self.assertAlmostEqual(r["correlacion_esperada"], -1 / 62)
        pos = self._csv("exp_bits_posiciones.csv")
        self.assertEqual(float(pos[0]["proporcion_unos"]), 1.0)                      # la posición 0 vale siempre 1
        self.assertTrue(all(abs(float(x["diferencia"])) < 0.03 for x in pos[1:]))   # las demás, cerca de 31/63
        corr = [float(x["correlacion"]) for x in self._csv("exp_bits_parejas.csv")]
        self.assertEqual(len(corr), 63 * 62 // 2)
        self.assertAlmostEqual(sum(corr) / len(corr), -1 / 62, delta=0.002)
        self.assertEqual(r["parejas_con_correlacion_mayor_de"], {"0.1": 0, "0.2": 0})

    def test_bits_detecta_una_posicion_y_una_pareja_que_se_apartan(self):
        rng = np.random.default_rng(10)
        b = rng.integers(0, 2, (4000, 64), dtype=np.uint8)
        b[:, 0] = 1
        b[:, 12] = rng.random(4000) < 0.8      # la posición 12 vale 1 en el 80 % de las huellas
        b[:, 9] = 1 - b[:, 5]                  # la posición 9 es siempre la contraria de la 5
        escribir_datos(self.datos, b)
        experimentos.bits(self.datos, self.res)
        r = json.loads((self.res / "exp_bits_resumen.json").read_text(encoding="utf-8"))
        self.assertEqual(r["posiciones_mas_alejadas"][0]["posicion"], 12)
        self.assertGreaterEqual(r["posiciones_a_mas_de"]["0.02"], 1)
        self.assertEqual(r["parejas_mas_relacionadas"][0], {"posiciones": [5, 9], "correlacion": -1.0})
        self.assertEqual(r["parejas_con_correlacion_mayor_de"]["0.2"], 1)

    def test_concentracion_cuenta_pares_por_imagen(self):
        self.res.mkdir(parents=True)
        # la imagen «h» aparece en tres pares; «x»-«y» y «z»-«w» son pares aislados
        pares = [("h", "a"), ("h", "b"), ("c", "h"), ("x", "y"), ("z", "w")]
        with open(self.res / "exp_b_pares_cercanos.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["distancia", "distancia_aux_256", "posible_casi_duplicado", "id_a", "id_b", "url_a", "url_b"])
            w.writerows([10, 100, "no", a, b, "ua", "ub"] for a, b in pares)
        experimentos.concentracion(self.res)
        r = json.loads((self.res / "exp_b_concentracion.json").read_text(encoding="utf-8"))
        self.assertEqual((r["pares"], r["imagenes_en_algun_par"], r["imagenes_en_un_solo_par"]), (5, 8, 7))
        self.assertEqual((r["maximo_de_pares_de_una_imagen"], r["pares_aislados"]), (3, 2))
        self.assertEqual(r["pares_con_alguna_de_las_mas_repetidas"], 5)   # hay menos de 100 imágenes: todas cuentan

    def test_revision_seleccion_y_estimacion(self):
        self.res.mkdir(parents=True)
        estratos = {(8, "no"): 5, (10, "no"): 1000, (10, "si"): 3}
        with open(self.res / "exp_b_pares_cercanos.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["distancia", "distancia_aux_256", "posible_casi_duplicado", "id_a", "id_b", "url_a", "url_b"])
            for (dist, marca), cuantos in estratos.items():
                for k in range(cuantos):
                    w.writerow([dist, 40 if marca == "si" else 120, marca, f"a{dist}{marca}{k}", f"b{k}", "ua", "ub"])
        revision.preparar(self.res)
        sel = self._csv("revision/revision_pares.csv")
        por_estrato = {e: sum(r["estrato"] == e for r in sel) for e in ("8_no", "10_no", "10_si")}
        self.assertEqual(por_estrato, {"8_no": 5, "10_no": config.MAX_REVISION_POR_ESTRATO, "10_si": 3})
        self.assertIsNone(revision.estimar(self.res))  # todavía no hay clasificación
        vistos = {"8_no": 0, "10_no": 0, "10_si": 0}
        with open(self.res / "revision" / "clasificacion.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id_a", "id_b", "clasificacion"])
            for r in sel:
                e = r["estrato"]
                vistos[e] += 1
                c = {"8_no": "escena" if vistos[e] == 1 else "distintas",       # 1 de 5: misma escena
                     "10_no": "misma" if vistos[e] <= 40 else "distintas",      # 40 de 400: misma fotografía
                     "10_si": "misma"}[e]                                       # las 3 marcadas: misma fotografía
                w.writerow([r["id_a"], r["id_b"], c])
        est = revision.estimar(self.res)
        self.assertAlmostEqual(est[10]["misma"], 1000 * 40 / 400 + 3)
        self.assertAlmostEqual(est[8]["escena"], 1)
        self.assertTrue(est[8]["completo"] and est[10]["completo"])
        self.assertIn("revision-pares-", (self.res / "revision" / "revision.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
