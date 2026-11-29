# Roya de soja y clima

Machine Learning 1 (23433) · Ingeniería Electrónica · FIUNA, Universidad Nacional de Asunción · 2026.

Hugo Rene Caniza Portillo · hcaniza@fiuna.edu.py · [GitHub](https://github.com/hugocaniza18)

Ruben Dario Lopez Sanabria · rubenlopez@fiuna.edu.py · [GitHub](https://github.com/Rub3nL0pez)

[Repositorio del proyecto](https://github.com/hugocaniza18/ml1-proyecto-final)

## Resumen

Evaluamos si la meteorología anterior permite clasificar el estado registrado de roya asiática de la soja en la fecha de referencia (h0) y siete días después (h7). E7 seleccionó por validación temporal una regresión logística para h0 y un Random Forest para h7. En la evaluación histórica, ambos mejoraron F1, F2 y recall frente a los modelos meteorológicos originales. En h7, la persistencia del estado registrado obtuvo mejores F1 y recall que E7. La evaluación es retrospectiva y su alcance es académico.

## 1. Datos y exploración

Las etiquetas proceden de Epagri/CIRAM Agroconnect y la meteorología de respuestas horarias ERA5 obtenidas mediante Open-Meteo, en horario local de São Paulo. El original deduplicado incluye 650 registros, con 211 positivos, 217 negativos y 222 sin evaluación. Los 23 identificadores de punto corresponden a 22 ubicaciones según las coordenadas. Las condiciones de redistribución de las etiquetas siguen pendientes de aclaración. La entrega web usa resultados agregados. [Epagri/CIRAM](https://ciram.epagri.sc.gov.br/agroconnect/) · [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api) · [Atribución meteorológica CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Para h0 se usa la etiqueta registrada en la fecha de referencia. Para h7 se exige una observación evaluada exactamente siete días después en la misma ubicación. Se excluyen los casos sin etiqueta utilizable o sin cobertura meteorológica suficiente. Las ventanas de 7 y 14 días terminan el día anterior a la referencia y comparten las muestras objetivo de cada horizonte.

| Horizonte | Muestras por ventana | Desarrollo | Purga histórica | Histórico | Positivos históricos |
|---|---:|---:|---:|---:|---:|
| h0 | 428 | 359 | 3 | 66 | 37 |
| h7 | 362 | 313 | 3 | 46 | 24 |

El análisis exploratorio usa las muestras de desarrollo. Las clases de desarrollo suman 188 negativas y 171 positivas para h0, y 157 negativas y 156 positivas para h7. La cobertura varía por fecha, ubicación y campaña. En h0 hay meses sin registros entre febrero y julio de 2025. La ausencia de registros describe el seguimiento disponible.

## 2. Predictores

Se consolidaron 177.264 registros horarios de tres lotes ERA5. Los manifiestos vinculan las coordenadas solicitadas con cada respuesta. Se verificó la cobertura de las 1.580 ventanas y se reconstruyeron los diez predictores originales. El modelado conserva sus valores base y agrega los predictores derivados según la etapa.

| Familia | Predictores | Descripción |
|---|---:|---|
| Base E0 | 10 | Resúmenes de humedad, temperatura, precipitación y viento |
| Favorabilidad E3-A | 7 | Horas, rachas, eventos y días bajo condiciones meteorológicas favorables |
| Punto de rocío | 4 | Punto de rocío y depresión medios, horas cerca de saturación y horas favorables según rocío |
| Variabilidad | 6 | Desviaciones, amplitud térmica diaria, días lluviosos y máxima precipitación diaria |
| Tendencias | 5 | Diferencias entre las dos semanas anteriores a la fecha de referencia |

E3-B combina los diez predictores base y la favorabilidad. E4-A agrega punto de rocío a E3-B. E4-B agrega variabilidad a E3-B, E4-C agrega tendencias y E4-D incorpora las tres familias. En E3-A, la combinación favorable exige temperatura entre 15 y 28 °C y humedad relativa de al menos 90 %. Un evento exige seis horas consecutivas favorables y un día favorable acumula seis horas. En este proyecto se usa la humedad relativa como aproximación al mojado foliar, una variable estudiada en la bibliografía por su relación con la roya (Del Ponte y Esker, 2008, y Melching et al., 1989).

## 3. Validación y evolución experimental

Se mantuvieron tres bloques temporales de validación con entrenamiento creciente y una purga de 14 días. La evaluación histórica abarca enero–marzo de 2026. La estandarización de la regresión logística se ajusta dentro del pipeline de cada fold. Los modelos de árboles conservan 300 estimadores y la semilla utilizada es 42.

| Etapa | Evidencia |
|---|---|
| E0 | Reproducción de las ocho configuraciones originales al umbral 0,50, con mayoría, siempre positivo y persistencia h7 como referencias |
| E1 | Comparación de umbrales elegidos con probabilidades de validación |
| E2 | Comparación de pesos de clase en validación |
| E3 y E4 | Evaluación de favorabilidad y familias adicionales en las mismas particiones |
| E5 | Búsqueda de LR, Random Forest y Extra Trees por ROC AUC medio en validación |
| E6 | Evaluación histórica de candidatos, diagnóstico de probabilidades e importancia por permutación en validación |
| E7 | Selección de modelos y umbrales orientada a detectar positivos y evaluación histórica de los dos ganadores |

E7 reutiliza las predicciones por fold de las 84 configuraciones E5. Examina 101 umbrales de 0 a 1, con predicción positiva cuando la probabilidad es mayor o igual al umbral. Las métricas se promedian por fold. Los candidatos deben alcanzar recall medio ≥ 0,80 y especificidad media ≥ 0,30. Se ordenan por F2, balanced accuracy y ROC AUC, todos de mayor a menor, y luego por menor número de predictores. Se selecciona un candidato por horizonte antes de su ajuste con el desarrollo completo y su evaluación histórica.

## 4. Resultados E7

| Horizonte | Modelo y configuración | Ventana | Predictores | Umbral | F1 CV | F2 CV | Recall CV | Especificidad CV |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| h0 | Regresión logística E4-A, C=1 | 7 días | 21 | 0,29 | 0,6793 | 0,8148 | 0,9417 | 0,3568 |
| h7 | Random Forest E3-A, profundidad máxima 3 y mínimo 5 por hoja | 7 días | 7 | 0,56 | 0,6465 | 0,7768 | 0,8996 | 0,3055 |

| Horizonte | N | F1 | F2 | Precisión | Recall | Especificidad | Balanced accuracy | ROC AUC | AP | TN / FP / FN / TP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| h0 | 66 | 0,6944 | 0,6831 | 0,7143 | 0,6757 | 0,6552 | 0,6654 | 0,6878 | 0,6709 | 19 / 10 / 12 / 25 |
| h7 | 46 | 0,5946 | 0,5046 | 0,8462 | 0,4583 | 0,9091 | 0,6837 | 0,6383 | 0,7082 | 20 / 2 / 13 / 11 |

![Matrices de confusión de los modelos finales E7](figuras/e7_confusion.png)

![Curvas ROC y precisión–recall históricas de E7](figuras/e7_curvas.png)

| Horizonte y referencia | F1 | F2 | Recall | Especificidad | Falsos negativos |
|---|---:|---:|---:|---:|---:|
| h0 · E0, RF de 7 días | 0,3846 | 0,3067 | 0,2703 | 0,8276 | 27 |
| h0 · Mayoría | 0,0000 | 0,0000 | 0,0000 | 1,0000 | 37 |
| h0 · Siempre positivo | 0,7184 | 0,8645 | 1,0000 | 0,0000 | 0 |
| h7 · E0, LR de 14 días | 0,4848 | 0,3810 | 0,3333 | 0,9545 | 16 |
| h7 · Mayoría | 0,0000 | 0,0000 | 0,0000 | 1,0000 | 24 |
| h7 · Siempre positivo | 0,6857 | 0,8451 | 1,0000 | 0,0000 | 0 |
| h7 · Persistencia | 0,7347 | 0,7438 | 0,7500 | 0,6818 | 6 |

## 5. Conclusiones

Frente a E0, E7 reduce de 27 a 12 los falsos negativos en h0 y de 16 a 13 en h7, a cambio de más falsos positivos en ambos horizontes. La regla siempre positiva muestra por qué conviene interpretar F1 y F2 junto con la especificidad y las matrices de confusión.

En h7, la persistencia del estado registrado en la fecha de referencia detecta 18 de 24 positivos. E7 detecta 11. La persistencia obtiene mayor F1 y recall en la evaluación histórica.

## 6. Limitaciones

- La búsqueda de E5 y la selección de E7 reutilizan los mismos folds. Sus métricas de CV describen el desarrollo y pueden ser optimistas. Las restricciones se aplican a la media de CV. El recall histórico cae a 0,6757 y 0,4583.
- La campaña histórica ya había sido observada durante el proyecto. Su población es pequeña, la cobertura es desigual y se repiten ubicaciones. La transferencia a nuevas campañas o ubicaciones requiere evidencia independiente.
- La etiqueta corresponde al resultado registrado. Las fechas de muestreo, confirmación y disponibilidad operativa conservan incertidumbre, también para el estado que usa la regla de persistencia. h7 estima el estado posterior, incluidos los positivos previos.
- ERA5 es retrospectivo y la humedad relativa aproxima el mojado foliar. Las asociaciones meteorológicas tienen un alcance descriptivo. El diagnóstico de calibración de E6 corresponde a sus candidatos. La utilidad agronómica de una alerta sigue pendiente de evaluación.

## Bibliografía

Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html

Hersbach, H. et al. (2020). The ERA5 global reanalysis. *Quarterly Journal of the Royal Meteorological Society*, 146, 1999–2049. https://doi.org/10.1002/qj.3803

Del Ponte, E. M. y Esker, P. D. (2008). Meteorological factors and Asian soybean rust epidemics: a systems approach and implications for risk assessment. *Scientia Agricola*, 65, 88–97. [Artículo](https://www.scielo.br/j/sa/a/DnFFn5X4cLyTZyKLHQ4YbLt/?lang=en).

Melching, J. S. et al. (1989). Effects of duration, frequency, and temperature of leaf wetness periods on soybean rust. *Plant Disease*, 73, 117–122. [Artículo original](https://www.apsnet.org/publications/PlantDisease/BackIssues/Documents/1989Articles/PlantDisease73n02_117.PDF).
