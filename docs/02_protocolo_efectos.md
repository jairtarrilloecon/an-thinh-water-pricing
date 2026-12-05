# Hito 2 — Protocolo de efectos experimentales

**Fecha:** 5 de diciembre de 2026. **Estado:** método propuesto para revisión antes de abrir resultados por grupo. La elección de 1 485 hogares como muestra principal, 1 462 como sensibilidad y la prueba separada de `C = 0,5` fue aceptada por el usuario. Este documento precede a cualquier cálculo de efectos.

## Pregunta e interpretación

Entre los hogares asignados al azar que permanecen en el archivo analítico, ¿cuánto cambió el consumo medio mensual de agua entubada en enero–mayo de 2017 al asignar en 2016 cada uno de los tres **calendarios completos de precio**? Los tres brazos pagaban el mismo precio relativo durante la ventana de resultado. Compararemos por **asignación original** y no por cumplimiento o consumo durante 2016. No estimaremos una elasticidad causal de un descuento aislado ni una mejora de bienestar, salud o rentabilidad.

La comparación es válida para los hogares y las condiciones del experimento de An Thinh. Los autores documentan posible intercambio de agua entre hogares. Por ello, la diferencia entre brazos se interpretará como efecto de asignación **bajo la mezcla experimental observada**, no necesariamente como efecto de imponer una política a todos los hogares de la comuna. La regla futura necesitará una advertencia adicional sobre esta posible interferencia.

## Población, unidad y medidas

- **Unidad de análisis:** hogar (`hhcode`), que fue la unidad de asignación. Cada hogar aparece una sola vez en las comparaciones.
- **Muestra principal:** los 1 485 hogares con brazo, doce observaciones de consumo en 2016 y los cinco resultados mensuales de enero–mayo de 2017. No añadiremos exclusiones por el resultado observado ni por falta de monitoreo trimestral `Nd`. Los autores informan que eliminaron **tres de los 1 488 hogares originales por consumo elevado durante el experimento**. El panel público contiene tres identificadores sin brazo ni resultado, pero no permite comprobar que sean exactamente esos tres. Por eso, la muestra principal **no es la población completa aleatorizada** y una diferencia entre brazos podría estar afectada por selección posterior a la asignación, aunque sean tres casos. No llamaremos a la estimación un efecto de intención de tratar sin esta salvedad.
- **Resultado principal:** media aritmética de los cinco valores de `C` de enero–mayo de 2017 por hogar, en m³/mes. Se informará como **consumo del panel procesado**, porque algunos ceros históricos reaparecen como 0,5 m³ en el panel principal.
- **Brazos:** grupo 1 (50 % del precio en enero–junio y 25 % en julio–diciembre de 2016), grupo 2 (100 % y después 50 %) y grupo 3 (100 % durante 2016). Estos son calendarios completos; la comparación 1 contra 2 cambia intensidad y momento simultáneamente.
- **Resultado secundario descriptivo:** media mensual de `C` durante 2016, cuando los precios difieren. Se informará por separado, sin confundir respuesta contemporánea con persistencia posterior.

El artículo de los autores presenta principalmente diferencias en **logaritmos** de consumo mensual, ajustadas por personas-día trimestrales y efectos de mes, sobre 1 462 hogares. Nuestra estimación principal usa **m³ por hogar** en una ventana fija y 1 485 hogares para responder una pregunta de asignación; por ello sus coeficientes y los nuestros no serán cifras directamente comparables ni los presentaremos como réplica de su figura.

## Estimandos e inferencia

La estimación principal serán las tres medias por brazo y las tres diferencias de medias de hogar: 1−2, 1−3 y 2−3. No se elegirá una pareja tras mirar los resultados. Para cada diferencia se informará estimación puntual, intervalo bilateral del 95 % y valor *p*. Se ajustarán conjuntamente los tres valores *p* con Holm para que la lectura de múltiples comparaciones sea explícita. El contraste global de igualdad entre los tres brazos será descriptivo y se obtendrá con un modelo lineal de indicador de brazo y covarianza robusta HC3. Los intervalos principales procederán del mismo modelo, sin covariables posteriores a la asignación.

Los datos son mensuales, pero la inferencia no tratará los cinco meses de cada hogar como cinco asignaciones independientes. La agregación por hogar evita esa falsa precisión. Además del intervalo robusto, se hará una comprobación por permutación que preserve exactamente los tamaños observados de los tres brazos, con semilla fija y al menos 10 000 permutaciones para el estadístico global. **Esta permutación no será una prueba exacta del experimento original**, porque las tres exclusiones posteriores no permiten reconstruir su asignación ni su resultado. Tampoco sustituye la revisión de interferencia entre hogares.

El consumo previo no se usará para decidir si un efecto «existe». Como comprobación de precisión, se repetirá la regresión con media de consumo de julio–diciembre de 2015, número de meses previos observados y meses desde primera conexión al 31 de diciembre de 2015. Estas tres variables son anteriores a 2016; la tabla ajustada será secundaria. No se incluirán `Nd`, datos de la encuesta de finales de 2016 ni consumos de 2016 como controles del efecto de asignación.

### Precisión orientativa antes de observar el resultado

Usando **solo la dispersión anterior al experimento** (`outputs/audit_summary.json`) y los tamaños de los brazos, la fórmula `SE ≈ √(sₐ²/nₐ + sᵦ²/nᵦ)` da errores estándar aproximados de **0,299–0,306 m³/mes** para una diferencia entre dos grupos. Un intervalo normal bilateral del 95 % tendría semiancho de aproximadamente **0,59–0,60 m³/mes** si la dispersión futura fuera semejante. Bajo esa misma hipótesis, una comparación individual sin corrección por pruebas múltiples tendría cerca de 80 % de potencia para diferencias de **0,84–0,86 m³/mes**. Son cálculos de planificación, **no efectos observados ni una garantía de potencia**: la dispersión de 2017, la selección de los tres hogares, los valores extremos y el ajuste de Holm pueden cambiar la precisión. Un intervalo que abarque cero no demostrará ausencia de efecto.

## Sensibilidades fijadas antes de ver efectos

1. **Muestra del artículo:** repetir la comparación en los 1 462 hogares con `Nd`, sin usar `Nd` como predictor. La diferencia frente a la muestra principal señala posible sensibilidad a los 23 hogares adicionales; no demuestra que la selección sea inocua.
2. **Piso del panel:** sustituir cada `C = 0,5` de la ventana de resultado por cero, en los tres brazos, y repetir. Es un escenario de codificación, **no** una reconstrucción de lecturas originales. Se mostrarán tanto la magnitud del cambio de cada media como la de los contrastes.
3. **Extremos:** limitar en una comprobación cada consumo mensual de la ventana de resultado a 50 m³ antes de promediar por hogar. El umbral se fija por la advertencia de los autores sobre usuarios posiblemente comerciales. La estimación principal conservará los valores originales; el recorte no afirmará que sean errores.
4. **Tres exclusiones originales:** informar que no disponemos de brazo ni resultados utilizables para esos hogares. No podremos corregir su selección con pesos ni imputación identificada. La magnitud de las diferencias entre los 1 485 se presentará junto a esta limitación, sin extenderla automáticamente a los 1 488 originalmente aleatorizados.
5. **Costos analíticos posteriores:** cuando se evalúe la regla, el costo base del descuento de 2016 será `5 300 × C × (1 − p)` por mes. Se volverá a calcular con `C = 0,5 → 0` y con créditos de transición como escenarios separados. Es gasto modelado, no reembolso observado.

No se publicará un hallazgo positivo a partir de una sensibilidad si el resultado principal no lo respalda. Se informarán tamaños, medias y diferencias también cuando los intervalos incluyan cero.

## Secuencia de trabajo y puerta de revisión

1. Confirmar este protocolo antes de ejecutar el script de efectos.
2. Construir una tabla analítica de **una fila por hogar**, con brazo, resultado y covariables previas; comprobar conteos y ausencia de filtraciones temporales.
3. Ejecutar estimaciones y las tres sensibilidades; producir JSON y una tabla legibles, sin datos individuales ni identificadores en el repositorio.
4. Revisar contigo interpretación, magnitud, incertidumbre y límites antes de elegir la regla de asignación.

La regla futura se aprenderá y evaluará en una partición por hogares, con un presupuesto calculado solo en desarrollo. **Ningún resultado de este hito se usará para seleccionar retroactivamente variables o umbrales de esa regla**; esos detalles se fijarán en otro protocolo antes de entrenarla.

## Fuentes

- Do y Jacoby, [artículo del Banco Mundial](https://documents1.worldbank.org/curated/en/321751586281645715/pdf/Optimal-Pricing-of-a-New-Utility-Service-The-Case-of-Piped-Water-in-Vietnam.pdf), especialmente secciones 2.1–2.2: asignación, 23 hogares sin monitoreo, pausa de descuentos y posible intercambio de agua.
- Do y Jacoby, [paquete de réplica, Zenodo v2](https://zenodo.org/records/10965745), DOI 10.5281/zenodo.10965745, CC BY 4.0: archivos y scripts examinados en la auditoría.
