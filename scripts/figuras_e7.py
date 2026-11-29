"""Figuras agregadas a partir de las predicciones históricas de E7."""

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import (
    ConfusionMatrixDisplay, average_precision_score, precision_recall_curve,
    roc_auc_score, roc_curve,
)


def generar_figuras(predicciones, salida):
    salida.mkdir(parents=True, exist_ok=True)
    datos = pd.read_csv(predicciones)
    figuras, matrices = plt.subplots(1, 2, figsize=(8, 3.7), layout="constrained")
    curvas, (roc, pr) = plt.subplots(1, 2, figsize=(9, 3.7), layout="constrained")
    colores = {0: "#287063", 7: "#b86449"}
    nombres = {0: "h0 · Regresión logística", 7: "h7 · Random Forest"}
    for (h, grupo), matriz in zip(datos.groupby("horizonte"), matrices):
        nombre = nombres[h]
        ConfusionMatrixDisplay.from_predictions(
            grupo.y_real, grupo.y_pred, labels=[0, 1], display_labels=["Negativo", "Positivo"],
            cmap="Greens", colorbar=False, ax=matriz,
        )
        matriz.set(title=nombre, xlabel="Clase predicha", ylabel="Clase real")
        fpr, tpr, _ = roc_curve(grupo.y_real, grupo.probabilidad)
        auc = roc_auc_score(grupo.y_real, grupo.probabilidad)
        roc.plot(fpr, tpr, color=colores[h], label=f"h{h} (AUC {auc:.4f})")
        precision, recall, _ = precision_recall_curve(grupo.y_real, grupo.probabilidad)
        ap = average_precision_score(grupo.y_real, grupo.probabilidad)
        pr.step(recall, precision, where="post", color=colores[h], label=f"h{h} (AP {ap:.4f})")
    roc.plot([0, 1], [0, 1], linestyle=":", color="#777777")
    roc.set(title="Curva ROC", xlabel="Tasa de falsos positivos", ylabel="Recall")
    pr.set(title="Curva precisión–recall", xlabel="Recall", ylabel="Precisión")
    roc.legend(loc="lower right")
    pr.legend(loc="lower left")
    for nombre, figura in (("e7_confusion", figuras), ("e7_curvas", curvas)):
        figura.savefig(salida / f"{nombre}.png", dpi=140)
        plt.close(figura)
