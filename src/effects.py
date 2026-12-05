"""Build household aggregates and compare experimental arms in development.

Rows from the opposite partition are removed from each input chunk before
consumption or monitoring values are retained. The effects output uses only
development. Evaluation requires a separately frozen rule and entry point.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import t as student_t
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
SPLIT = ROOT / "data" / "derived" / "assignment_split.csv"
SPLIT_SUMMARY = ROOT / "outputs" / "split_summary.json"
SQL = ROOT / "sql" / "02_hogares_desarrollo.sql"
OUTPUT = ROOT / "outputs" / "effects_development.json"
PERMUTATIONS = 10_000
PERMUTATION_SEED = 20261205


def load_partition_households(partition: str) -> pd.DataFrame:
    if partition not in {"development", "evaluation"}:
        raise ValueError("Unknown partition")
    split = pd.read_csv(SPLIT, dtype={"hhcode": "string"})
    split_summary = json.loads(SPLIT_SUMMARY.read_text())
    if len(split) != split_summary["households"] or split.hhcode.duplicated().any():
        raise AssertionError("Frozen split missing or inconsistent")
    if set(split.partition) != {"development", "evaluation"} or set(split.arm) != {1, 2, 3}:
        raise AssertionError("Unexpected partition or arm")
    canonical = "\n".join(
        f"{row.hhcode},{row.arm},{row.partition}"
        for row in split.sort_values("hhcode").itertuples(index=False)
    ) + "\n"
    if hashlib.sha256(canonical.encode()).hexdigest() != split_summary["canonical_manifest_sha256"]:
        raise AssertionError("Frozen split digest changed")
    chosen = split.loc[split.partition.eq(partition), ["hhcode", "arm"]]
    other_ids = set(split.loc[split.partition.ne(partition), "hhcode"])
    chosen_ids = set(chosen.hhcode)
    expected_n = 1039 if partition == "development" else 446
    if chosen_ids & other_ids or len(chosen_ids) != expected_n or len(other_ids) != 1485 - expected_n:
        raise AssertionError("Evaluation reserve is not intact")

    # Stata has no predicate pushdown here. Each transient chunk is filtered
    # immediately; no opposite-partition observations survive into analysis.
    selected = []
    for chunk in pd.read_stata(
        RAW / "Usage_July15_May18.dta",
        convert_categoricals=False,
        columns=["hhcode", "year", "month", "group", "C", "p", "Nd"],
        chunksize=10_000,
    ):
        selected.append(chunk.loc[chunk.hhcode.isin(chosen_ids)].copy())
    months = pd.concat(selected, ignore_index=True)
    if set(months.hhcode) != chosen_ids or set(months.hhcode) & other_ids:
        raise AssertionError("Wrong households retained")
    if months.loc[months.month.notna(), ["hhcode", "year", "month"]].duplicated().any():
        raise AssertionError("Duplicate household-month key")
    if months.groupby("hhcode").group.nunique().ne(1).any():
        raise AssertionError("Arm changes within household")
    observed_arm = months.groupby("hhcode").group.first().astype(int)
    if not observed_arm.reindex(chosen.hhcode).eq(chosen.set_index("hhcode").arm).all():
        raise AssertionError("Split arms disagree with source")

    db = duckdb.connect()
    db.register("selected_months", months)
    households = db.execute(SQL.read_text()).df()
    if len(households) != len(chosen_ids):
        raise AssertionError("SQL did not return one row per selected household")
    if not households.months_outcome.eq(5).all() or not households.observed_outcome.eq(5).all():
        raise AssertionError("Primary result is incomplete")
    if not households.months_2016.eq(12).all() or not households.observed_2016.eq(12).all():
        raise AssertionError("2016 result is incomplete")
    post = months.loc[months.year.eq(2017) & months.month.between(1, 5)]
    if not np.allclose(post.p.to_numpy(), 1):
        raise AssertionError("Post-policy prices are not equal")

    history = pd.read_stata(
        RAW / "Usage_Sep2012_Jul2015.dta",
        convert_categoricals=False,
        columns=["hhcode", "year", "month", "consume"],
    )
    history = history.loc[
        history.hhcode.isin(chosen_ids) & history.year.eq(2015) & history.month.between(1, 5)
    ]
    if history[["hhcode", "year", "month"]].duplicated().any():
        raise AssertionError("Duplicate historical household-month key")
    earlier = history.groupby("hhcode").consume.agg(pre_mean_m3="mean", pre_months="count")
    admin = pd.read_stata(
        RAW / "admin2016.dta",
        convert_categoricals=False,
        columns=["hhcode", "first_connection"],
    )
    admin = admin.loc[admin.hhcode.isin(chosen_ids)]
    if admin.hhcode.duplicated().any() or len(admin) != len(chosen_ids):
        raise AssertionError("Administrative connection dates incomplete")
    households = households.merge(admin, on="hhcode", validate="one_to_one")
    households = households.merge(earlier, left_on="hhcode", right_index=True, how="left", validate="one_to_one")
    households["connected_by_2014"] = households.first_connection.le(pd.Timestamp("2014-12-31"))
    households["has_comparable_history"] = (
        households.connected_by_2014 & households.pre_months.eq(5)
    )
    households.loc[~households.has_comparable_history, "pre_mean_m3"] = np.nan
    return households


def load_development_households() -> pd.DataFrame:
    return load_partition_households("development")


def design(arms: pd.Series) -> pd.DataFrame:
    return pd.DataFrame(
        {"const": 1.0, "arm2": arms.eq(2).astype(float), "arm3": arms.eq(3).astype(float)},
        index=arms.index,
    )


def fit_contrasts(frame: pd.DataFrame, outcome: str) -> dict:
    if set(frame.arm.unique()) != {1, 2, 3}:
        raise AssertionError("All randomized arms required")
    y = frame[outcome].astype(float)
    if y.isna().any():
        raise AssertionError("Missing outcome")
    fit = sm.OLS(y, design(frame.arm)).fit(cov_type="HC3", use_t=True)
    means = {}
    for arm, part in frame.groupby("arm"):
        n = len(part)
        mean = float(part[outcome].mean())
        sd = float(part[outcome].std(ddof=1))
        delta = float(student_t.ppf(0.975, n - 1) * sd / np.sqrt(n))
        means[str(arm)] = {"n": n, "mean": mean, "sd": sd, "ci95_individual": [mean - delta, mean + delta]}
    vectors = {"1_minus_2": [0, -1, 0], "1_minus_3": [0, 0, -1], "2_minus_3": [0, 1, -1]}
    contrasts = {}
    for name, vector in vectors.items():
        test = fit.t_test(vector)
        contrasts[name] = {
            "difference_m3_per_month": float(np.asarray(test.effect).item()),
            "standard_error": float(np.asarray(test.sd).item()),
            "ci95_individual": [float(v) for v in test.conf_int(alpha=0.05).ravel()],
            "p_individual": float(np.asarray(test.pvalue).item()),
        }
    adjusted = multipletests([entry["p_individual"] for entry in contrasts.values()], method="holm")[1]
    for entry, p_value in zip(contrasts.values(), adjusted, strict=True):
        entry["p_holm_family_of_three"] = float(p_value)
    global_test = fit.f_test("arm2 = 0, arm3 = 0")
    return {
        "means": means,
        "contrasts": contrasts,
        "global_hc3_f": float(np.asarray(global_test.fvalue).item()),
        "global_hc3_p": float(np.asarray(global_test.pvalue).item()),
    }


def permutation_p(frame: pd.DataFrame, outcome: str) -> dict:
    y = frame[outcome].to_numpy(dtype=float)
    arms = frame.arm.to_numpy(dtype=int)
    sizes = np.bincount(arms, minlength=4)[1:]
    grand_mean = float(y.mean())

    def between_statistic(labels: np.ndarray) -> float:
        sums = np.bincount(labels, weights=y, minlength=4)[1:]
        return float(np.sum(sizes * (sums / sizes - grand_mean) ** 2))

    observed = between_statistic(arms)
    rng = np.random.default_rng(PERMUTATION_SEED)
    extreme = sum(
        between_statistic(rng.permutation(arms)) >= observed - 1e-12
        for _ in range(PERMUTATIONS)
    )
    return {"statistic_between_group_ss": observed, "permutations": PERMUTATIONS,
            "seed": PERMUTATION_SEED, "p_plus_one": (extreme + 1) / (PERMUTATIONS + 1)}


def adjusted_contrasts(frame: pd.DataFrame) -> dict:
    imputation_mean = float(frame.loc[frame.has_comparable_history, "pre_mean_m3"].mean())
    x = design(frame.arm)
    x["pre_mean_centered"] = frame.pre_mean_m3.fillna(imputation_mean) - imputation_mean
    x["missing_pre"] = (~frame.has_comparable_history).astype(float)
    x["connected_by_2014"] = frame.connected_by_2014.astype(float)
    fit = sm.OLS(frame.outcome_m3.astype(float), x).fit(cov_type="HC3", use_t=True)
    contrasts = {}
    for name, vector in {
        "1_minus_2": [0, -1, 0, 0, 0, 0],
        "1_minus_3": [0, 0, -1, 0, 0, 0],
        "2_minus_3": [0, 1, -1, 0, 0, 0],
    }.items():
        test = fit.t_test(vector)
        contrasts[name] = {
            "difference_m3_per_month": float(np.asarray(test.effect).item()),
            "ci95_individual": [float(v) for v in test.conf_int(alpha=0.05).ravel()],
            "p_individual": float(np.asarray(test.pvalue).item()),
        }
    return {"n_comparable_history": int(frame.has_comparable_history.sum()),
            "imputation_mean_development": imputation_mean, "contrasts": contrasts}


def descriptive_means(frame: pd.DataFrame, outcome: str) -> dict:
    return {str(arm): {"n": len(part), "mean": float(part[outcome].mean()),
                       "sd": float(part[outcome].std(ddof=1))}
            for arm, part in frame.groupby("arm")}


def run() -> dict:
    frame = load_development_households()
    monitored = frame.loc[frame.has_monitoring.eq(1)]
    result = {
        "source": "https://doi.org/10.5281/zenodo.10965745",
        "sample": "development_only; evaluation reserve unopened",
        "split_sha256": json.loads(SPLIT_SUMMARY.read_text())["canonical_manifest_sha256"],
        "n_development": len(frame),
        "n_evaluation_reserved": 446,
        "outcome": "household average monthly C, January-May 2017, processed panel m3",
        "primary": fit_contrasts(frame, "outcome_m3"),
        "primary_global_permutation": permutation_p(frame, "outcome_m3"),
        "sensitivity_monitoring": fit_contrasts(monitored, "outcome_m3"),
        "sensitivity_half_m3_to_zero": fit_contrasts(frame, "outcome_floor_zero_m3"),
        "sensitivity_cap_monthly_50_m3": fit_contrasts(frame, "outcome_cap50_m3"),
        "sensitivity_pre_adjusted": adjusted_contrasts(frame),
        "secondary_2016_usage_m3_per_month": descriptive_means(frame, "usage_2016_m3"),
        "secondary_2016_analytical_subsidy_vnd_per_household": descriptive_means(frame, "subsidy_2016_vnd"),
        "limits": [
            "Three original randomized households cannot be recovered after post-assignment exclusion.",
            "Sharing water may violate no-interference; effects refer to the observed experimental mix.",
            "C=0.5 sometimes replaces historical zeros, but not all such values are proven zeros.",
            "2016 subsidy is 5300*C*(1-p), omitting possible retroactive credits and actual settlements.",
            "Individual 95% intervals are not multiplicity-adjusted; Holm adjustment applies only to p-values.",
        ],
    }
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    return result


if __name__ == "__main__":
    result = run()
    print(json.dumps({"output": str(OUTPUT), "n_development": result["n_development"],
                      "n_evaluation_reserved": result["n_evaluation_reserved"]}, ensure_ascii=False))
