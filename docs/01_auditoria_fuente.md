# Hito 1 — Auditoría de fuente y viabilidad

**Fecha:** 5 de diciembre de 2026. **Estado:** auditoría ejecutada y elección de muestra aceptada; el protocolo de efectos está pendiente de revisión.

## Procedencia comprobada

Descargamos directamente los archivos del [registro Zenodo v2](https://zenodo.org/records/10965745), DOI 10.5281/zenodo.10965745, licencia CC BY 4.0. El programa `src/download.py` contrasta cada archivo con el MD5 declarado por Zenodo. Descargamos el panel principal, historial anterior, datos administrativos, README y cuatro scripts Stata. La encuesta `section0_end2016.dta` no se descargó: contiene nombres y sus variables fueron medidas después de iniciada la intervención. El README del paquete confirma que los datos provienen del experimento, los registros de An Thinh y encuestas de los autores.

El [artículo](https://documents1.worldbank.org/curated/en/321751586281645715/pdf/Optimal-Pricing-of-a-New-Utility-Service-The-Case-of-Piped-Water-in-Vietnam.pdf) explica que la tarifa se hizo lineal en julio de 2015 a **VND 5 300 por m³**, antes de los descuentos aleatorios; la empresa recibía reembolso por el descuento. El panel público registra consumo `C` y precio relativo `p`, pero ninguna columna de pago efectivamente liquidado o reembolso. Podemos calcular un **costo analítico de los descuentos** de 2016 a partir de volumen, tarifa y calendario; no llamarlo desembolso contable verificado ni pérdida del operador. Los costos operativos individuales y la valoración del agua por cada hogar tampoco están observados.

## Resultados de la auditoría automatizada

Las etiquetas Stata del panel definen `C` como consumo mensual en **m³**, `p` como precio por m³ **normalizado**, `group` como grupo experimental y `Nd` como **personas-día trimestrales**. `lnC` y `lnP` son logaritmos de `C` y `p`; las 51 870 filas con `C` y las 51 975 con `p` reproducen esas transformaciones sin discrepancias a una tolerancia de 10⁻⁵. `share_in_any` y `share_out_any` proceden del monitoreo del intercambio de agua; no son variables anteriores al tratamiento. El historial largo usa `consume` para consumo mensual y el archivo administrativo aporta `first_connection`, el mes de conexión. No usaremos los rezagos `lnC_1` creados durante 2016 como información disponible para una asignación inicial.

| Control | Resultado |
|---|---:|
| Filas del panel principal | 52 011 |
| Hogares identificados en el panel | 1 488 |
| Filas sin mes, sin brazo ni consumo | 36 |
| Claves hogar–año–mes duplicadas entre fechas válidas | 0 |
| Hogares con brazo asignado | 1 485 |
| Distribución de brazos 1 / 2 / 3 | 495 / 496 / 494 |
| Hogares con variable de monitoreo `Nd` | 1 462 |
| Hogares asignados sin ese monitoreo | 23 |
| Hogares asignados con los cinco consumos de enero–mayo de 2017 | 1 485 |
| Hogares asignados con los doce consumos de 2016 | 1 485 |
| Hogares asignados con seis consumos de julio–diciembre de 2015 | 1 407 |
| Hogares asignados con al menos tres consumos previos | 1 485 |
| Hogares asignados enlazados a administración | 1 485 |
| Hogares asignados enlazados al historial largo | 1 451 |
| Desviaciones del calendario de precios de 2016 | 0 |
| Meses de resultado con precio relativo distinto de 1 | 0 |
| Registros de 2016 con consumo superior a 50 m³ | 21, de 18 hogares |
| Registros de 2016 con consumo superior a 100 m³ | 3 |
| Consumo máximo registrado en 2016 | 265 m³ |

La tabla procede de `outputs/audit_summary.json`, regenerado por `src/audit.py`. Los tres hogares sin brazo y las 36 filas sin mes se mantendrán fuera de la tabla analítica; no son pruebas de duplicación en fechas válidas. El artículo informa que excluyó a tres hogares con consumos superiores a 50 m³ durante al menos cinco meses por posible actividad comercial, pero el panel público deja sin consumo a los tres no asignados y no permite confirmar individualmente que sean los mismos. Los 23 sin `Nd` sí tienen tratamiento, consumos previos y los cinco resultados principales. Las observaciones previas varían entre tres y seis meses, de modo que el predictor de uso previo requerirá una definición que no confunda meses no observados con consumo cero.

Una comprobación individual del registro de **265 m³** mostró consumos de 1–6 m³ en los meses próximos de ese mismo hogar. Esto es una señal para investigar lectura, captura o facturación acumulada, **no prueba de error**. No alteraremos ese dato en el análisis principal sin evidencia externa; el valor de la regla y el costo del subsidio deberán tener una sensibilidad predefinida a consumos extremos, documentada antes de abrir resultados por grupo.

### Posible sustitución de consumo cero por 0,5 m³

El historial anterior y el panel principal se solapan en julio de 2015 para **1 449** hogares. En el historial, **119** de esos registros son cero; en el panel correspondiente, **64** aparecen como `C = 0,5`, **51** como faltantes y **4** con otro valor. Además, hay diferencias en **36** pares cuyo historial es positivo. La coincidencia cero→0,5 indica que al menos parte de `C = 0,5` es un valor de procesamiento; las diferencias adicionales impiden afirmar que **todos** los registros de 0,5 en 2016–2017 representen un cero medido. El [paquete de réplica](https://zenodo.org/records/10965745) no incluye el código que construyó el panel desde las lecturas originales de esos meses. Una revisión adicional del README, los cuatro scripts publicados y el texto accesible del [artículo](https://documents1.worldbank.org/curated/en/321751586281645715/pdf/Optimal-Pricing-of-a-New-Utility-Service-The-Case-of-Piped-Water-in-Vietnam.pdf) no encontró una regla explícita para transformar cero en 0,5. Esto **no demuestra** que no exista documentación en otro material; por ahora no conocemos la regla completa.

En 2016 hay **820** registros con `C = 0,5`, y en la ventana principal de enero–mayo de 2017 hay **336 de 7 425** registros, repartidos **119 / 105 / 112** entre los tres brazos. El resultado principal se describirá como **consumo del panel procesado**. Antes de estimar efectos fijaremos una sensibilidad que reemplace los 0,5 por cero en todos los brazos, sin afirmar que ese cero sea la lectura real. También examinaremos cuánto altera esta codificación el costo analítico del subsidio. No se mezclará el historial de `consume` con el panel como si fueran una serie idéntica sin reconciliación.

### Balance previo y monitoreo

| Indicador | Grupo 1 | Grupo 2 | Grupo 3 |
|---|---:|---:|---:|
| Consumo medio mensual, julio–diciembre de 2015 (m³) | 6,725 | 6,992 | 6,745 |
| Meses previos observados por hogar, media | 5,935 | 5,909 | 5,943 |
| Meses desde conexión al 31 de diciembre de 2015, media | 32,299 | 31,684 | 32,293 |
| Hogares sin monitoreo `Nd` | 8 | 11 | 4 |

Como diagnósticos descriptivos, una ANOVA del consumo previo arroja **p = 0,6168** y una prueba ji cuadrado para la ausencia de monitoreo por brazo arroja **p = 0,1979**. No se observa una diferencia clara en estas variables, pero esos valores **no prueban** que todas las características estén balanceadas ni que los 23 casos sean intercambiables con los demás. Los predictores de la regla no se elegirán por estos valores p.

## Hallazgo que ajusta la muestra prevista

El artículo trabaja con **1 462** hogares al requerir el monitoreo trimestral para sus modelos. Nuestra comparación de asignación aleatoria y la regla propuesta no necesitan `Nd` para el resultado principal. Por ello, **1 485 hogares** son una población primaria defendible para un análisis de intención de tratar; la muestra de 1 462 queda como sensibilidad para compararnos con el artículo. Ya se comprobó el balance descriptivo de consumo y antigüedad previos y la distribución de los 23 hogares sin monitoreo por brazo. **El usuario aceptó esta muestra principal, la sensibilidad de 1 462 y la comprobación separada de `C = 0,5 → 0` el 5 de diciembre de 2026.** Ninguna de esas comprobaciones convierte el monitoreo posterior en predictor de la regla.

## Calendario y discrepancia por resolver

El panel confirma los tres calendarios de 2016: grupo 1 paga 50 % de la tarifa en enero–junio y 25 % en julio–diciembre; grupo 2 paga 100 % y luego 50 %; grupo 3 paga 100 % todo el año. El experimento continuó después de 2016: «sin descuento» para el grupo 3 describe solo ese primer año. Los tres tienen precio relativo igual a 1 en enero–mayo de 2017. El artículo menciona el aumento general tanto en junio como en julio de 2017; el panel registra un salto en julio. La ventana principal termina en mayo, así que esa discrepancia no altera el resultado predefinido. Se examinará la factura de junio antes de cualquier análisis secundario que la incluya.

**Precisión para el presupuesto:** los 1 485 hogares tienen consumo medido en cada uno de los doce meses de 2016, y también en diciembre de 2015 y junio de 2016. Para el cálculo base usaremos `5 300 × C × (1 − p)` en cada mes de 2016, donde `p` es la fracción de tarifa de ese año. El artículo explica además que al anunciar un nuevo descuento se aplicó un reembolso retroactivo a la factura del mes anterior. Como no tenemos una columna de pagos o reembolsos, la fórmula base **no reproduce necesariamente el desembolso real**. Evaluaremos por separado el costo adicional plausible de esos créditos de transición (diciembre de 2015 para grupo 1; junio de 2016 para grupos 1 y 2), sin atribuirlo como hecho contable medido. Tampoco mezclaremos con este subsidio la compensación distinta que financió la tarifa lineal frente a la antigua tarifa por bloques.

## Límites que aún impiden una recomendación

No se ha estimado efecto causal, heterogeneidad, valor de una regla ni presupuesto. El registro no ofrece costos individuales, ingreso verificable para todos ni resultados sanitarios. La asignación aleatoria solo identifica efectos de los **calendarios realmente asignados**, no de cualquier descuento nuevo. El estudio original ya investiga demanda y tarifas óptimas; nuestro aporte evaluará si una regla de asignación pequeña, definida antes de la prueba y medida fuera de muestra, supera una política uniforme al mismo costo. Si no lo hace, ese será el resultado.

**Siguiente hito:** revisar el [protocolo de efectos](02_protocolo_efectos.md) antes de abrir los resultados por grupo. El protocolo de la regla y el cálculo de su presupuesto se fijarán después, antes de entrenarla.

## Reproducción independiente de esta auditoría

El 5 de diciembre de 2026 se clonó el repositorio local en un directorio temporal vacío, se ejecutaron `src/download.py` y `src/audit.py` con el entorno de Python documentado y se comparó el JSON agregado obtenido con `outputs/audit_summary.json`: **coincidencia exacta**. El clon no tenía ningún archivo de datos brutos bajo seguimiento de Git. Esta comprobación acredita la reproducción de la **auditoría**, no de efectos causales ni de una regla, que todavía no se han estimado.
