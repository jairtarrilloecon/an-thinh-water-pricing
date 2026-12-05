# Hito 2 — Primeros resultados experimentales

**Fecha:** 5 de diciembre de 2026. **Alcance:** 1 039 hogares de desarrollo. Los 446 hogares de evaluación permanecen reservados para la futura regla de asignación. Cifras regenerables con `src/effects.py` a partir de los archivos originales y la partición congelada.

## La pregunta que efectivamente respondemos

Durante 2016, An Thinh asignó al azar tres calendarios distintos de precio del agua. Entre enero y mayo de 2017 los tres grupos pagaban la misma tarifa relativa. Comparamos el **consumo medio mensual por hogar en esos cinco meses** para preguntar si haber recibido uno u otro calendario dejó una diferencia posterior. Es una comparación de los calendarios completos **bajo la mezcla experimental observada**, no una medida de salud, bienestar o beneficios de la empresa.

Los autores excluyeron tres de los 1 488 hogares originales después de observar consumos muy altos y el panel no permite recuperar sus brazos y resultados. La muestra analítica consta de 1 485; nuestra primera estimación usa sus 1 039 hogares de desarrollo. La posible selección posterior y el intercambio de agua entre hogares limitan una interpretación causal exacta o la extrapolación a una política con otra distribución de descuentos.

## Resultado principal

| Calendario asignado durante 2016 | Hogares de desarrollo | Consumo medio posterior (m³/mes) |
|---|---:|---:|
| Grupo 1: 50 % del precio en enero–junio; 25 % en julio–diciembre | 346 | 8,05 |
| Grupo 2: precio completo y luego 50 % | 347 | 8,16 |
| Grupo 3: precio completo todo 2016 | 346 | 8,02 |

| Diferencia de consumo posterior | Estimación (m³/mes) | Intervalo **individual** del 95 % | *p* individual | *p* de Holm, tres comparaciones |
|---|---:|---:|---:|---:|
| Grupo 1 − grupo 2 | −0,10 | [−0,95; 0,74] | 0,808 | 1,000 |
| Grupo 1 − grupo 3 | 0,03 | [−0,79; 0,85] | 0,947 | 1,000 |
| Grupo 2 − grupo 3 | 0,13 | [−0,71; 0,97] | 0,757 | 1,000 |

El contraste global robusto HC3 arroja *p* = **0,949** y la comprobación de 10 000 permutaciones arroja *p* ≈ **0,946**. La permutación conserva los tamaños por brazo, pero **no es una prueba exacta del experimento original** por las tres exclusiones posteriores. Los intervalos mostrados son **individuales**: no garantizan 95 % de cobertura simultánea de las tres diferencias. La corrección por comparaciones múltiples se aplica a los valores *p* con Holm, no a esos intervalos.

![Diferencias experimentales en la muestra de desarrollo](../outputs/fig_effects_development.png)

**Lectura sencilla:** en estos 1 039 hogares, el consumo posterior promedio fue casi el mismo con los tres calendarios. No detectamos una ventaja clara de uno sobre otro. Eso **no demuestra equivalencia**: por ejemplo, para grupo 1 frente a grupo 3 el intervalo aún permite desde una reducción de alrededor de 0,79 hasta un aumento de alrededor de 0,85 m³ por hogar y mes. La muestra no distingue con precisión efectos más pequeños.

## Comprobaciones predefinidas

| Comprobación | Hogares por brazo | Mayor diferencia puntual entre brazos (m³/mes) | ¿Cambia la conclusión? |
|---|---|---:|---|
| Solo hogares con monitoreo trimestral | 340 / 339 / 343 | 0,21 (grupo 2 − grupo 3) | No; su intervalo individual es [−0,64; 1,05]. |
| Reemplazar cada `C = 0,5` posterior por cero | 346 / 347 / 346 | 0,13 (grupo 2 − grupo 3) | No; las diferencias apenas cambian. |
| Limitar cada mes posterior a 50 m³ | 346 / 347 / 346 | 0,13 (grupo 2 − grupo 3) | No; las diferencias apenas cambian. |
| Ajustar por historial y conexión anteriores al experimento | 346 / 347 / 346 | 0,30 (grupo 2 − grupo 3) | No; su intervalo individual es [−0,40; 1,00]. |

El ajuste anterior utiliza el consumo de enero–mayo de 2015 solo para los **919** hogares de desarrollo conectados antes de 2015 y con los cinco registros; los demás se identifican como historial no comparable. No usa consumo durante 2016, monitoreo posterior ni la encuesta de finales de 2016 como predictores. La codificación 0,5→0 es una sensibilidad, **no una reconstrucción confirmada** del consumo original.

## Señal económica, todavía descriptiva

Durante el año de los descuentos, el consumo medio mensual fue **8,22 / 7,83 / 7,56 m³** en los grupos 1 / 2 / 3, respectivamente. El costo analítico medio de descuentos de 2016, calculado como `5 300 × C × (1 − p)` por mes y sumado por hogar, fue **VND 331 545 / 132 240 / 0**. Estas son **medias descriptivas de desarrollo**, no una estimación del desembolso contable: el artículo describe créditos retroactivos de transición que la fórmula base no incluye. Tampoco incluye costos operativos ni permite calcular bienestar.

La tensión económica es clara: los calendarios con descuento requieren un subsidio modelado muy diferente, pero **en estos primeros datos no observamos un aumento posterior medio claramente distinto**. Esto no autoriza a concluir que un descuento sea inútil ni que convenga retirarlo; la incertidumbre sigue siendo amplia y el consumo posterior es solo uno de los posibles objetivos de política.

## Qué implica para la regla futura

La pregunta siguiente no es si un grupo entero fue «ganador» según estas medias, sino si una regla **muy simple**, basada únicamente en información anterior a los anuncios y créditos, puede asignar los tres calendarios de modo que el consumo posterior aumente **sin superar el costo esperado de ofrecer el calendario del grupo 2 a todos**. Los resultados medios similares y la incertidumbre hacen que la mejora segmentada sea difícil de probar; un modelo flexible correría un riesgo alto de sobreajuste.

La regla se seleccionará **solo en desarrollo**. Los 446 hogares reservados servirán una vez para estimar tanto su consumo posterior como su **costo analítico**, cada uno con incertidumbre, y para compararla con políticas uniformes factibles. Si el beneficio no es claro o el costo podría exceder el presupuesto, la recomendación reflejará esa duda. Una regla que cambie cuántos vecinos reciben descuentos puede modificar el intercambio de agua; el valor fuera de muestra bajo la mezcla experimental no demuestra por sí solo el efecto de desplegarla a toda la comuna.

## Reproducir y auditar

1. `python src/download.py` descarga los datos con comprobación MD5.
2. `python src/split.py` reproduce la partición por identificador y brazo; su huella publicada impide cambiarla sin dejar rastro.
3. `python src/effects.py` filtra los hogares de evaluación antes del análisis, construye la tabla de hogar con `sql/02_hogares_desarrollo.sql` y escribe únicamente agregados en `outputs/effects_development.json`.
4. `python src/plot_effects.py` crea la figura desde ese JSON agregado.

Una segunda lectura independiente del panel reprodujo las tres medias (8,051156; 8,155908; 8,023410), contó **1 039 hogares / 5 195 meses** y confirmó **cero hogares de evaluación** en la comprobación. Los cuatro tests automatizados de partición e inferencia pasaron. Ningún archivo individual de consumo se publica en este repositorio.
