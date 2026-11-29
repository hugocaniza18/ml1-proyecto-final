# Roya asiática de la soja y meteorología

Proyecto final de Machine Learning 1 · Ingeniería Electrónica · FIUNA · 2026

Dos tareas de clasificación retrospectiva sobre observaciones de Epagri/CIRAM y meteorología ERA5. h0 estima el estado registrado en la fecha de referencia. h7 estima el estado registrado siete días después e incluye positivos previos.

[Informe académico](reports/INFORME.md) · [Diccionario de datos](data/DICCIONARIO.md) · [Especificación y archivo experimental](reports/ESPECIFICACION.md)

## Resultados finales E7

| Horizonte | Modelo | Ventana | Predictores | Umbral | F1 histórico | F2 histórico | Recall histórico |
|---|---|---:|---:|---:|---:|---:|---:|
| h0 | Regresión logística E4-A, C=1 | 7 días | 21 | 0,29 | 0,6944 | 0,6831 | 0,6757 |
| h7 | Random Forest E3-A, profundidad 3, mínimo 5 por hoja | 7 días | 7 | 0,56 | 0,5946 | 0,5046 | 0,4583 |

E7 selecciona por F2 en tres folds temporales, con recall medio ≥ 0,80 y especificidad media ≥ 0,30. En el histórico, la referencia de persistencia h7 alcanza F1 0,7347 y recall 0,7500. La campaña histórica ya había sido observada. Las fechas de muestreo y disponibilidad de las etiquetas conservan incertidumbre, y ERA5 aporta meteorología retrospectiva. [Resultados congelados](results/e7/).

## Organización

| Ruta | Contenido |
|---|---|
| `data/raw/` y `data/interim/` | Monitoreo, respuestas horarias, diarios auditados y trazabilidad |
| `data/processed/` | Muestras base consolidadas, observaciones, exclusiones y particiones congeladas |
| `notebooks/` | [01 Datos y exploración](notebooks/01_datos_y_exploracion.ipynb), [02 Feature engineering](notebooks/02_feature_engineering.ipynb), [03 Modelado y evaluación](notebooks/03_modelado_y_evaluacion.ipynb) |
| `scripts/` | Procesamiento base, ejecución de notebooks y verificación de E7 |
| `results/e7/` | Selección, métricas, predicciones y evidencia congelada |
| `reports/` y `web/` | Informe, figuras y portal estático |

## Reproducir la entrega

Usá Python **3.12.13** y los insumos autorizados del proyecto. Desde la raíz, en PowerShell:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -B -m unittest discover -s tests -v
.\.venv\Scripts\python -B scripts/reproducir_e7.py --output-dir .cache/reproduccion/e7-01
```

La suite rápida verifica los artefactos guardados sin ajustar los modelos. El último comando vuelve a ejecutar E0–E7 con el protocolo existente. Usa un kernel limpio por notebook, verifica las huellas de entrada y contrasta las salidas con V1 y E7. El directorio elegido conserva las salidas por muestra, los notebooks ejecutados y sus registros `.stderr.log`. Para repetir, indicá otro subdirectorio nuevo.

Para consultar gráficos y resultados de una ejecución ya terminada, abrí los archivos `.ipynb` de su subcarpeta `notebooks/`. Estas copias locales incluyen salidas por muestra y quedan dentro de `.cache/`, fuera de Git y de las descargas públicas.

Para leer o ejecutar interactivamente, abrí los notebooks en orden 01 → 02 → 03 con el intérprete del entorno y elegí un mismo directorio nuevo mediante `ML1_RUN_DIR`. Al abrirlos desde la raíz o desde `notebooks/`, el valor por defecto es `.cache/reproduccion/manual`. El notebook 03 lee los artefactos generados por el 02.

La reconstrucción base opcional parte del monitoreo y de los diarios auditados en `data/interim/`. Para generar la tabla en un destino separado:

```powershell
.\.venv\Scripts\python -B scripts/procesar_datos.py --output-dir .cache/reproduccion/base-01
```

## Portal

El portal usa tablas agregadas y publica copias de los notebooks con las salidas de ejecución vacías. La exportación parte del informe, las figuras y los resultados guardados.

```powershell
.\.venv\Scripts\python -B web/tools/actualizar_descargas_informe.py
Set-Location web
npm.cmd ci
npm.cmd run typecheck
npm.cmd run build
```

La compilación estática queda en `web/out/`. Las condiciones de redistribución de las etiquetas siguen pendientes de aclaración. [Fuentes y limitaciones](reports/INFORME.md).
