# Hito 4 — Evaluación independiente de la regla

**Fecha:** 5 de diciembre de 2026. **Muestra reservada:** 446 hogares. El protocolo de selección, la partición y la regla `(2, 3, 2)` quedaron congelados antes de leer sus resultados; `src/evaluate_rule.py` verifica sus huellas. Esta es la evaluación confirmatoria prevista, no una nueva búsqueda de reglas.

## Qué se comparó

En 2016 hubo tres calendarios aleatorizados: 1, descuento intenso; 2, descuento moderado en el segundo semestre; 3, sin descuento. La regla asigna el **2** a hogares con consumo histórico de enero–mayo de 2015 de hasta **6,2 m³/mes** o sin historial comparable; asigna el **3** a los demás. En los 446 hogares reservados, **231 (51,8 %)** recibirían algún descuento y **215 (48,2 %)** no. El consumo histórico no es una medida de ingreso o necesidad.

El comparador principal, elegido antes de abrir esta muestra, fue **grupo 2 para todos**. El grupo 3 uniforme también pasó el filtro de presupuesto en desarrollo. El grupo 1 uniforme no lo pasó y se muestra solo como referencia. El presupuesto analítico de referencia se estimó en desarrollo en **133 377 VND por hogar**, con intervalo individual del 95 % de **124 678 a 142 884**; no es un desembolso observado.

## Resultado principal

| Política | Consumo posterior estimado, m³ por hogar y mes | IC individual del 95 % | Subsidio analítico estimado, VND por hogar en 2016 | IC individual del 95 % |
|---|---:|---:|---:|---:|
| Regla `(2, 3, 2)` | **8,93** | [8,11; 9,75] | **45 260** | [37 842; 53 660] |
| Grupo 2 para todos, uniforme factible | 8,47 | [7,71; 9,26] | 132 379 | [120 649; 144 737] |
| Grupo 3 para todos, uniforme factible | 8,57 | [7,78; 9,41] | 0 | [0; 0] |
| Grupo 1 para todos, **no factible** según desarrollo | 7,96 | [7,22; 8,68] | 326 344 | [297 092; 355 420] |

La regla supera **puntualmente** a la uniforme 2 en **0,47 m³ por hogar y mes**, pero el IC individual del 95 % de la **diferencia emparejada** es **[−0,33; 1,26]**. El valor *p* individual normal es **0,251**. La prueba corregida por **Holm** frente a las dos uniformes factibles da *p* = **0,448**. El intervalo individual no es un intervalo simultáneo ni se ajustó con Holm. Por tanto, **no se demostró que la regla aumente el uso posterior** frente al comparador principal.

Frente a la uniforme 3, la diferencia puntual es **0,36 m³/mes**, IC individual **[−0,21; 0,95]**, *p* individual **0,224**, Holm **0,448**. Tampoco se demostró mejora frente a la alternativa sin subsidio. Un intervalo que contiene cero no prueba igualdad: diferencias beneficiosas o perjudiciales pequeñas siguen siendo compatibles con los datos.

![Comparación de costo calculado y consumo posterior de cuatro políticas](../outputs/fig_policy_comparison_d3.png)

[Explorar el gráfico interactivo](../outputs/fig_policy_comparison_d3.html). Las líneas muestran intervalos individuales del 95 % para cada política; la inferencia de la diferencia emparejada se presenta arriba.

## Costo, cobertura y decisión

El costo analítico de la regla fue **87 119 VND menor por hogar** que el de la uniforme 2 en la muestra reservada; IC individual del 95 % **[−99 958; −74 971]**. Frente al presupuesto de desarrollo, incluyendo la incertidumbre de **ambas muestras**, la brecha estimada fue **−88 117 VND**, IC individual **[−100 571; −75 685]** y límite superior unilateral del 95 % **−77 657 VND**. La regla cumple el criterio presupuestario fijado. La fórmula base `5 300 × consumo × (1 − fracción de tarifa)` no observa pagos ni créditos reales; por eso hablamos de **costo analítico**, no de ahorro fiscal efectivamente realizado.

La regla pasa la condición de costo, pero **no** la condición predefinida de mejora de consumo, cuyo límite inferior debía superar cero. Bajo el objetivo principal de esta investigación, **no hay respaldo para recomendar la personalización como superior a una política uniforme**. Tampoco se puede recomendar automáticamente retirar todos los descuentos: no se midieron salud, bienestar, necesidad económica ni costos de la empresa, y la comparación de consumo con el grupo 3 sigue siendo incierta.

La facturación **bruta teórica** de enero–mayo de 2017 a 5 300 VND/m³ sería de aproximadamente **236 697 / 224 340 / 227 214 VND por hogar** para regla / uniforme 2 / uniforme 3. Es solo `consumo posterior × 5 meses × tarifa`: contiene exactamente la misma incertidumbre proporcional que el consumo, **no** es una medición independiente de cobros ni de beneficio neto del operador.

**Registro posterior a la primera ejecución:** se añadió al JSON la conversión determinista anterior después de leer la muestra reservada. No se alteraron la regla, el comparador, el estimador del resultado principal, las pruebas ni sus cifras; la conversión no se usa para seleccionar política.

## Cómo se obtuvo

La asignación aleatoria original permite comparar resultados potenciales de los **tres calendarios observados**. La muestra se dividió antes de estimar: 1 039 hogares de desarrollo para escoger una de 27 reglas sencillas y 446 hogares reservados para evaluarla. Las predicciones auxiliares de consumo y costo se entrenaron solo en desarrollo. En evaluación se usó AIPW con probabilidades observadas de asignación cercanas a un tercio; IPW sin modelo sirvió de contraste. Los intervalos provienen de **5 000 remuestreos por hogar** con semilla fija. Para comparar costo con el presupuesto se remuestrearon **independientemente** hogares de evaluación y desarrollo.

IPW estimó para la regla **8,81 m³/mes** y **42 951 VND**; para la uniforme 2, **8,60 m³/mes** y **134 581 VND**. La diferencia puntual de consumo se reduce a unos **0,21 m³/mes** con IPW, por lo que el método sin modelo tampoco ofrece una señal fuerte. El resultado base sigue siendo el AIPW especificado antes de abrir evaluación.

## Sensibilidad y límites

| Escenario fijado antes de evaluación | Diferencia de consumo frente a uniforme 2, m³/mes | IC individual del 95 % | Brecha de costo frente a presupuesto de desarrollo, VND/hogar |
|---|---:|---:|---:|
| Base | +0,466 | [−0,327; 1,260] | −88 117 |
| Tratar cada lectura procesada de 0,5 m³ como cero | +0,466 | [−0,329; 1,255] | −88 257 |
| Limitar cada mes a 50 m³ | +0,473 | [−0,350; 1,262] | −86 773 |
| Escenario de posibles créditos retroactivos | +0,466 | [−0,340; 1,263] | −105 235 |

El escenario de créditos **no** es una reconstrucción de pagos observados: aproxima una posible transición al aplicar el descuento al mes previo. Los límites superiores unilaterales de la brecha de costo permanecen por debajo de cero en los tres escenarios. Ninguno cambia la conclusión de consumo. Los presupuestos alternativos de 75 % y 125 % se exploraron solo en desarrollo y no generan nuevas pruebas confirmatorias.

Hay tres límites de identificación especialmente importantes. Primero, tres hogares fueron excluidos por los autores **después de la asignación** y no pueden reconstruirse con el paquete público, de modo que la muestra no es exactamente la población original aleatorizada. Segundo, hubo posible **intercambio de agua entre hogares**: cambiar el reparto de descuentos en toda la comunidad podría alterar resultados potenciales; AIPW no corrige esa interferencia. Tercero, los intervalos condicionan en la regla y los modelos aprendidos en desarrollo y no incorporan toda la incertidumbre de selección entre 27 candidatas. La conclusión se refiere a la mezcla experimental observada y a este caso, no a una implantación garantizada en otras comunidades.

La comparación predefinida fue frente a políticas **uniformes**. No se evaluó una política mixta que eligiera al azar una proporción de hogares parecida al 51,8 % cubierto por la regla. Por ello, la evidencia no aísla cuánto de la reducción del costo procede de personalizar según consumo previo y cuánto de ofrecer descuentos a menos hogares. Un contraste añadido después de conocer la evaluación reservada sería exploratorio; no cambia el resultado confirmatorio presentado aquí.

## Conclusión económica

El hallazgo no es que el descuento “fracasa”. Es que una regla de focalización basada únicamente en consumo histórico **redujo considerablemente el costo analítico estimado**, pero la muestra independiente **no mostró con suficiente precisión** que aumente el consumo posterior frente a repartir el descuento moderado o no subsidiar. Así se separan dos decisiones: ahorrar recursos y demostrar una mejora en el objetivo de uso. Si una entidad quisiera decidir una política real, necesitaría además resultados distributivos, bienestar y evidencia sobre cómo interactúan los hogares cuando cambia la mezcla de descuentos.

## Reproducción y fuente

`outputs/evaluation_results.json` contiene solo agregados, intervalos y la huella de la regla. `src/evaluate_rule.py` comprueba la regla congelada **antes** de leer el grupo reservado, calcula estimadores y sensibilidades, y nunca optimiza una nueva regla con esos hogares. `src/build_policy_comparison_d3.py` genera el gráfico interactivo desde ese JSON; `src/plot_evaluation.py` conserva la figura técnica. Fuente: Do y Jacoby, [paquete de réplica abierto](https://zenodo.org/records/10965745) y [estudio del Banco Mundial](https://documents1.worldbank.org/curated/en/321751586281645715/pdf/Optimal-Pricing-of-a-New-Utility-Service-The-Case-of-Piped-Water-in-Vietnam.pdf).
