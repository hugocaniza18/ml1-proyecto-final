"""Regla de selección de E7 aplicada exclusivamente a predicciones de CV."""

import numpy as np
import pandas as pd


def seleccionar_e7(predicciones_cv, resumen_busqueda):
    if set(predicciones_cv["fold"]) != {1, 2, 3}:
        raise ValueError("La selección E7 admite únicamente los folds de validación 1, 2 y 3.")
    umbrales = np.linspace(0, 1, 101)
    por_fold = []
    claves = ["experimento", "config", "horizonte", "ventana"]

    for valores, grupo in predicciones_cv.groupby([*claves, "fold"]):
        y = grupo["y_real"].to_numpy()
        prob = grupo["probabilidad"].to_numpy()
        pred = prob[:, None] >= umbrales
        positivos = y[:, None] == 1
        negativos = y[:, None] == 0
        tp = (pred & positivos).sum(axis=0)
        fp = (pred & negativos).sum(axis=0)
        fn = (~pred & positivos).sum(axis=0)
        tn = (~pred & negativos).sum(axis=0)
        recall = tp / (tp + fn)
        especificidad = tn / (tn + fp)
        por_fold.append(pd.DataFrame({
            **dict(zip([*claves, "fold"], valores)),
            "umbral": umbrales,
            "f1": 2 * tp / np.maximum(2 * tp + fp + fn, 1),
            "f2": 5 * tp / np.maximum(5 * tp + fp + 4 * fn, 1),
            "precision": tp / np.maximum(tp + fp, 1),
            "recall": recall,
            "especificidad": especificidad,
            "balanced_accuracy": (recall + especificidad) / 2,
        }))

    resultados = pd.concat(por_fold, ignore_index=True)
    resumen = resultados.groupby([*claves, "umbral"], as_index=False).agg(
        f1_medio=("f1", "mean"),
        f2_medio=("f2", "mean"),
        f2_std=("f2", lambda valores: valores.std(ddof=0)),
        precision_media=("precision", "mean"),
        recall_medio=("recall", "mean"),
        especificidad_media=("especificidad", "mean"),
        balanced_accuracy_media=("balanced_accuracy", "mean"),
    )
    resumen = resumen.merge(
        resumen_busqueda[[
            "experimento", "config", "algoritmo", "n_features", "parametros",
            "roc_auc_medio", "average_precision_media",
        ]],
        on=["experimento", "config"],
        validate="many_to_one",
    )
    candidatos = resumen[
        (resumen["recall_medio"] >= 0.80)
        & (resumen["especificidad_media"] >= 0.30)
    ].sort_values(
        ["f2_medio", "balanced_accuracy_media", "roc_auc_medio", "n_features"],
        ascending=[False, False, False, True],
    )
    mejores = candidatos.drop_duplicates(["experimento", "config"])
    seleccion = mejores.drop_duplicates("horizonte").sort_values("horizonte")
    if seleccion["horizonte"].tolist() != [0, 7]:
        raise ValueError("Algún horizonte no cumple las restricciones E7.")
    return resultados, resumen, mejores, seleccion
