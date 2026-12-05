# ¿A quién conviene ofrecer un descuento de agua?

Investigación reproducible sobre tres calendarios de descuentos asignados al azar a hogares conectados a la empresa de agua An Thinh, Vietnam. La pregunta es si una regla sencilla, fijada con información anterior a 2016, puede aumentar el consumo medio de agua entubada entre enero y mayo de 2017 frente a una política uniforme, con el mismo presupuesto de subsidios de 2016.

**Estado:** fuente auditada, [primeros efectos experimentales](docs/03_resultados_efectos.md) calculados y [regla de asignación congelada](docs/05_regla_congelada.md) en desarrollo. Los 446 hogares de evaluación permanecen reservados; aún no se evaluó la regla fuera de muestra ni existe recomendación de política.

## Fuente y límites

- Do y Jacoby, [paquete de réplica en Zenodo, DOI 10.5281/zenodo.10965745](https://zenodo.org/records/10965745), versión 2, licencia CC BY 4.0.
- [Artículo del Banco Mundial](https://documents1.worldbank.org/curated/en/321751586281645715/pdf/Optimal-Pricing-of-a-New-Utility-Service-The-Case-of-Piped-Water-in-Vietnam.pdf), que documenta la asignación, el calendario y la tarifa de referencia de VND 5 300/m³.
- Los datos brutos se descargan localmente y **no se incluyen en este repositorio**. Tampoco se descarga la encuesta de finales de 2016, que contiene nombres y variables medidas después de la asignación.

## Reproducir la auditoría

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/download.py
.venv/bin/python src/audit.py
```

Para repetir exactamente el entorno usado en esta primera ejecución (Python 3.14 en macOS), instalar `requirements.lock` en lugar de `requirements.txt`.

`download.py` verifica las huellas MD5 publicadas por Zenodo. `audit.py` ejecuta comprobaciones de claves, cobertura de meses, brazos y precios; escribe únicamente resultados agregados en [`outputs/audit_summary.json`](outputs/audit_summary.json). Las consultas equivalentes de control están en [`sql/01_auditoria.sql`](sql/01_auditoria.sql). La interpretación de estos controles está en [`docs/01_auditoria_fuente.md`](docs/01_auditoria_fuente.md).

La auditoría se reprodujo desde un clon limpio con el mismo resultado agregado. Ningún dato bruto está bajo seguimiento de Git.

## Partición fijada antes de estimar efectos

```bash
.venv/bin/python src/split.py
```

`src/split.py` lee únicamente identificador y brazo, sin consumo ni resultados. Divide por hogares dentro de cada brazo: **1 039 de desarrollo** y **446 de evaluación reservada**. El archivo individual de partición queda en `data/derived/` y se ignora en Git; [`outputs/split_summary.json`](outputs/split_summary.json) publica los tamaños y la huella del reparto. Los primeros efectos se estimarán solo en desarrollo para que los resultados de evaluación no guíen la regla. El [protocolo aprobado](docs/02_protocolo_efectos.md) explica esta decisión y las sensibilidades.

## Reproducir los primeros efectos

```bash
.venv/bin/python src/effects.py
.venv/bin/python src/plot_effects.py
.venv/bin/python -m pytest -q tests/test_split.py tests/test_effects.py
```

Los resultados agregados se guardan en [`outputs/effects_development.json`](outputs/effects_development.json) y la figura en [`outputs/fig_effects_development.png`](outputs/fig_effects_development.png). Su lectura económica y límites están en [`docs/03_resultados_efectos.md`](docs/03_resultados_efectos.md). Los intervalos del 95 % de la figura son individuales; los valores *p* de las tres comparaciones se ajustaron por Holm.

## Regla aprendida sin abrir evaluación

```bash
.venv/bin/python -m src.learn_rule
.venv/bin/python -m pytest -q tests/test_rule.py
```

El [protocolo de regla](docs/04_protocolo_regla.md) fijó tres segmentos históricos, 27 reglas posibles, evaluación AIPW con cinco pliegues y un filtro de incertidumbre presupuestaria. [`outputs/rule_frozen.json`](outputs/rule_frozen.json) guarda la regla seleccionada, el umbral, el presupuesto de desarrollo, los comparadores y las 27 estimaciones agregadas. La [lectura de desarrollo](docs/05_regla_congelada.md) indica que la candidata ahorra subsidio analítico, pero **no presenta una ventaja demostrada de consumo posterior**.

## Decisiones ya fijadas

- Unidad: hogar; tres calendarios **observados** durante 2016.
- Resultado principal: consumo medio mensual por hogar de enero a mayo de 2017, cuando los tres grupos pagaban la misma tarifa.
- Presupuesto de referencia: costo analítico esperado de asignar el calendario del grupo 2 a todos, calculado sin usar hogares de prueba. Es una comparación hipotética, no un desembolso contable observado; el artículo menciona créditos retroactivos al iniciar descuentos.
- Una regla futura podrá asignar los tres calendarios, incluido ninguno de los descuentos de 2016. Se evaluarán consumo posterior, costo, proporción subsidiada e incertidumbre fuera de muestra.
- No se inferirá ingreso a partir del consumo previo ni se atribuirá bienestar, salud o rentabilidad real a los metros cúbicos observados.

La auditoría identificó **1 485 hogares asignados con resultado completo**. Esta será la muestra principal aceptada; los 1 462 hogares usados por los autores para análisis con monitoreo trimestral serán una sensibilidad. La diferencia y la discrepancia documental de la fecha de aumento general de tarifa constan en el informe de auditoría.

El cruce entre el historial y el panel principal muestra que algunos ceros de julio de 2015 pasan a `0,5` en el panel. La auditoría documenta esa codificación y la sensibilidad que habrá que fijar antes de calcular efectos.
