# Who should receive a water price discount?

**Language:** [Español](README.md) · English

![Calculated subsidy cost and later water use for four policies, with individual 95% confidence intervals](outputs/fig_policy_comparison_d3.png)

[Open the interactive D3 chart after downloading the HTML](outputs/fig_policy_comparison_d3.html) · [Read the full report in Spanish](docs/informe.pdf)

## The question and the result

In An Thinh, Vietnam, households were randomly assigned to three water price schedules. Could a simple rule based on earlier water use offer discounts to fewer households, lower the calculated subsidy cost, and still improve water use after the discounts ended?

I used **1,039 households** to select a rule from 27 candidates, then evaluated the frozen rule on **446 held-out households**. Compared with giving everyone the moderate discount, the rule reduced the **estimated analytical subsidy by VND 87,119 per household**. Estimated later use was **0.47 m³ higher per household per month**, but its individual 95% confidence interval for the difference was **[−0.33, +1.26]**. The evidence does **not establish an increase in later use**. The subsidy is calculated from a formula; it is not an observed payment.

The project demonstrates reproducible data auditing and SQL, Python policy evaluation with AIPW and uncertainty estimates, automated tests, D3.js charts, and a LaTeX research report. **Spanish is the primary language** of the research documentation and figures.

## Explore the work

| Item | File |
| --- | --- |
| Main chart | [Interactive HTML](outputs/fig_policy_comparison_d3.html), [SVG](outputs/fig_policy_comparison_d3.svg), [PNG](outputs/fig_policy_comparison_d3.png) |
| Research report | [PDF in Spanish](docs/informe.pdf), [LaTeX source](docs/informe.tex) |
| Exact aggregate results | [Evaluation JSON](outputs/evaluation_results.json), [chart CSV](outputs/evaluation_chart_data.csv) |
| Methods | [Frozen protocol](docs/04_protocolo_regla.md), [rule selection](src/learn_rule.py), [held-out evaluation](src/evaluate_rule.py) |
| Verification | [Exact hashes](verification/check_integrity.py), [numerical checks](verification/check_results.py), [automated tests](tests/) |

The chart places **calculated subsidy cost** and **later water use** on separate aligned scales. Its intervals describe each policy individually. The uncertainty for differences between policies is reported separately in the Spanish report.

## Verify without microdata

The published repository contains aggregate outputs, not household records. With Python 3.14:

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python verification/check_integrity.py
.venv/bin/python verification/check_results.py
.venv/bin/python -m pytest -q
```

If Python lacks `pip`, install the locked dependencies with `uv pip install --python .venv/bin/python -r requirements.lock`. [GitHub Actions](.github/workflows/tests.yml) runs the same checks. The hash check requires the frozen files to match **byte for byte**; the numerical check uses explicit tolerances for results and rounded displays.

The main HTML bundles D3 and the Latin Modern fonts, so it can be downloaded and opened without a server. To regenerate its static exports and the other report figures, install `requirements-visuals.txt`, use Chrome or Chromium, and run `src/export_policy_comparison_d3.py` followed by `src/build_report_figures_d3.py`. Tectonic compiles `docs/informe.tex`.

## Scope and limitations

The three observed schedules were randomized, but the personalized rule was evaluated using the held-out sample and a fixed analytical budget, not deployed by the water utility. The analysis did **not** explicitly compare the rule with a random mixed policy covering a similar share of households. It therefore cannot fully separate the value of personalization from the value of offering discounts to fewer households. Such a comparison after viewing the held-out outcomes would be exploratory. The research also lacks observed payments and direct measures of income, welfare, and possible spillovers between neighbors.

The original replication data are credited to [Do and Jacoby on Zenodo](https://zenodo.org/records/10965745) under CC BY 4.0; microdata are not redistributed. Original project code is under [MIT](LICENSE). D3.js, Latin Modern, and the original data retain their own terms, described in [third-party notices](THIRD_PARTY_NOTICES.md). The full methodology and interpretation remain in Spanish in the [main README](README.md) and the [report](docs/informe.pdf).
