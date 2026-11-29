# Especificación de la entrega E7

## Referencias y trazabilidad

El cierre experimental es `7a471cf46b40f6eb09172b6414120a742c141f34`. El manifiesto declara las huellas de los insumos y los ocho artefactos congelados. Las 66 respuestas horarias se verifican con `data/huellas.json`. El manifiesto de datos procesados se conserva como inventario histórico de la etapa que generó las muestras. Los finales de línea fijados en `.gitattributes` preservan las huellas al extraer los archivos de Git.

[Manifiesto E7](../results/manifiesto_e7.json) · [Huellas históricas](../data/huellas.json)

| Artefacto congelado | Contenido |
|---|---|
| `seleccion.json` y `predictores.json` | Configuración, umbral, métricas CV y orden de los predictores finales |
| `metricas.csv` | Comparación histórica de E0, E1, E6, E7 y referencias. Para las filas E7, ventana y tamaño se obtienen de la selección y de TN+FP+FN+TP. |
| `predicciones.csv` | Probabilidades, etiquetas y predicciones históricas finales por muestra |
| `busqueda_modelos.csv` | Resumen de E5 por familia de predictores y configuración |
| `seleccion_umbrales.csv` | Mejor umbral elegible por familia y configuración en E7 |
| `diagnostico_probabilidades.csv` e `importancia_variables.csv` | Diagnósticos de candidatos E6 |

## Contratos de ejecución

| Control | Evidencia exigida |
|---|---|
| Datos | 1.580 filas con claves únicas `(muestra_id, ventana_dias)`. 428 muestras h0 y 362 h7 por ventana. Etiqueta e identidad equivalentes en las dos ventanas del horizonte. |
| Meteorología | 22 ubicaciones, 177.264 horas, cobertura exacta de 168 o 336 horas hasta t−1. Diez predictores reconstruidos con diferencia absoluta máxima de 1e−8. Se conservan los valores originales en el modelado. |
| Particiones | IDs y orden de `particiones.json`. Tres folds dentro de desarrollo. Roles disjuntos. Más de 14 días entre la última etiqueta de entrenamiento y la primera referencia de evaluación. |
| E0 y E5 | E0 verifica 24 resultados CV y 8 históricos. E5 reproduce 84 combinaciones, 252 resultados por fold y 15.330 predicciones CV. |
| E7 | 25.452 filas de evaluación por fold y umbral, 8.484 resúmenes y 57 candidatos ganadores por familia y configuración. Selección y familias exactas. Las 112 predicciones históricas conservan ID, orden, etiqueta y clase. Tolerancia absoluta de 1e−8 para probabilidades y métricas. |
| Publicación | El portal lee E7 y los agregados de EDA. Las tres descargas corresponden al código académico y se exportan con salidas vacías. El ZIP contiene el HTML autocontenido. |

La regeneración completa escribe sus tablas de E0 a E7, los notebooks ejecutados y los CSV individuales dentro de la caché local. Las estadísticas de CV se promedian por fold. E5 y E7 reutilizan los mismos folds y la evaluación histórica conserva su alcance retrospectivo.

## Configuración de los estimadores finales

Los dos modelos ajustan con los IDs de desarrollo en su orden congelado. La configuración efectiva incluye los valores por defecto del scikit-learn fijado.

- **h0.** `StandardScaler(copy=True, with_mean=True, with_std=True)`, seguido de `LogisticRegression` con `C=1`, `max_iter=3000`, `random_state=42`, `solver="lbfgs"`, `tol=0.0001`, `fit_intercept=True`, `intercept_scaling=1`, `l1_ratio=0.0`, `penalty="deprecated"`, `class_weight=None`, `n_jobs=None`, `dual=False`, `warm_start=False` y `verbose=0`.
- **h7.** `RandomForestClassifier` con `n_estimators=300`, `random_state=42`, `n_jobs=1`, `max_depth=3`, `min_samples_leaf=5`, `min_samples_split=2`, `criterion="gini"`, `max_features="sqrt"`, `bootstrap=True`, `ccp_alpha=0.0`, `min_impurity_decrease=0.0`, `min_weight_fraction_leaf=0.0`, `max_leaf_nodes=None`, `max_samples=None`, `class_weight=None`, `monotonic_cst=None`, `oob_score=False`, `warm_start=False` y `verbose=0`.

## Archivo experimental en Git

El commit de referencia conserva los notebooks anteriores, el monolito con sus salidas, el informe V1, sus figuras, scripts, tests, dependencias y todos los resultados V1/V2 que estaban versionados. Las tres referencias V1 de selección, métricas y entorno siguen disponibles en `results/` porque E0 las lee. Los archivos en el grupo `experimento` de `data/huellas.json` se interpretan respecto al cierre histórico. Los ocho modelos V1 y su CSV de predicciones individuales ya estaban ausentes del checkout auditado.

| Evidencia histórica | Ruta en el commit de referencia |
|---|---|
| Evidencia íntegra E0–E7, incluidas salidas de celdas | `notebooks/04_reproduccion.ipynb` |
| Auditoría, EDA, evaluación V1 y comparación V2 | `notebooks/01_auditoria.ipynb`, `notebooks/02_exploracion.ipynb`, `notebooks/03_evaluacion.ipynb` |
| Variantes de muestras y favorabilidad V2 | `data/processed/muestras_h*`, `data/processed/v2/` |
| Búsquedas, agregados y resultados previos | `results/busquedas/`, `results/academicos/`, `results/eda/`, `results/v2/` |
| Ejecución previa y presentación académica V1 | `scripts/entrenar.py`, `scripts/evaluar.py`, `requirements.txt`, `reports/INFORME.md`, `reports/figuras/`, `web/public/academico/` |

```powershell
git show 7a471cf:reports/INFORME.md
git ls-tree -r --name-only 7a471cf -- notebooks results reports
```
