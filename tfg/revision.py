"""Revisión visual de los pares cercanos del experimento B.

Trabajo Fin de Estudios, Grado en Ingeniería Informática (UNIR).
Autor: LPM. Licencia: MIT.

Un par de imágenes con huellas muy próximas puede ser la misma fotografía en
dos ficheros distintos (casi duplicado) o dos imágenes realmente distintas
(colisión). La huella auxiliar de 256 bits solo ordena el trabajo; la decisión
se toma mirando las imágenes. Este módulo:

* elige qué pares se revisan: todos los de cada estrato (distancia y marca de
  posible casi duplicado) si no pasan de MAX_REVISION_POR_ESTRATO y, si pasan,
  una selección al azar de ese tamaño;
* genera una página (revision.html) que muestra cada par, uno junto a otro, en
  orden aleatorio y sin indicar su distancia, para clasificarlo con el teclado;
* a partir de la clasificación exportada (clasificacion.csv) estima cuántos
  pares de cada distancia son la misma fotografía, la misma escena o imágenes
  sin relación.

Las imágenes se cargan en el navegador desde su ubicación pública; no se guardan.
"""
import csv
import json
import random
from pathlib import Path

from . import config

CAMPOS = ["n", "estrato", "distancia", "distancia_aux_256", "posible_casi_duplicado", "pares_en_el_estrato",
          "id_a", "id_b", "url_a", "url_b"]
DECIDIDAS = ("misma", "escena", "distintas")


def _leer(ruta):
    with open(ruta, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _estratos(dir_res):
    """Pares de hasta UMBRAL_LISTADO bits agrupados por (distancia, marca de posible casi duplicado)."""
    estratos = {}
    for r in _leer(Path(dir_res) / "exp_b_pares_cercanos.csv"):
        estratos.setdefault((int(r["distancia"]), r["posible_casi_duplicado"]), []).append(r)
    return estratos


def preparar(dir_res):
    """Escribe revision/revision_pares.csv (la selección) y revision/revision.html (la página)."""
    dir_rev = Path(dir_res) / "revision"
    dir_rev.mkdir(parents=True, exist_ok=True)
    # Paso 1: de cada estrato, todos los pares o, si son demasiados, una selección al azar
    seleccion, total = [], 0
    for (d, marca), pares in sorted(_estratos(dir_res).items()):
        total += len(pares)
        elegidos = sorted(pares, key=lambda r: (r["id_a"], r["id_b"]))
        if len(elegidos) > config.MAX_REVISION_POR_ESTRATO:
            elegidos = random.Random(f"{config.SEMILLA}:{d}:{marca}").sample(elegidos, config.MAX_REVISION_POR_ESTRATO)
        seleccion += [dict(r, estrato=f"{d}_{marca}", pares_en_el_estrato=len(pares)) for r in elegidos]
    # Paso 2: barajar la selección y guardarla en revision_pares.csv
    random.Random(config.SEMILLA).shuffle(seleccion)  # orden de revisión al azar
    with open(dir_rev / "revision_pares.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS, extrasaction="ignore")
        w.writeheader()
        for k, r in enumerate(seleccion, 1):
            w.writerow(dict(r, n=k))
    # Paso 3: generar la página, con la lista de pares incluida dentro del propio fichero
    pares = [{"a": r["url_a"], "b": r["url_b"], "ia": r["id_a"], "ib": r["id_b"],
              "d": int(r["distancia"]), "x": int(r["distancia_aux_256"])} for r in seleccion]
    clave = f"{config.SEMILLA}-{len(pares)}-{pares[0]['ia'] if pares else ''}"
    html = PAGINA.replace("__PARES__", json.dumps(pares)).replace("__CLAVE__", json.dumps(clave))
    (dir_rev / "revision.html").write_text(html, encoding="utf-8")
    print(f"Revisión: {len(seleccion)} pares seleccionados de {total} con distancia de hasta "
          f"{config.UMBRAL_LISTADO} bits. Abre {dir_rev / 'revision.html'} en el navegador.")


def estimar(dir_res):
    """Reparto estimado de los pares de cada distancia a partir de la clasificación visual.

    Devuelve None si todavía no existe revision/clasificacion.csv. Si existe,
    devuelve {distancia: {"misma": x, "escena": y, "completo": bool}} y escribe
    revision/revision_resumen.csv. En cada estrato con N pares, de los que se
    han clasificado m y k han resultado de una categoría, se estima que son de
    esa categoría N * k / m pares. Si se revisaron todos, es un recuento exacto.
    """
    dir_rev = Path(dir_res) / "revision"
    if not (dir_rev / "clasificacion.csv").exists() or not (dir_rev / "revision_pares.csv").exists():
        return None
    # Paso 1: leer la clasificación hecha a ojo y contar, en cada estrato, cuántos pares hay de cada categoría
    clas = {(r["id_a"], r["id_b"]): r["clasificacion"] for r in _leer(dir_rev / "clasificacion.csv")}
    cuenta = {}
    for r in _leer(dir_rev / "revision_pares.csv"):
        e = cuenta.setdefault((int(r["distancia"]), r["posible_casi_duplicado"]),
                              {"N": int(r["pares_en_el_estrato"]), "sel": 0, **{c: 0 for c in config.CATEGORIAS_REVISION}})
        e["sel"] += 1
        c = clas.get((r["id_a"], r["id_b"]), "")
        if c in e:
            e[c] += 1
    # Paso 2: trasladar las proporciones de lo revisado a todos los pares del estrato
    por_distancia = {d: {"misma": 0.0, "escena": 0.0, "completo": True} for d, _ in _estratos(dir_res)}
    filas = []
    for (d, marca), e in sorted(cuenta.items()):
        m = sum(e[c] for c in DECIDIDAS)
        fila = [d, marca, e["N"], e["sel"]] + [e[c] for c in config.CATEGORIAS_REVISION] + [e["sel"] - m - e["duda"]]
        for c in ("misma", "escena"):
            if m:
                prop = e[c] / m
                # margen al 95 %, con la corrección por haber revisado m de los N pares del estrato
                margen = 1.96 * (prop * (1 - prop) / m) ** 0.5 * ((e["N"] - m) / max(e["N"] - 1, 1)) ** 0.5
                por_distancia[d][c] += e["N"] * prop
                fila += [f"{prop:.4f}", f"{margen:.4f}", f"{e['N'] * prop:.1f}"]
            else:
                por_distancia[d]["completo"] = False
                fila += ["", "", ""]
        filas.append(fila)
    # Paso 3: guardar el detalle por estrato
    with open(dir_rev / "revision_resumen.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["distancia", "posible_casi_duplicado", "pares", "seleccionados"] + list(config.CATEGORIAS_REVISION)
                   + ["sin_clasificar", "prop_misma", "margen95_misma", "estimados_misma",
                      "prop_escena", "margen95_escena", "estimados_escena"])
        w.writerows(filas)
    return por_distancia


# Página de revisión. Es un único fichero HTML con sus estilos y su programa (JavaScript): muestra el par
# actual, guarda en el navegador la categoría elegida y permite exportar la clasificación a un CSV.
# Las marcas __PARES__ y __CLAVE__ se sustituyen al generar la página.
PAGINA = r"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Revisión de pares cercanos</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font: 15px/1.4 system-ui, -apple-system, "Segoe UI", sans-serif; background: #f3f3f1; color: #111; }
  header, footer { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; padding: 10px 16px; background: #fff; }
  header { border-bottom: 1px solid #d5d5d0; }
  footer { border-top: 1px solid #d5d5d0; }
  main { display: flex; gap: 6px; padding: 6px; height: calc(100vh - 250px); min-height: 260px; }
  main div { flex: 1; display: flex; align-items: center; justify-content: center; background: #1d1d1b; min-width: 0; }
  main img { max-width: 100%; max-height: 100%; object-fit: contain; }
  button { font: inherit; padding: 9px 13px; border: 1px solid #77756f; border-radius: 6px; background: #fff; color: #111; cursor: pointer; }
  button:focus-visible { outline: 3px solid #2a78d6; outline-offset: 2px; }
  button.elegida { background: #1c5cab; border-color: #1c5cab; color: #fff; }
  kbd { font: inherit; font-weight: 600; border: 1px solid currentColor; border-radius: 4px; padding: 0 5px; margin-right: 6px; }
  .hueco { flex: 1; }
  #datos, #ayuda { color: #52514e; }
  #ayuda { flex-basis: 100%; margin: 0; }
</style>
</head>
<body>
<header>
  <strong>Par <span id="n"></span> de <span id="total"></span></strong>
  <span id="hechos"></span>
  <button id="ant">← Anterior</button>
  <button id="sig">Siguiente →</button>
  <button id="pend">Primero sin clasificar</button>
  <span class="hueco"></span>
  <label><input type="checkbox" id="ver"> Mostrar distancias</label>
  <span id="datos"></span>
  <button id="exportar">Exportar clasificacion.csv</button>
  <label>Recuperar: <input type="file" id="importar" accept=".csv"></label>
</header>
<main>
  <div><img id="a" alt="Imagen A del par"></div>
  <div><img id="b" alt="Imagen B del par"></div>
</main>
<footer>
  <button data-c="misma"><kbd>1</kbd>La misma fotografía</button>
  <button data-c="escena"><kbd>2</kbd>Misma escena o serie</button>
  <button data-c="distintas"><kbd>3</kbd>Imágenes distintas</button>
  <button data-c="duda"><kbd>4</kbd>Duda o no carga</button>
  <p id="ayuda">1: otro fichero de la misma foto (recomprimida, reescalada, recortada o retocada).
  2: fotos distintas del mismo motivo (ráfaga, serie, mismo objeto desde casi el mismo sitio).
  3: imágenes sin relación. Las flechas del teclado pasan de un par a otro. La clasificación se guarda
  en este navegador; expórtala de vez en cuando y, al terminar, deja el fichero en la carpeta revision.</p>
</footer>
<script>
const P = __PARES__, CLAVE = "revision-pares-" + __CLAVE__;
let C = {}, i = 0;
try { C = JSON.parse(localStorage.getItem(CLAVE) || "{}"); } catch (e) {}
const $ = id => document.getElementById(id), id = p => p.ia + "|" + p.ib;
function guardar() { try { localStorage.setItem(CLAVE, JSON.stringify(C)); } catch (e) {} }
function pinta() {
  if (!P.length) { $("n").textContent = 0; $("total").textContent = 0; return; }
  const p = P[i];
  $("a").src = p.a; $("b").src = p.b;
  $("n").textContent = i + 1; $("total").textContent = P.length;
  $("hechos").textContent = "(" + P.filter(q => C[id(q)]).length + " clasificados)";
  $("datos").textContent = $("ver").checked ? "64 bits: " + p.d + " · 256 bits: " + p.x : "";
  document.querySelectorAll("button[data-c]").forEach(b => b.classList.toggle("elegida", C[id(p)] === b.dataset.c));
  if (i + 1 < P.length) { new Image().src = P[i + 1].a; new Image().src = P[i + 1].b; }
}
function ir(k) { i = Math.max(0, Math.min(P.length - 1, k)); pinta(); }
function clasifica(c) { if (!P.length) return; C[id(P[i])] = c; guardar(); ir(i + 1); }
document.querySelectorAll("button[data-c]").forEach(b => b.onclick = () => clasifica(b.dataset.c));
$("ant").onclick = () => ir(i - 1);
$("sig").onclick = () => ir(i + 1);
$("pend").onclick = () => { const k = P.findIndex(q => !C[id(q)]); ir(k < 0 ? P.length - 1 : k); };
$("ver").onchange = pinta;
$("exportar").onclick = () => {
  const filas = ["id_a,id_b,clasificacion"].concat(P.filter(q => C[id(q)]).map(q => q.ia + "," + q.ib + "," + C[id(q)]));
  const enlace = document.createElement("a");
  enlace.href = URL.createObjectURL(new Blob([filas.join("\n") + "\n"], { type: "text/csv" }));
  enlace.download = "clasificacion.csv";
  enlace.click();
};
$("importar").onchange = e => {
  const lector = new FileReader();
  lector.onload = () => {
    lector.result.split(/\r?\n/).slice(1).forEach(l => { const t = l.split(","); if (t.length === 3) C[t[0] + "|" + t[1]] = t[2]; });
    guardar(); pinta();
  };
  if (e.target.files[0]) lector.readAsText(e.target.files[0]);
};
document.addEventListener("keydown", e => {
  if (e.target.tagName === "INPUT") return;
  const c = { "1": "misma", "2": "escena", "3": "distintas", "4": "duda" }[e.key];
  if (c) clasifica(c);
  else if (e.key === "ArrowLeft") ir(i - 1);
  else if (e.key === "ArrowRight") ir(i + 1);
});
$("pend").onclick();
</script>
</body>
</html>
"""
