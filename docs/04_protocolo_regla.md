# Hito 3 — Protocolo de selección y evaluación de la regla

**Fecha:** 5 de diciembre de 2026. **Estado:** especificación fijada después de revisar los efectos en desarrollo y **antes de abrir los 446 resultados reservados**. La selección puede aprender de los 1 039 hogares de desarrollo; la evaluación final no participará en ninguna decisión de modelo, umbral o presupuesto.

## Decisión y población

La decisión es asignar a cada hogar **uno de los tres calendarios realmente aleatorizados en 2016**. El objetivo principal es aumentar el consumo medio mensual de agua entubada entre enero y mayo de 2017, sujeto a un costo analítico medio de subsidio en 2016 no mayor que el costo esperado de asignar el **grupo 2 a todos**. El presupuesto se estima solo en desarrollo. Más consumo no equivale por sí mismo a mejor salud, mayor bienestar o una política social óptima.

La población de análisis son los 1 485 hogares con brazo y resultado completo. La regla se elegirá con 1 039 y se evaluará **una sola vez** con 446 hogares reservados, manteniendo la partición y huella de `outputs/split_summary.json`. La política escogida y todos sus parámetros se guardarán en un archivo versionado antes de cualquier cálculo de resultados o costos en evaluación.

## Información disponible al decidir

Se usarán exclusivamente dos piezas de información anterior a las intervenciones documentadas de mediados de 2015:

1. **Consumo histórico medio** en enero–mayo de 2015 del archivo anterior, solo si el hogar ya estaba conectado al 31 de diciembre de 2014 y tiene los cinco registros. Los ceros reales del historial permanecen como ceros.
2. **Disponibilidad de historial comparable.** Los hogares conectados en 2015 o sin cinco meses verificables forman una categoría propia. Su consumo previo no se sustituye por cero.

La **mediana del consumo histórico comparable en desarrollo** se fijará sin mirar resultados posteriores. Define tres segmentos: historial comparable por debajo o igual a la mediana, historial comparable por encima de ella, y sin historial comparable. La fecha de conexión solo sirve para decidir si los cinco meses históricos son comparables; no se incluyen otras características ni variables medidas tras anuncios de descuentos. En particular, no entran `Nd`, el monitoreo de intercambio, el panel de julio–diciembre de 2015, consumo de 2016 ni la encuesta de finales de 2016.

Los autores sitúan la tarifa lineal y una oferta de conexiones gratuitas en julio de 2015; informaron los descuentos individuales con un mes de anticipación y créditos retroactivos. Por eso elegimos enero–mayo de 2015. No es posible descartar expectativas no documentadas anteriores a ese periodo.

## Familia pequeña de políticas

Cada uno de los tres segmentos puede recibir grupo 1, 2 o 3: **27 reglas posibles**, incluidas las tres uniformes. Una regla se representa por una terna ordenada `(brazo_bajo, brazo_alto, brazo_sin_historia)`. No se optimizarán umbrales adicionales ni árboles, redes o cientos de interacciones. Un hogar nunca recibirá un calendario que no existió en el experimento.

La política uniforme 2 establece el presupuesto. Las uniformes 1 y 3 se evalúan como alternativas; solo son comparadores **factibles** si su costo pasa el mismo criterio de desarrollo. Se congelará asimismo, antes de abrir evaluación, la mejor uniforme factible por valor estimado en desarrollo como comparador principal de la regla personalizada. Las otras uniformes se mostrarán por transparencia, con la distinción entre factible e infactible.

## Estimación de valor y costo en desarrollo

Para cada regla calcularemos dos valores potenciales: consumo posterior `Y` y costo analítico `K = Σ₍2016₎ 5 300 × C × (1 − p)` por hogar. Esta fórmula **no** es un pago ni un reembolso observado. Los dos valores se estimarán por evaluación de políticas con **AIPW** (ponderación inversa aumentada) y probabilidades de asignación de los tres brazos, verificando como sensibilidad las estimaciones IPW sin modelo.

Para reducir varianza, los modelos auxiliares de `Y` y `K` serán regresiones lineales **separadas por brazo**, con intercepto, consumo previo centrado y un indicador de historial no comparable. En desarrollo, las predicciones AIPW serán de **cinco pliegues por hogar**, estratificados por brazo y generados con semilla fija: cada hogar recibe una predicción de modelos entrenados sin él. La media de consumo usada para centrar o imputar el predictor se calcula solo con los hogares de entrenamiento de cada pliegue. El modelo del brazo 3 para `K` es exactamente cero. Las probabilidades de asignación se tomarán de las proporciones observadas en cada partición y no se ajustarán según resultados.

La contribución por hogar para una política `π` es `μ̂π(X) + 1[A = π(X)] × (Z − μ̂A(X)) / eA`, aplicada por separado a `Z = Y` y `Z = K`. Esto usa la aleatorización para corregir errores del modelo auxiliar; no corrige por sí solo las tres exclusiones posteriores ni una posible interferencia entre hogares. Usaremos las mismas contribuciones emparejadas para comparar reglas y políticas uniformes.

## Presupuesto y selección antes de evaluación

El presupuesto base `B` será el valor AIPW de `K` para la política uniforme 2, estimado solo en desarrollo. Una regla es **elegible** si el límite superior unilateral aproximado del 95 % para `K(regla) − K(uniforme 2)` es ≤ 0; se calculará como media de las contribuciones individuales emparejadas más `1,645 × error estándar` por hogar. Es un filtro conservador de selección, **no una garantía** de costo al desplegar la regla ni un intervalo que contemple la elección entre 27 candidatos.

Entre las reglas elegibles **no uniformes**, la candidata será la de mayor consumo posterior AIPW estimado en desarrollo. En empate numérico a seis decimales se preferirá el menor costo estimado; si persiste, la terna lexicográficamente menor. Si ninguna regla personalizada pasa el filtro, se registrará que **no hay candidata personalizada factible** y se congelará la mejor uniforme factible como alternativa. No se declarará ganadora una regla por superar a otra solo en desarrollo: la selección entre 27 opciones puede ser optimista.

Como escenarios de presupuesto se repetirán **en desarrollo** los filtros al 75 % y 125 % de `B`, sin cambiar el análisis principal ni abrir resultados reservados. Las políticas seleccionadas bajo esos presupuestos serán descriptivas y no se someterán a pruebas confirmatorias adicionales en evaluación.

## Evaluación independiente y grados de incertidumbre

Tras guardar y verificar el archivo de la regla:

- Entrenaremos los modelos auxiliares definitivos **solo en desarrollo** y evaluaremos la regla congelada y las uniformes en los 446 hogares reservados mediante AIPW; IPW será sensibilidad.
- La comparación principal será el **consumo posterior de la candidata menos la mejor uniforme factible congelada en desarrollo**. Se mostrarán también las diferencias frente a cada uniforme factible. Si la candidata es una uniforme por ausencia de regla elegible, se informará ese hecho sin presentar un contraste trivial de cero como éxito.
- Informaremos consumo, costo analítico, sus diferencias y **intervalos bilaterales del 95 % obtenidos por remuestreo de hogares de evaluación** con semilla fija. Para la factibilidad frente al presupuesto `B`, un remuestreo independiente de desarrollo aportará la incertidumbre de `B`; se informará el intervalo de `K(regla) − B`. La incertidumbre de los modelos y de la selección en desarrollo no queda completamente representada por estos intervalos condicionales y se declarará.
- La regla se considerará respaldada solo si la diferencia principal de consumo tiene límite inferior del 95 % mayor que cero **y** el límite superior unilateral del 95 % de `K(regla) − B` es ≤ 0. En los demás casos la recomendación será condicional o desfavorable a personalizar. Un intervalo que incluye cero no demuestra que dos políticas sean equivalentes.
- La cobertura será la proporción asignada a 1 o 2. Mostraremos la distribución por segmento de consumo previo, sin interpretarlo como ingreso o necesidad.

Las diferencias adicionales frente a uniformes se presentarán como secundarias. Si se formalizan varias pruebas de consumo, los valores *p* se corregirán por Holm; los intervalos individuales del 95 % **no** se describirán como simultáneos. Una comprobación con `C = 0,5 → 0`, otra con consumos mensuales limitados a 50 m³ y escenarios de crédito retroactivo acompañarán los resultados base. Ninguna sensibilidad reemplazará retroactivamente el resultado principal.

## Alcance causal y decisión responsable

La regla cambia potencialmente la mezcla de descuentos de la comuna. Los hogares podían compartir agua, de modo que el resultado potencial de uno podría depender de lo asignado a sus vecinos. AIPW o IPW no resuelven esa interferencia: la evaluación estima un valor **bajo el supuesto de ausencia de interferencia relevante y la mezcla experimental observada**, no identifica con certeza el resultado de desplegar la regla a toda la comuna. Tampoco disponemos de costos operativos individuales, ingreso comparable para todos, salud ni preferencias suficientes para afirmar bienestar neto. Si la regla no demuestra una mejora defendible, ese será el hallazgo del proyecto.

## Fuentes metodológicas

- Do y Jacoby, [estudio del experimento](https://documents1.worldbank.org/curated/en/321751586281645715/pdf/Optimal-Pricing-of-a-New-Utility-Service-The-Case-of-Piped-Water-in-Vietnam.pdf) y [paquete de réplica](https://zenodo.org/records/10965745): calendario, comunicación, créditos, muestra e intercambio de agua.
- Dudík, Langford y Li, [*Doubly Robust Policy Evaluation and Learning*](https://icml.cc/2011/papers/554_icmlpaper.pdf), ICML 2011: estimación aumentada del valor de políticas con datos de asignación conocida.
- Athey y Wager, [*Policy Learning with Observational Data*](https://onlinelibrary.wiley.com/doi/full/10.3982/ECTA15732), Econometrica 2021: separación entre aprendizaje de políticas e inferencia; nuestro caso tiene asignación aleatoria, pero conserva el problema de seleccionar entre reglas con datos finitos.
