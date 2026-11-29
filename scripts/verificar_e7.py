"""Comprueba integridad y equivalencia de la reproducción E7."""

import ast
import hashlib
import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
CANON = ROOT / "results/e7"
SPEC = ROOT / "results/manifiesto_e7.json"
NOTEBOOKS = (
    "01_datos_y_exploracion.ipynb",
    "02_feature_engineering.ipynb",
    "03_modelado_y_evaluacion.ipynb",
)
ATOL = 1e-8


def leer_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verificar_huellas():
    spec = leer_json(SPEC)
    huellas = leer_json(ROOT / "data/huellas.json")
    archivos = {
        f"data/raw/era5/{archivo}": digest
        for archivo, digest in huellas["horarios"].items()
    }
    archivos.update(spec["sha256"])
    for nombre, esperado in archivos.items():
        ruta = ROOT / nombre
        if not ruta.is_file() or hashlib.sha256(ruta.read_bytes()).hexdigest() != esperado:
            raise ValueError(f"Archivo ausente o alterado: {nombre}")


def comparar_tablas(actual, esperado, claves=None):
    if claves:
        actual = actual.sort_values(claves).reset_index(drop=True)
        esperado = esperado.sort_values(claves).reset_index(drop=True)
    pd.testing.assert_frame_equal(
        actual, esperado, check_dtype=False, check_exact=False, atol=ATOL, rtol=0,
    )


def verificar_referencia():
    """Comprueba las predicciones históricas guardadas sin entrenar."""
    base = pd.read_csv(ROOT / "data/processed/muestras.csv")
    particiones = leer_json(ROOT / "data/processed/particiones.json")
    seleccion = leer_json(CANON / "seleccion.json")
    familias = leer_json(CANON / "predictores.json")
    predicciones = pd.read_csv(CANON / "predicciones.csv")
    metricas = pd.read_csv(CANON / "metricas.csv").query("experimento == 'E7'")
    assert len(predicciones) == 112
    for modelo in seleccion:
        h = modelo["horizonte"]
        bloque = particiones[str(h)]["historico"]
        muestras = base.query("horizonte_dias == @h and ventana_dias == 7").set_index("muestra_id")
        p = predicciones.loc[predicciones.config.eq(modelo["config"])]
        assert p.muestra_id.tolist() == bloque["validation_ids"]
        assert p.y_real.tolist() == muestras.loc[bloque["validation_ids"], "y"].tolist()
        assert p.y_pred.tolist() == p.probabilidad.ge(modelo["umbral"]).astype(int).tolist()
        assert len(familias[f"h{h}"]) == modelo["n_features"]
        fila = metricas.loc[metricas.horizonte.eq(h)].iloc[0]
        conteos = pd.crosstab(p.y_real, p.y_pred).reindex(index=[0, 1], columns=[0, 1], fill_value=0)
        tn, fp, fn, tp = conteos.to_numpy().ravel().tolist()
        assert [tn, fp, fn, tp] == fila[["tn", "fp", "fn", "tp"]].tolist()
        recall = tp / (tp + fn)
        especificidad = tn / (tn + fp)
        derivadas = {
            "precision": tp / (tp + fp),
            "recall": recall,
            "especificidad": especificidad,
            "f1": 2 * tp / (2 * tp + fp + fn),
            "f2": 5 * tp / (5 * tp + fp + 4 * fn),
            "accuracy": (tn + tp) / len(p),
            "balanced_accuracy": (recall + especificidad) / 2,
            "roc_auc": roc_auc_score(p.y_real, p.probabilidad),
            "average_precision": average_precision_score(p.y_real, p.probabilidad),
        }
        for metrica, valor in derivadas.items():
            assert abs(fila[metrica] - valor) <= ATOL, (h, metrica)


def verificar_ejecucion(run):
    generado = run / "e7"
    assert leer_json(generado / "predictores.json") == leer_json(CANON / "predictores.json")
    comparar_tablas(
        pd.DataFrame(leer_json(generado / "seleccion.json")),
        pd.DataFrame(leer_json(CANON / "seleccion.json")),
    )
    for nombre in (
        "metricas", "predicciones", "busqueda_modelos", "seleccion_umbrales",
        "importancia_variables", "diagnostico_probabilidades",
    ):
        actual, esperado = (
            pd.read_csv(carpeta / f"{nombre}.csv") for carpeta in (generado, CANON)
        )
        if "parametros" in esperado:
            for tabla in (actual, esperado):
                tabla["parametros"] = tabla["parametros"].map(ast.literal_eval)
        comparar_tablas(actual, esperado)

    evidencia = run / "evidencia"
    v1 = pd.read_csv(ROOT / "results/metricas.csv")
    metricas = [
        "f1", "precision", "recall", "accuracy", "balanced_accuracy",
        "roc_auc", "average_precision", "tn", "fp", "fn", "tp",
    ]
    for etapa, rol, cantidad in (("validacion", "validacion", 24), ("historico", "historico", 8)):
        actual = pd.read_csv(evidencia / f"e0_{etapa}.csv")
        claves = ["config", "fold"] if etapa == "validacion" else ["config"]
        esperado = v1.loc[v1.rol.eq(rol) & v1.config.isin(actual.config)]
        if etapa == "validacion":
            esperado = esperado.assign(fold=esperado.fold.astype(int))
        assert len(actual) == len(esperado) == cantidad
        comparar_tablas(actual[claves + metricas], esperado[claves + metricas], claves)

    for nombre, cantidad in (
        ("e5_folds", 252), ("e5_predicciones_cv", 15_330),
        ("e7_umbrales_por_fold", 25_452), ("e7_resumen_umbrales", 8_484),
    ):
        assert len(pd.read_csv(evidencia / f"{nombre}.csv")) == cantidad, nombre

    cv = pd.read_csv(evidencia / "e5_predicciones_cv.csv")
    particiones = leer_json(ROOT / "data/processed/particiones.json")
    muestras = pd.read_csv(ROOT / "data/processed/muestras.csv")
    etiquetas = muestras.set_index(["muestra_id", "ventana_dias"])["y"]
    for (_, _, h, w, fold), grupo in cv.groupby(
        ["experimento", "config", "horizonte", "ventana", "fold"]
    ):
        assert grupo.muestra_id.tolist() == particiones[str(h)][str(fold)]["validation_ids"]
        assert grupo.y_real.tolist() == etiquetas.loc[list(zip(grupo.muestra_id, [w] * len(grupo)))].tolist()

    agregados = leer_json(run / "eda/portal.json")
    publicados = leer_json(ROOT / "results/eda/portal.json")
    assert agregados["classes"] == publicados["classes"]
    assert agregados["coverage"] == publicados["coverage"]
    comparar_tablas(
        pd.DataFrame(agregados["correlations"]), pd.DataFrame(publicados["correlations"])
    )
