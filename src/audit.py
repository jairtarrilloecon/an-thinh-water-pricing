"""Reproducible, aggregate-only source audit; no treatment effects are estimated."""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, f_oneway

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "outputs" / "audit_summary.json"


def audit() -> dict:
    main = pd.read_stata(RAW / "Usage_July15_May18.dta", convert_categoricals=False)
    history = pd.read_stata(RAW / "Usage_Sep2012_Jul2015.dta", convert_categoricals=False)
    admin = pd.read_stata(RAW / "admin2016.dta", convert_categoricals=False)
    db = duckdb.connect()
    db.register("main", main)
    db.register("history", history)
    db.register("admin", admin)

    assigned = main.loc[main.group.notna()].copy()
    pre = assigned.loc[assigned.year.eq(2015) & assigned.month.between(7, 12)]
    post = assigned.loc[assigned.year.eq(2017) & assigned.month.between(1, 5)]
    first_year = assigned.loc[assigned.year.eq(2016)]

    arm_counts = assigned.groupby("hhcode").group.first().value_counts().sort_index()
    monitored_ids = set(assigned.loc[assigned.Nd.notna(), "hhcode"])
    assigned_ids = set(assigned.hhcode)
    observed_pre_months = pre.groupby("hhcode").C.count()
    observed_post_months = post.groupby("hhcode").C.count()
    observed_first_year_months = first_year.groupby("hhcode").C.count()
    high_first_year = first_year.loc[first_year.C.gt(50)]
    july_2015 = main.loc[main.year.eq(2015) & main.month.eq(7), ["hhcode", "C"]]
    july_history = history.loc[
        history.year.eq(2015) & history.month.eq(7), ["hhcode", "consume"]
    ]
    overlap = july_2015.merge(july_history, on="hhcode", validate="one_to_one")
    historical_zero = overlap.consume.eq(0)

    def floor_count_by_arm(rows: pd.DataFrame) -> dict[str, int]:
        return {
            str(int(arm)): int(part.C.eq(0.5).sum())
            for arm, part in rows.groupby("group")
        }
    household = assigned.groupby("hhcode").agg(arm=("group", "first"))
    household["monitored"] = household.index.isin(monitored_ids)
    household["mean_pre_m3"] = pre.groupby("hhcode").C.mean()
    household["months_pre"] = observed_pre_months
    household = household.join(admin.set_index("hhcode")[["first_connection"]])
    household["tenure_months"] = (
        pd.Timestamp("2015-12-31") - household.first_connection
    ).dt.days / 30.4375
    monitoring_table = pd.crosstab(household.arm, household.monitored)
    pre_anova = f_oneway(*[part.mean_pre_m3 for _, part in household.groupby("arm")])
    monitoring_chi2 = chi2_contingency(monitoring_table)

    duplicate_valid_keys = int(
        db.sql("""SELECT count(*) FROM (
          SELECT hhcode, year, month FROM main WHERE month IS NOT NULL
          GROUP BY 1,2,3 HAVING count(*) > 1)""").fetchall()[0][0]
    )
    price = db.sql("""SELECT year, month, "group", min(p), max(p)
        FROM main WHERE year = 2016 AND "group" IS NOT NULL
        GROUP BY 1,2,3 ORDER BY 1,2,3""").fetchall()
    deviations = []
    for year, month, arm, low, high in price:
        expected = (
            0.5 if arm == 1 and month <= 6 else
            0.25 if arm == 1 else
            0.5 if arm == 2 and month >= 7 else
            1.0
        )
        if abs(low - expected) > 1e-6 or abs(high - expected) > 1e-6:
            deviations.append([int(year), int(month), int(arm), low, high, expected])

    summary = {
        "source": "https://doi.org/10.5281/zenodo.10965745",
        "source_version": "v2, published 2024-04-12",
        "license": "CC BY 4.0",
        "main_rows": len(main),
        "main_columns": list(main.columns),
        "main_households": int(main.hhcode.nunique()),
        "rows_missing_month": int(main.month.isna().sum()),
        "valid_household_month_duplicate_keys": duplicate_valid_keys,
        "assigned_households": len(assigned_ids),
        "unassigned_households": int(main.hhcode.nunique() - len(assigned_ids)),
        "assigned_households_by_arm": {str(int(k)): int(v) for k, v in arm_counts.items()},
        "monitored_households": len(monitored_ids),
        "assigned_without_monitoring": len(assigned_ids - monitored_ids),
        "missing_monitoring_by_arm": {
            str(int(arm)): int(monitoring_table.loc[arm, False])
            for arm in sorted(household.arm.unique())
        },
        "pre_mean_m3_per_month_by_arm": {
            str(int(arm)): round(float(part.mean_pre_m3.mean()), 3)
            for arm, part in household.groupby("arm")
        },
        "pre_sd_m3_per_month_by_arm": {
            str(int(arm)): round(float(part.mean_pre_m3.std()), 3)
            for arm, part in household.groupby("arm")
        },
        "pre_mean_months_observed_by_arm": {
            str(int(arm)): round(float(part.months_pre.mean()), 3)
            for arm, part in household.groupby("arm")
        },
        "pre_mean_connection_tenure_months_by_arm": {
            str(int(arm)): round(float(part.tenure_months.mean()), 3)
            for arm, part in household.groupby("arm")
        },
        "pre_consumption_anova_p": round(float(pre_anova.pvalue), 4),
        "missing_monitoring_chi_square_p": round(float(monitoring_chi2.pvalue), 4),
        "baseline_jul_dec_2015_observed_months": {
            str(int(k)): int(v) for k, v in observed_pre_months.value_counts().sort_index().items()
        },
        "half_m3_rows_by_arm_pre": floor_count_by_arm(pre),
        "half_m3_rows_by_arm_2016": floor_count_by_arm(first_year),
        "half_m3_rows_by_arm_outcome": floor_count_by_arm(post),
        "july_2015_overlap_with_history": {
            "matched_rows": len(overlap),
            "history_zero_rows": int(historical_zero.sum()),
            "zero_history_half_m3_panel": int((historical_zero & overlap.C.eq(0.5)).sum()),
            "zero_history_missing_panel": int((historical_zero & overlap.C.isna()).sum()),
            "zero_history_other_panel": int(
                (historical_zero & overlap.C.notna() & overlap.C.ne(0.5)).sum()
            ),
            "positive_history_half_m3_panel": int((~historical_zero & overlap.C.eq(0.5)).sum()),
            "positive_history_other_mismatch": int(
                (~historical_zero & overlap.C.notna() & overlap.C.ne(overlap.consume)).sum()
            ),
        },
        "outcome_jan_may_2017_observed_months": {
            str(int(k)): int(v) for k, v in observed_post_months.value_counts().sort_index().items()
        },
        "outcome_months_with_nonunit_relative_price": int((post.p - 1).abs().gt(1e-6).sum()),
        "first_year_rows": len(first_year),
        "first_year_missing_consumption_rows": int(first_year.C.isna().sum()),
        "first_year_households_with_12_consumption_months": int(observed_first_year_months.eq(12).sum()),
        "first_year_consumption_max_m3": float(first_year.C.max()),
        "first_year_rows_above_50_m3": int(first_year.C.gt(50).sum()),
        "first_year_households_with_month_above_50_m3": int(high_first_year.hhcode.nunique()),
        "first_year_rows_above_100_m3": int(first_year.C.gt(100).sum()),
        "log_consumption_mismatches": int((~np.isclose(
            main.loc[main.C.notna(), "lnC"], np.log(main.loc[main.C.notna(), "C"]), atol=1e-5
        )).sum()),
        "log_price_mismatches": int((~np.isclose(
            main.loc[main.p.notna(), "lnP"], np.log(main.loc[main.p.notna(), "p"]), atol=1e-5
        )).sum()),
        "transition_prior_months_missing_consumption": {
            "2015-12": int(assigned.loc[assigned.year.eq(2015) & assigned.month.eq(12), "C"].isna().sum()),
            "2016-06": int(assigned.loc[assigned.year.eq(2016) & assigned.month.eq(6), "C"].isna().sum()),
        },
        "first_year_price_schedule_deviations": deviations,
        "history_households": int(history.hhcode.nunique()),
        "assigned_matched_to_history": len(assigned_ids & set(history.hhcode)),
        "admin_households": int(admin.hhcode.nunique()),
        "assigned_matched_to_admin": len(assigned_ids & set(admin.hhcode)),
        "assigned_connected_after_2015": int(admin.loc[admin.hhcode.isin(assigned_ids), "first_connection"].gt(pd.Timestamp("2015-12-31")).sum()),
    }
    assert duplicate_valid_keys == 0
    assert not deviations
    assert len(observed_post_months) == len(assigned_ids)
    assert observed_post_months.eq(5).all()
    assert summary["outcome_months_with_nonunit_relative_price"] == 0
    assert observed_first_year_months.eq(12).all()
    assert len(overlap) > 0
    assert summary["log_consumption_mismatches"] == 0
    assert summary["log_price_mismatches"] == 0
    assert len(assigned_ids & set(admin.hhcode)) == len(assigned_ids)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, ensure_ascii=False))
