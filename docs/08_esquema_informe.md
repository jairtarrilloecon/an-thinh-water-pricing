# Esquema narrativo del informe de investigación

**Propósito del proyecto:** demostrar una decisión económica defendible, no exhibir un modelo por sí mismo. El portafolio debe permitir que un lector vea cómo se auditaron datos reales, se usó un experimento aleatorio, se construyó una regla con presupuesto y se aceptó un resultado que no confirma la ventaja esperada. De aquí saldrán el repositorio verificable y piezas educativas de LinkedIn sobre preguntas distintas.

**Pregunta rectora:** ¿puede una regla sencilla decidir qué hogares reciben uno de tres descuentos observados y aumentar el uso de agua **después** de que esos descuentos terminan, sin gastar más que ofrecer el calendario moderado a todos?

**Contrato narrativo:** abrir con una decisión reconocible; revelar pronto qué no basta con mirar; mostrar el método solo cuando resuelve una duda concreta; presentar la cifra sorprendente junto con su incertidumbre; volver a la decisión inicial sin adjudicar bienestar, causalidad exacta bajo interferencia ni ganancias contables no observadas. Se toma del ejemplo narrativo aportado por el usuario la secuencia **escena → pregunta → complicación → evidencia → interpretación → límite → regreso a la pregunta**, no su tono humorístico ni sus frases.

| Momento del relato | Pregunta que sostiene la lectura | Evidencia o artefacto | Qué demuestra profesionalmente |
|---|---|---|---|
| 1. La factura deja de estar rebajada | Si todos vuelven a la misma tarifa, ¿qué queda de un subsidio temporal? | Tres calendarios reales, ventana común enero–mayo 2017 | Define un problema económico dinámico sin inventar una empresa defectuosa. |
| 2. La solución intuitiva tropieza con el presupuesto | ¿Conviene subsidiar a todos o reservar recursos? | Costo calculado del grupo 2 como referencia, cobertura de hogares | Formula una decisión de asignación con restricción explícita. |
| 3. El azar ofrece una oportunidad poco común | ¿Cómo distinguir el efecto del precio de las diferencias entre hogares? | Aleatorización, auditoría de 1 485 hogares y advertencia sobre tres exclusiones | Muestra criterio causal y límites de identificación. |
| 4. El dato que parece inocente puede mirar al futuro | ¿Qué información existía al asignar los descuentos? | Historia enero–mayo 2015, conexión anterior y tres segmentos | Evita fuga temporal y hace transparente la ingeniería de datos. |
| 5. La regla compite antes del veredicto | ¿Cómo escoger sin usar el examen final para entrenar? | 27 reglas, AIPW con cinco pliegues, filtro de costo, huellas y partición 1 039/446 | Une SQL, Python, econometría y presupuesto reproducible. |
| 6. El resultado cambia la historia | ¿Un punto estimado favorable basta para afirmar que funciona? | Diferencia +0,466 m³/mes, IC individual [−0,327; 1,260]; costo −87 119 VND | Distingue dirección estimada, precisión y ahorro calculado. |
| 7. Aparece una tercera alternativa | ¿Qué aporta la regla frente a no subsidiar? | Uniforme 3 factible, diferencia de uso imprecisa, costo cero en el componente analizado | Evita el falso dilema entre regla y descuento universal. |
| 8. Regreso a la decisión | ¿Qué recomendaría una persona responsable con esta evidencia? | Regla no supera criterio de consumo; sí pasa presupuesto; faltan bienestar e interferencia | Ofrece una conclusión profesional condicionada. |

## Estructura prevista del artículo LaTeX

1. **Portada académica y resumen.** Título que presenta la decisión. Resumen con pregunta, diseño, muestra, resultado principal y conclusión en menos de 180 palabras. Latin Modern, igual que los informes de microeconomía del usuario y cercano al cuerpo Computer Modern del artículo original de Do y Jacoby.
2. **Introducción narrativa.** Escena hipotética explícita, sin atribuir una conducta concreta a la empresa real. El giro: el objetivo es uso posterior, no ventas durante la rebaja. Termina con pregunta y contribución.
3. **Contexto económico y diseño experimental.** Tres calendarios, mecanismo de experiencia o persistencia como hipótesis del estudio original, presupuesto y resultado elegido. Explicar por qué no estimamos bienestar estructural.
4. **Datos y auditoría.** Procedencia, llave hogar–mes, 1 488 originales/1 485 analíticos, monitoreo 1 462, codificación 0,5, fechas de conexión y pretratamiento. Diagrama temporal y tabla de variables.
5. **Protocolo causal y regla.** Potenciales resultados bajo tres brazos, AIPW/IPW, 27 mapeos, cinco pliegues, presupuesto incierto, regla congelada, holdout. Ecuación suficiente para reproducir y explicación en lenguaje llano.
6. **Resultados.** Efectos medios en desarrollo; regla elegida; evaluación reservada. Tabla con valor y costo, diferencias emparejadas y dos tipos de incertidumbre. Figura de consumo y subsidio. Cobertura por segmento.
7. **Pruebas de tensión.** 0,5→0, tope 50 m³, créditos posibles, IPW, presupuesto 75 % y 125 % solo en desarrollo. Separar robustez de confirmación.
8. **Interpretación económica y límites.** Ahorro calculado vs mejora no demostrada; alternativa sin subsidio; facturación bruta como conversión del uso; interferencia, exclusiones, selección de regla, datos de bienestar ausentes.
9. **Conclusión y ruta de decisión.** Responder la pregunta inicial: no implementar la regla como política que aumenta consumo; qué información y diseño adicional exigir antes de una aplicación real.
10. **Apéndice de reproducción.** Comandos exactos, huellas, tablas de fuente y licencia. Referencias primarias y metodológicas completas.

## Reglas para la redacción final

- Cada sección abre una pregunta o consecuencia que nace de la anterior. No repetir la definición de los tres grupos en cada página.
- Las cifras propias siempre indican muestra, ventana, unidad y carácter observado, estimado o simulado.
- Describir la aleatorización sin prometer inferencia exacta para los tres hogares excluidos ni ausencia demostrada de interferencia.
- Presentar el intervalo individual junto a la diferencia de consumo y los valores *p* corregidos por Holm en una frase separada; no llamar simultáneos a los intervalos.
- El ahorro es **subsidio analítico calculado**, no ganancia de la empresa ni reembolso fiscal verificado.
- La narración profesional conserva curiosidad, ejemplos y tensión; no adopta chistes, promoción personal ni afirmaciones sensacionalistas de la referencia de video.
