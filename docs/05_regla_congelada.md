# Hito 3 — Regla congelada antes de evaluación

**Fecha:** 5 de diciembre de 2026. **Estado:** selección completada exclusivamente con 1 039 hogares de desarrollo. **No se han abierto los resultados ni costos de los 446 hogares reservados.** La especificación previa está en `docs/04_protocolo_regla.md`; el artefacto reproducible está en `outputs/rule_frozen.json`.

## Regla que salió del criterio previo

La mediana histórica de consumo comparable de enero–mayo de 2015 entre hogares de desarrollo fue **6,2 m³/mes**. Los segmentos contienen 463 hogares con consumo previo ≤ 6,2, 456 con consumo previo > 6,2 y 120 sin historial comparable. La regla elegida es **(2, 3, 2)** en ese orden:

| Segmento de información anterior al experimento | Hogares de desarrollo | Calendario asignado por la regla |
|---|---:|---|
| Consumo histórico bajo, hasta 6,2 m³/mes | 463 | Grupo 2: descuento posterior moderado |
| Consumo histórico alto, más de 6,2 m³/mes | 456 | Grupo 3: tarifa completa durante 2016 |
| Sin cinco meses comparables antes de 2015 | 120 | Grupo 2: descuento posterior moderado |

En desarrollo, **583 de 1 039 hogares (56,1 %)** recibirían algún descuento en 2016 y 456 no recibirían descuento. Esto describe cobertura según uso anterior, **no según ingreso ni necesidad económica**. El hogar de historial alto no se excluye por un juicio de valor: esta asignación resultó del criterio de consumo posterior y costo aplicado a 27 reglas finitas.

## Comparación de desarrollo, todavía no confirmatoria

| Política | Consumo posterior estimado AIPW (m³/mes) | Subsidio analítico estimado AIPW (VND/hogar, 2016) | ¿Pasa el filtro presupuestario de desarrollo? |
|---|---:|---:|---|
| Regla (2, 3, 2) | 8,209 | 54 892 | Sí |
| Uniforme 2 | 8,241 | 133 377 | Sí; define el presupuesto |
| Uniforme 3 | 7,975 | 0 | Sí |
| Uniforme 1 | 7,976 | 328 387 | No |

La regla elegida estima **0,032 m³/mes menos** que la uniforme 2 en desarrollo, con intervalo individual orientativo de **−0,526 a 0,463** para su diferencia. **No hay señal de mejora del objetivo principal en desarrollo.** Su costo analítico estimado es **VND 78 485 menos por hogar**, y el límite superior unilateral del 95 % de la diferencia de costo es **−VND 71 493**, por lo que pasó el filtro predefinido. El filtro se aplicó a 27 candidatas y no garantiza factibilidad al implementarla.

Como contraste de método, la estimación IPW sin regresión auxiliar da una diferencia de consumo **+0,382 m³/mes** frente a la uniforme 2, con intervalo orientativo **−0,813 a 1,577**; es mucho menos precisa y cambia el signo del punto estimado. Este desacuerdo es otra razón para no prometer un beneficio a partir de desarrollo. Para el costo, IPW estima una reducción aproximada de **VND 73 261** por hogar.

El método congelado selecciona la mejor **regla no uniforme elegible**, aunque una política uniforme tenga más consumo estimado en desarrollo, para someter a una prueba independiente la hipótesis de personalización. La mejor uniforme factible congelada como comparador principal es la **uniforme 2**. Si la regla no supera ese comparador con incertidumbre aceptable, la conclusión será que no se demostró una ventaja de personalizar. Bajo presupuestos de desarrollo de 75 % y 125 % del presupuesto base, la misma regla (2, 3, 2) permanece como candidata no uniforme elegible; esos escenarios no crean nuevas pruebas confirmatorias en evaluación.

## Puerta antes de abrir evaluación

Se reproducirá la regla desde `src/learn_rule.py`, verificando que `outputs/rule_frozen.json` conserve el SHA-256 **`ef3efc973291159216648e2cf9a1d65d41759085506f5285fa25935ac85e80f4`**. El artefacto incluye la huella de la partición y la del protocolo. La evaluación no podrá modificar la terna, el umbral de 6,2, los modelos auxiliares, el presupuesto base ni el comparador principal. Se mostrarán por separado la incertidumbre del uso posterior y del costo.
