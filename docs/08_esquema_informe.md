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

## Esquema del informe para quien llega al proyecto

El lector principal puede ser reclutador, economista aplicado o responsable de una decisión. En el primer minuto debe entender **qué pregunta se hizo, qué se encontró y qué no se puede afirmar**. Después debe poder verificar los datos y el método. Proponemos unas 14–18 páginas principales más apéndice, sujetas a la evidencia disponible; no se añaden páginas por apariencia.

### Portada y resumen

**Título sugerido:** *¿A quién conviene ofrecer un descuento de agua? Una regla evaluada fuera de muestra en Vietnam*.

El resumen de 150–180 palabras responde: pregunta, experimento, muestras de 1 039/446 hogares, regla elegida, diferencia principal con IC del 95 %, costo analítico y conclusión. Incluye fuente y enlace al repositorio, sin lenguaje promocional.

### 1. Introducción — La decisión que importa

- **1.1 El problema:** ¿qué queda de un descuento temporal cuando todos vuelven a la misma tarifa?
- **1.2 La pregunta:** asignar uno de los tres calendarios observados bajo un presupuesto comparable al descuento moderado para todos.
- **1.3 La contribución y el resultado adelantado:** evaluación fuera de muestra de una regla simple; menor costo calculado, mejora de uso no demostrada. Así el lector sabe desde el comienzo adónde llega el estudio.

**Visual:** ninguno; la decisión se explica en prosa breve.

### 2. Contexto — Qué pasó y cuándo

- **2.1 Los tres calendarios de 2016:** tarifa relativa y duración de cada descuento.
- **2.2 El resultado principal de 2017:** consumo posterior entre enero y mayo, cuando los tres brazos enfrentaron la misma tarifa relativa.
- **2.3 Presupuesto y alcance económico:** distinguir uso, subsidio calculado, pagos reales y bienestar.

**Figura 1: calendario de precios.** Tres bandas horizontales con los meses y descuentos efectivamente observados; señala la ventana posterior. Responde qué tratamiento recibió cada grupo y evita repetirlo en cada sección.

### 3. Datos — De la fuente pública a una muestra auditable

- **3.1 Procedencia y unidad hogar–mes:** DOI, licencia y archivos utilizados.
- **3.2 Auditoría:** duplicados, cobertura, tres hogares excluidos, lectura de 0,5 m³ y valores extremos.
- **3.3 Información anterior a la decisión:** historial de 2015, fecha de conexión y hogares sin historial comparable. Explicar por qué variables de 2016 no entran en la regla.

**Tabla 1: flujo de muestra y controles.** De 1 488 hogares originales a 1 485 analíticos y a la partición 1 039/446; controles que afectan interpretación. Diferenciar estas exclusiones de los 1 462 con monitoreo utilizable.

### 4. Diseño — Cómo se evitó escoger con el examen abierto

- **4.1 Aleatorización y comparación causal:** qué identifica la asignación y bajo qué supuestos.
- **4.2 Desarrollo y evaluación reservada:** qué se decide con cada grupo.
- **4.3 Reglas candidatas y presupuesto:** tres segmentos, 27 mapeos, filtro de costo y comparadores factibles.
- **4.4 Estimación e incertidumbre:** AIPW y cinco pliegues en lenguaje llano; una ecuación en el cuerpo, desarrollo técnico en apéndice. Distinguir IC individuales de valores *p* corregidos por Holm.
- **4.5 Criterio de éxito fijado antes de evaluar:** mejora de consumo con límite inferior del IC sobre cero y presupuesto satisfecho con incertidumbre.

**Tabla 2: protocolo congelado.** Umbral, regla, comparador, estimador, presupuesto, criterio y huellas digitales. El informe explica la lógica; Python y SQL quedan en el repositorio.

### 5. Evidencia de desarrollo — Por qué se probó esta regla

- **5.1 Efectos medios de los calendarios:** diferencias pequeñas e imprecisas; no equivalencia demostrada.
- **5.2 Selección:** reglas que pasaron el filtro y candidata (2, 3, 2). Separar el acto de seleccionar de una prueba confirmatoria.
- **5.3 Quién recibiría cada calendario:** bajo consumo histórico, alto y sin historial comparable.

**Figura 2: asignación por segmento.** Tres barras con número o proporción de hogares y calendario asignado. Responde *a quién alcanza la regla*. Es segmentación por uso pasado, no por ingreso o necesidad. Los contrastes completos de desarrollo van en tabla de apéndice para no duplicar figuras.

### 6. Evaluación reservada — La comparación que decide el caso

- **6.1 Cuatro políticas:** regla, descuento moderado universal, ningún descuento y descuento intenso no factible. Mostrar consumo posterior y subsidio analítico por separado.
- **6.2 Comparación principal emparejada:** regla menos moderado = +0,466 m³/hogar/mes; IC individual del 95 % [−0,327; 1,260]. Costo analítico = −87 119 VND/hogar, con su intervalo. No deducir la incertidumbre de la diferencia superponiendo los IC de cada política.
- **6.3 Comparación con no subsidiar:** alternativa de costo cero que impide reducir la decisión a dos políticas.
- **6.4 Veredicto:** el requisito presupuestario se cumple; el de mejora del uso no.

**Figura 3: comparación de políticas en dos paneles alineados.** Uso: puntos e IC individuales; costo: barras o puntos y referencia presupuestaria. Misma fila por política y unidades separadas. La versión D3 actual es una candidata a revisar, no la plantilla de todo el informe.

**Figura 4: diferencia emparejada e incertidumbre.** Una o dos filas: regla menos moderado y, si se incluye, regla menos ningún descuento. Eje con cero explícito y IC del 95 %. Es la figura que permite ver por qué el punto estimado positivo no basta.

**Tabla 3: cifras exactas.** Diferencias, IC, factibilidad y valores *p* ajustados que un lector técnico necesita citar. Evitar transcribir todos los rótulos de las figuras.

### 7. Sensibilidad — ¿Cambia el veredicto?

- **7.1 Lecturas procesadas y valores extremos:** 0,5→0 y tope mensual de 50 m³.
- **7.2 Fórmula de costo y estimador alternativo:** créditos posibles e IPW.
- **7.3 Presupuestos alternativos:** 75 % y 125 % solo en desarrollo; no nuevas pruebas confirmatorias en los 446 reservados.

**Tabla 4: robustez.** Escenario, diferencia de uso con IC y margen presupuestario. Una tabla compacta permite ver si cambia la conclusión sin agregar otro gráfico de intervalos casi idéntico.

### 8. Interpretación — Qué significa y qué falta

- **8.1 Menor costo calculado frente al moderado:** no se presenta como pago fiscal observado ni beneficio neto de la empresa.
- **8.2 Cobertura y distribución:** 51,8 % recibiría descuento; sin medidas de ingreso o necesidad, no se afirma equidad.
- **8.3 Límites para aplicar la regla:** exclusión de tres hogares, posible intercambio de agua, incertidumbre de selección, transportabilidad y ausencia de datos de bienestar/costos operativos.

**Visual:** ninguno adicional; aquí debe dominar la explicación económica.

### 9. Conclusión — La recomendación que permiten los datos

- **9.1 Respuesta directa:** no recomendar la regla como política que *demostró* aumentar el uso posterior. Sí reportar el menor subsidio calculado bajo los supuestos declarados.
- **9.2 Evidencia necesaria para una decisión real:** objetivo distributivo, costos observados, resultados de bienestar y diseño que examine interferencia y escala.

### Referencias y apéndice técnico

- **A. Fuente, licencia y diccionario de datos.**
- **B. Auditoría SQL y decisiones de limpieza.**
- **C. Estimador, remuestreo, corrección Holm y supuestos.**
- **D. Las 27 reglas, filtro presupuestario, huellas y resultados complementarios.**
- **E. Reproducción:** entorno, comandos comprobados y pruebas; enlaces al código Python/SQL y a las figuras vectoriales.

## Criterios visuales

- Cuatro figuras principales, cada una con una pregunta diferente: **calendario, asignación, comparación de políticas y diferencia decisiva**. Una serie temporal mensual solo se añadiría tras auditar su agregación y si realmente aclara la evolución; sería descriptiva, no otra prueba causal.
- Tipografía Latin Modern como el informe, ejes, unidades y anotaciones breves. La explicación extensa va en el pie y en el cuerpo del texto.
- Costo y consumo llevan escalas separadas. El PDF debe leerse en A4 y en pantalla. SVG/PDF vectoriales para el informe; HTML D3 interactivo como complemento de portafolio.
- Sin tarjetas, fotografías ni composición de revista alrededor de cada figura. El número de gráficos responde a las preguntas del estudio, no a una cuota estética.

## Diferencia con el borrador actual

El informe vigente condensa el estudio en ocho páginas, cuatro tablas y una figura. Este esquema adelanta el resultado, separa protocolo y evaluación, muestra visualmente los calendarios y la cobertura, y concede una figura a la **diferencia con incertidumbre** que decide la conclusión. El trabajo pendiente es redacción, diseño y edición del informe; no hace falta volver a estimar el proyecto solo para llenar páginas.

## Reglas para la redacción final

- Cada sección abre una pregunta o consecuencia que nace de la anterior. No repetir la definición de los tres grupos en cada página.
- Las cifras propias siempre indican muestra, ventana, unidad y carácter observado, estimado o simulado.
- Describir la aleatorización sin prometer inferencia exacta para los tres hogares excluidos ni ausencia demostrada de interferencia.
- Presentar el intervalo individual junto a la diferencia de consumo y los valores *p* corregidos por Holm en una frase separada; no llamar simultáneos a los intervalos.
- El ahorro es **subsidio analítico calculado**, no ganancia de la empresa ni reembolso fiscal verificado.
- La narración profesional conserva curiosidad, ejemplos y tensión; no adopta chistes, promoción personal ni afirmaciones sensacionalistas de la referencia de video.
