# Diccionario de las muestras

Cada fila de una tabla de entrenamiento representa una medición con un horizonte y una ventana. Las ventanas de 7 y 14 días comparten las mismas muestras dentro de cada horizonte.

| Campo | Significado |
|---|---|
| `muestra_id`, `observacion_id`, `observacion_objetivo_id` | Identificadores de muestra y de las observaciones de referencia y objetivo. |
| `ubicacion_id`, `punto_id`, `punto_objetivo_id` | Agrupación provisional por coordenadas y códigos de punto originales. La identidad física entre visitas tiene incertidumbre. |
| `fila_fuente`, `fila_objetivo_fuente` | Filas de origen para rastrear el emparejamiento. |
| `fecha_referencia`, `fecha_objetivo` | Fechas de registro. La coincidencia con la primera consulta no acredita cuándo se tomaron las muestras. |
| `y`, `resultado_t` | Etiqueta objetivo y estado de referencia. Positivo = 1 y Negativo = 0. Não Avaliado indica ausencia de evaluación y se excluye como etiqueta. |
| `horizonte_dias` | 0 para el estado en la fecha de referencia y 7 para el estado registrado exactamente siete días después en la misma ubicación. |
| `ventana_dias`, `ventana_inicio`, `ventana_fin` | Intervalo meteorológico de 7 o 14 días que termina el día anterior a la referencia. |
| `hr_media_pct`, `hr_min_pct`, `hr_max_pct` | Humedad relativa media, mínima y máxima de la ventana (%). |
| `temperatura_media_c`, `temperatura_min_c`, `temperatura_max_c` | Temperatura media, mínima y máxima de la ventana (°C). |
| `precipitacion_mm` | Precipitación acumulada en la ventana (mm). |
| `viento_vel_media_10m_ms`, `viento_u_media_10m_ms`, `viento_v_media_10m_ms` | Velocidad media y componentes zonal y meridional medias del viento a 10 m (m/s). |

La tabla base se identifica por `(muestra_id, ventana_dias)`. La pertenencia a los bloques se lee de `particiones.json` por horizonte y `muestra_id`. Las dos ventanas comparten esa pertenencia. `asignaciones.csv` y `resumen_particiones.csv` son salidas derivadas de la reconstrucción base.

## Predictores añadidos en E3 y E4

| Campos | Definición |
|---|---|
| `horas_hr_alta`, `horas_temp_favorable`, `horas_favorables` | Conteos horarios con HR ≥ 90 %, temperatura entre 15 y 28 °C y ambas condiciones, respectivamente. |
| `racha_horas_favorables`, `eventos_favorables` | Máxima racha de horas favorables y cantidad de rachas de al menos seis horas. |
| `dias_favorables`, `racha_dias_favorables` | Días con seis o más horas favorables acumuladas y máxima racha de esos días. |
| `rocio_medio`, `depresion_rocio_media` | Punto de rocío medio y diferencia media temperatura–rocío, en °C. |
| `horas_cerca_saturacion`, `horas_favorables_rocio` | Horas con depresión ≤ 2 °C y horas que además cumplen el intervalo de temperatura favorable. |
| `temperatura_std`, `humedad_std`, `viento_std`, `amplitud_termica_diaria_media` | Desviaciones estándar poblacionales en °C, % y m/s, y amplitud térmica diaria media en °C. |
| `dias_lluviosos`, `precipitacion_diaria_max` | Días con al menos 1 mm y máximo acumulado diario en mm. |
| `tendencia_temperatura`, `tendencia_humedad`, `tendencia_precipitacion`, `tendencia_viento`, `tendencia_favorabilidad` | Resumen de la semana más reciente menos el de la semana anterior. Las unidades respectivas son °C, %, mm, m/s y horas. |

h0 usa las familias base, favorabilidad y rocío. h7 usa las siete variables de favorabilidad. El orden de cada lista se conserva en los resultados. La referencia de persistencia usa `resultado_t`, cuya disponibilidad operacional sigue sin acreditarse. [Predictores finales](../results/e7/predictores.json).
