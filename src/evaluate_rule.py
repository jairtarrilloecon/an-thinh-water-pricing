"""One final out-of-sample evaluation of the previously frozen policy.

The script verifies the frozen rule and protocol hashes before loading reserved
outcomes. It never selects a new threshold, mapping, comparator, or model.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests

from src.effects import load_development_households, load_partition_households
from src.learn_rule import crossfit_scores, fit_nuisance, make_segments, rule_contributions

ROOT = Path(__file__).resolve().parents[1]
RULE_FILE = ROOT / "outputs" / "rule_frozen.json"
PROTOCOL = ROOT / "docs" / "04_protocolo_regla.md"
SPLIT_SUMMARY = ROOT / "outputs" / "split_summary.json"
OUTPUT = ROOT / "outputs" / "evaluation_results.json"
FROZEN_RULE_SHA256 = "ef3efc973291159216648e2cf9a1d65d41759085506f5285fa25935ac85e80f4"
BOOTSTRAPS = 5_000
BOOTSTRAP_SEED = "2026-12-05-evaluation-bootstrap-v1"


def verify_frozen_rule() -> dict:
    raw = RULE_FILE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != FROZEN_RULE_SHA256:
        raise AssertionError("Frozen policy file changed")
    rule = json.loads(raw)
    if rule["status"] != "frozen_before_evaluation":
        raise AssertionError("Policy was not frozen")
    if rule["protocol_sha256"] != hashlib.sha256(PROTOCOL.read_bytes()).hexdigest():
        raise AssertionError("Policy protocol changed after freezing")
    split = json.loads(SPLIT_SUMMARY.read_text())
    if rule["split_manifest_sha256"] != split["canonical_manifest_sha256"]:
        raise AssertionError("Evaluation split changed")
    if rule["n_development"] != 1039 or rule["n_evaluation_reserved"] != 446:
        raise AssertionError("Unexpected sample sizes")
    return rule


def aipw_matrix(arms: np.ndarray, observed: np.ndarray, predictions: np.ndarray,
                propensities: np.ndarray) -> np.ndarray:
    """One score per possible arm; predictions are trained outside evaluation."""
    arms = np.asarray(arms, dtype=int) - 1
    observed = np.asarray(observed, dtype=float)
    propensities = np.asarray(propensities, dtype=float)
    if predictions.shape != (len(observed), 3) or len(propensities) != 3:
        raise ValueError("Unexpected prediction dimensions")
    if np.any((arms < 0) | (arms > 2)) or not np.isfinite(observed).all() or not np.isfinite(predictions).all():
        raise ValueError("Invalid observed arms, outcomes, or predictions")
    if np.any(propensities <= 0) or not np.isclose(propensities.sum(), 1):
        raise ValueError("Invalid randomization probabilities")
    score = predictions.copy()
    rows = np.arange(len(observed))
    score[rows, arms] += (observed - predictions[rows, arms]) / propensities[arms]
    return score


def ipw_matrix(arms: np.ndarray, observed: np.ndarray, propensities: np.ndarray) -> np.ndarray:
    arms = np.asarray(arms, dtype=int) - 1
    observed = np.asarray(observed, dtype=float)
    score = np.zeros((len(observed), 3))
    score[np.arange(len(observed)), arms] = observed / propensities[arms]
    return score


def rng_for(label: str) -> np.random.Generator:
    digest = hashlib.sha256(f"{BOOTSTRAP_SEED}:{label}".encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "big"))


def bootstrap_one_sample(scores: np.ndarray, label: str) -> dict:
    scores = np.asarray(scores, dtype=float)
    rng = rng_for(label)
    # Chunked draws avoid retaining a large household-by-bootstrap matrix.
    draws = []
    for count in [min(1000, BOOTSTRAPS - start) for start in range(0, BOOTSTRAPS, 1000)]:
        indices = rng.integers(0, len(scores), size=(count, len(scores)))
        draws.append(scores[indices].mean(axis=1))
    sampled = np.concatenate(draws)
    return {"estimate": float(scores.mean()),
            "ci95_individual": [float(x) for x in np.quantile(sampled, [0.025, 0.975])],
            "upper_95_one_sided": float(np.quantile(sampled, 0.95))}


def bootstrap_two_sample(test_scores: np.ndarray, development_scores: np.ndarray,
                         label: str) -> dict:
    test_scores = np.asarray(test_scores, dtype=float)
    development_scores = np.asarray(development_scores, dtype=float)
    rng = rng_for(label)
    draws = []
    for count in [min(1000, BOOTSTRAPS - start) for start in range(0, BOOTSTRAPS, 1000)]:
        idx_test = rng.integers(0, len(test_scores), size=(count, len(test_scores)))
        idx_dev = rng.integers(0, len(development_scores), size=(count, len(development_scores)))
        draws.append(test_scores[idx_test].mean(axis=1) - development_scores[idx_dev].mean(axis=1))
    sampled = np.concatenate(draws)
    return {"estimate": float(test_scores.mean() - development_scores.mean()),
            "ci95_individual": [float(x) for x in np.quantile(sampled, [0.025, 0.975])],
            "upper_95_one_sided": float(np.quantile(sampled, 0.95))}


def normal_p_for_paired_difference(scores: np.ndarray) -> float:
    scores = np.asarray(scores, dtype=float)
    se = float(scores.std(ddof=1) / np.sqrt(len(scores)))
    if se == 0:
        return 1.0 if np.isclose(scores.mean(), 0) else 0.0
    return float(2 * norm.sf(abs(scores.mean() / se)))


def evaluate_scores(rule: dict, development: pd.DataFrame, evaluation: pd.DataFrame,
                    dev_scores: dict[str, np.ndarray]) -> dict:
    """All choices arrive frozen; this function only computes heldout scores."""
    threshold = float(rule["prior_use_median_threshold_m3"])
    if not np.isclose(threshold, development.loc[development.has_comparable_history, "pre_mean_m3"].median()):
        raise AssertionError("Frozen segment threshold no longer matches development")
    segments = make_segments(evaluation, threshold)
    yhat, khat, nuisance_prior_mean = fit_nuisance(development, evaluation)
    arms = evaluation.arm.to_numpy(dtype=int)
    propensity = np.bincount(arms, minlength=4)[1:] / len(evaluation)
    if len(evaluation) != rule["n_evaluation_reserved"] or set(arms) != {1, 2, 3}:
        raise AssertionError("Reserved sample was altered")
    y = evaluation.outcome_m3.to_numpy(dtype=float)
    k = evaluation.subsidy_2016_vnd.to_numpy(dtype=float)
    outcome_scores = aipw_matrix(arms, y, yhat, propensity)
    cost_scores = aipw_matrix(arms, k, khat, propensity)
    ipw_y = ipw_matrix(arms, y, propensity)
    ipw_k = ipw_matrix(arms, k, propensity)
    selected = tuple(rule["primary"]["selected_mapping"])
    best_uniform = tuple(rule["primary"]["best_uniform_mapping"])
    if len(selected) != 3 or any(arm not in (1, 2, 3) for arm in selected):
        raise AssertionError("Invalid frozen policy")
    feasible_uniform = [tuple(entry["mapping"]) for entry in rule["primary"]["candidates"]
                        if entry["uniform"] and entry["eligible"]]
    if best_uniform not in feasible_uniform or selected not in [tuple(c["mapping"]) for c in rule["primary"]["candidates"]]:
        raise AssertionError("Frozen policy and comparator not in frozen candidate set")
    mappings = {"selected": selected, **{f"uniform_{arm}": (arm, arm, arm) for arm in (1, 2, 3)}}
    policies = {}
    for name, mapping in mappings.items():
        ys = rule_contributions(outcome_scores, segments, mapping)
        ks = rule_contributions(cost_scores, segments, mapping)
        use = bootstrap_one_sample(ys, f"{name}:outcome")
        policies[name] = {
            "mapping": list(mapping),
            "outcome_m3_per_month": use,
            "gross_billing_jan_may_2017_vnd_per_household_at_5300": {
                "estimate": use["estimate"] * 5 * 5300,
                "ci95_individual": [value * 5 * 5300 for value in use["ci95_individual"]],
            },
            "cost_vnd_per_household_2016": bootstrap_one_sample(ks, f"{name}:cost"),
            "ipw_outcome_m3_per_month": float(rule_contributions(ipw_y, segments, mapping).mean()),
            "ipw_cost_vnd_per_household_2016": float(rule_contributions(ipw_k, segments, mapping).mean()),
        }
    selected_y = rule_contributions(outcome_scores, segments, selected)
    selected_k = rule_contributions(cost_scores, segments, selected)
    comparisons = {}
    for mapping in feasible_uniform:
        name = f"uniform_{mapping[0]}"
        uniform_y = rule_contributions(outcome_scores, segments, mapping)
        uniform_k = rule_contributions(cost_scores, segments, mapping)
        dy = selected_y - uniform_y
        dk = selected_k - uniform_k
        comparisons[name] = {
            "outcome_difference_m3_per_month": bootstrap_one_sample(dy, f"difference:{name}:outcome"),
            "outcome_p_individual_normal": normal_p_for_paired_difference(dy),
            "cost_difference_vnd_per_household": bootstrap_one_sample(dk, f"difference:{name}:cost"),
        }
    if comparisons:
        adjusted = multipletests(
            [c["outcome_p_individual_normal"] for c in comparisons.values()], method="holm"
        )[1]
        for item, p in zip(comparisons.values(), adjusted, strict=True):
            item["outcome_p_holm_feasible_uniforms"] = float(p)
    budget_dev_score = dev_scores["aipw_k"][:, 1]
    budget = bootstrap_one_sample(budget_dev_score, "development:budget_group2")
    gap_to_budget = bootstrap_two_sample(selected_k, budget_dev_score, "base:cost_minus_development_budget")
    primary_name = f"uniform_{best_uniform[0]}"
    primary_comparison = comparisons[primary_name]
    supported = (selected != best_uniform
                 and primary_comparison["outcome_difference_m3_per_month"]["ci95_individual"][0] > 0
                 and gap_to_budget["upper_95_one_sided"] <= 0)

    scenario_specs = {
        "half_m3_to_zero": ("outcome_floor_zero_m3", "subsidy_2016_floor_zero_vnd"),
        "monthly_cap_50_m3": ("outcome_cap50_m3", "subsidy_2016_cap50_vnd"),
        "possible_retroactive_credits": ("outcome_m3", "cost_with_possible_credit"),
    }
    dev_scenarios = development.copy()
    eval_scenarios = evaluation.copy()
    dev_scenarios["cost_with_possible_credit"] = (
        dev_scenarios.subsidy_2016_vnd + dev_scenarios.possible_transition_credit_vnd
    )
    eval_scenarios["cost_with_possible_credit"] = (
        eval_scenarios.subsidy_2016_vnd + eval_scenarios.possible_transition_credit_vnd
    )
    scenarios = {}
    dev_probs = dev_scores["propensities"]
    for name, (y_column, k_column) in scenario_specs.items():
        alt_y_scores = aipw_matrix(arms, eval_scenarios[y_column].to_numpy(), yhat, propensity)
        alt_k_scores = aipw_matrix(arms, eval_scenarios[k_column].to_numpy(), khat, propensity)
        alt_dev_k = aipw_matrix(
            dev_scenarios.arm.to_numpy(), dev_scenarios[k_column].to_numpy(),
            dev_scores["khat"], dev_probs,
        )[:, 1]
        alt_selected_y = rule_contributions(alt_y_scores, segments, selected)
        alt_best_y = rule_contributions(alt_y_scores, segments, best_uniform)
        alt_selected_k = rule_contributions(alt_k_scores, segments, selected)
        scenarios[name] = {
            "outcome_difference_vs_best_uniform_m3": bootstrap_one_sample(
                alt_selected_y - alt_best_y, f"scenario:{name}:outcome"
            ),
            "cost_gap_vs_development_budget_vnd": bootstrap_two_sample(
                alt_selected_k, alt_dev_k, f"scenario:{name}:cost_gap"
            ),
        }

    actual_selected_arms = np.array(selected)[segments]
    segment_counts = {name: int((segments == i).sum())
                      for i, name in enumerate(rule["segments_in_mapping_order"])}
    by_segment_arm = {
        name: {str(arm): int(((segments == i) & (arms == arm)).sum()) for arm in (1, 2, 3)}
        for i, name in enumerate(rule["segments_in_mapping_order"])
    }
    return {
        "source": "https://doi.org/10.5281/zenodo.10965745",
        "frozen_rule_sha256": FROZEN_RULE_SHA256,
        "n_development": len(development),
        "n_evaluation": len(evaluation),
        "selected_mapping": list(selected),
        "best_uniform_feasible_mapping": list(best_uniform),
        "feasible_uniform_mappings_from_development": [list(x) for x in feasible_uniform],
        "segment_threshold_m3": threshold,
        "segment_counts_evaluation": segment_counts,
        "segment_arm_counts_evaluation": by_segment_arm,
        "selected_policy_coverage_any_discount": float(np.isin(actual_selected_arms, [1, 2]).mean()),
        "selected_policy_matched_observed_arm": int((actual_selected_arms == arms).sum()),
        "propensities_evaluation": {str(i + 1): float(p) for i, p in enumerate(propensity)},
        "nuisance_training_prior_mean_m3": nuisance_prior_mean,
        "bootstrap_replicates": BOOTSTRAPS,
        "policies": policies,
        "comparisons_to_feasible_uniforms": comparisons,
        "primary_comparator": primary_name,
        "development_reference_budget_vnd_per_household": budget,
        "selected_cost_minus_development_budget_vnd": gap_to_budget,
        "support_for_personalization_under_predefined_criteria": bool(supported),
        "sensitivity": scenarios,
        "limits": [
            "Three post-assignment exclusions prevent exact full-randomized-sample inference.",
            "Policy deployment at a different treatment mix may change water-sharing spillovers.",
            "Individual 95% bootstrap intervals are not simultaneous; Holm adjusts normal p-values across feasible uniform comparators.",
            "Bootstraps condition on the selected rule and development-trained nuisance models; they do not capture all training or selection uncertainty.",
            "Subsidy and possible credits are analytical scenarios, not observed fiscal settlements.",
            "More piped-water use is not a measured welfare or health benefit.",
            "Gross billing at VND 5,300 per cubic meter is a deterministic rescaling of post-use, not an independently observed financial outcome or net operator profit.",
        ],
    }


def run() -> dict:
    rule = verify_frozen_rule()  # Must precede any read of reserved outcomes.
    development = load_development_households().reset_index(drop=True)
    dev_scores = crossfit_scores(development)
    # The next call is the sole entry point that opens the reserved outcome rows.
    evaluation = load_partition_households("evaluation").reset_index(drop=True)
    result = evaluate_scores(rule, development, evaluation, dev_scores)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    return result


if __name__ == "__main__":
    result = run()
    print(json.dumps({"output": str(OUTPUT),
                      "n_evaluation": result["n_evaluation"],
                      "support_for_personalization": result["support_for_personalization_under_predefined_criteria"]},
                     ensure_ascii=False))
