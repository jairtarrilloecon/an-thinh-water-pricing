# ¿A quién conviene ofrecer un descuento de agua?

**Idioma:** Español · [English](README_EN.md)

![Costo calculado y consumo posterior de cuatro políticas, con intervalos de confianza](outputs/fig_policy_comparison_d3.png)

[Ver gráfico interactivo (HTML para descargar y abrir)](outputs/fig_policy_comparison_d3.html) · [Leer el informe](docs/informe.pdf)

**En menos de un minuto.** En An Thinh, Vietnam, se asignaron al azar tres calendarios de precios del agua. Usé 1 039 hogares para diseñar una regla basada en el consumo anterior y reservé otros 446 para evaluarla sin volver a ajustarla. La regla ofrecería el descuento moderado a hogares con consumo previo bajo o sin historial comparable; al resto no le ofrecería descuento.

**Resultado.** Frente a dar el descuento moderado a todos, la regla reduce el *subsidio calculado* en **87 119 VND por hogar**. La diferencia estimada de consumo posterior es **+0,47 m³ por hogar y mes**, pero su intervalo de confianza individual del 95 % es **[−0,33; +1,26]**. Como incluye cero, **no se demostró una mejora del consumo**. El costo es una estimación analítica, no un pago observado.

**Habilidades demostradas:** auditoría de datos y SQL; evaluación con muestra reservada; estimación AIPW, remuestreo e intervalos de confianza en Python; pruebas automatizadas; comunicación estadística con D3.js y LaTeX.

## English summary

In a randomized water pricing experiment in An Thinh, Vietnam, I used 1,039 households to select a simple discount rule and held out 446 households for evaluation. Relative to giving everyone the moderate discount, the rule lowered the **estimated analytical subsidy by VND 87,119 per household**. Estimated later water use was **0.47 m³ higher per household per month**, but the individual 95% confidence interval for the difference was **[−0.33, +1.26]**. The data therefore do **not establish an increase in later use**. The subsidy figure is calculated, not an observed payment.

The repository demonstrates data auditing, SQL, Python policy evaluation, uncertainty quantification, automated tests, D3.js, and a reproducible LaTeX report.

## Empezar por aquí

| Si quieres ver… | Abre… |
| --- | --- |
| El resultado visual | [HTML interactivo para abrir localmente](outputs/fig_policy_comparison_d3.html) o [SVG vectorial](outputs/fig_policy_comparison_d3.svg) |
| El razonamiento económico | [Informe PDF](docs/informe.pdf) o [fuente LaTeX](docs/informe.tex) |
| Los resultados exactos | [JSON de evaluación](outputs/evaluation_results.json) y [CSV para gráficos](outputs/evaluation_chart_data.csv) |
| La regla y su evaluación | [Protocolo congelado](docs/04_protocolo_regla.md), [selección](src/learn_rule.py) y [evaluación](src/evaluate_rule.py) |
| Los controles | [Pruebas](tests/), [integridad exacta](verification/check_integrity.py) y [coherencia numérica](verification/check_results.py) |

El gráfico usa **dos escalas separadas**: costo calculado del subsidio y consumo posterior. Los puntos son estimaciones y las líneas son intervalos de confianza individuales del 95 %. La inferencia de las diferencias entre políticas se calcula por separado en el informe.

## Reproducir y verificar

Se usó Python 3.14. `requirements.lock` fija las versiones comprobadas del análisis; `requirements-visuals.txt` añade Playwright solo para exportar gráficos. Desde la raíz del repositorio:

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python verification/check_integrity.py
.venv/bin/python verification/check_results.py
.venv/bin/python -m pytest -q
```

Si Python no incluye `pip`, instala las mismas dependencias con `uv pip install --python .venv/bin/python -r requirements.lock`. [GitHub Actions](.github/workflows/tests.yml) ejecuta estos tres controles automáticamente, sin descargar microdatos.

- `check_integrity.py` compara **SHA-256 exactos** de resultados agregados y protocolos congelados con [el manifiesto](verification/frozen_artifacts.sha256). Detecta cambios de bytes.
- `check_results.py` compara **valores con tolerancias explícitas** entre JSON, CSV, D3 y las cifras redondeadas del informe. No sustituye al control de hashes.

Para regenerar las visualizaciones desde los JSON incluidos, instala `requirements-visuals.txt` y usa Chrome o Chromium:

```bash
.venv/bin/python -m pip install -r requirements-visuals.txt
.venv/bin/python src/export_policy_comparison_d3.py
.venv/bin/python src/build_report_figures_d3.py
tectonic --outdir docs docs/informe.tex
```

El HTML principal incluye D3 y Latin Modern localmente y abre sin servidor después de descargarlo; GitHub muestra el archivo, pero no ejecuta su interacción. La exportación produce SVG, PDF y PNG. Tectonic recompila el informe con los PDF vectoriales.

### Repetir la investigación original

Los microdatos **no** se distribuyen aquí. Para repetir la investigación completa, obtén el [paquete de réplica de Do y Jacoby](https://zenodo.org/records/10965745) mediante `src/download.py` en una copia aparte. El script comprueba los MD5 publicados. Después ejecuta, en ese orden, `src/audit.py`, `src/split.py`, `src/effects.py`, `python -m src.learn_rule` y `python -m src.evaluate_rule`. Estos pasos pueden sobrescribir los JSON agregados de esa copia.

Al terminar una ejecución independiente, compárala con los agregados publicados mediante `.venv/bin/python verification/check_results.py --candidate /ruta/a/la/copia`. Los conteos y la estructura se exigen iguales; las cifras decimales admiten las tolerancias indicadas en el script.

## Alcance y límites

La regla se eligió entre 27 candidatas usando solo desarrollo y se evaluó una vez en la muestra reservada. El presupuesto y el comparador principal se fijaron antes de abrirla. El [protocolo de efectos](docs/02_protocolo_efectos.md), el [protocolo de la regla](docs/04_protocolo_regla.md) y la [evaluación final](docs/06_evaluacion_final.md) documentan las decisiones.

No se comparó explícitamente la regla con una **política mixta aleatoria que subsidiara a una proporción similar de hogares**. Por eso el análisis no separa por completo el valor de *personalizar* del de *reducir la cobertura*. Añadir ese contraste ahora sería exploratorio; no cambia la prueba confirmatoria ni sus resultados. También faltan pagos observados, ingreso, bienestar y una medición de posibles efectos entre vecinos.

## Privacidad, fuente y licencias

`data/raw/`, `data/derived/`, los identificadores individuales, credenciales y entornos locales están excluidos de Git. Los JSON y CSV incluidos contienen solo agregados. La fuente es Do y Jacoby, [Zenodo DOI 10.5281/zenodo.10965745](https://zenodo.org/records/10965745), versión 2, **CC BY 4.0**; los datos originales no se redistribuyen aquí.

El **código propio** se publica bajo [MIT](LICENSE). D3.js, Latin Modern y los datos originales conservan sus licencias y atribuciones en [avisos de terceros](THIRD_PARTY_NOTICES.md). El informe y sus figuras no están cubiertos por la licencia MIT del código.
