"""Select a small budget-constrained policy on development households only.

The reserved evaluation outcomes are never loaded here. Running this file writes
the policy mapping and nuisance specification to outputs/rule_frozen.json.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from src.effects import load_development_households

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "docs" / "04_protocolo_regla.md"
OUTPUT = ROOT / "outputs" / "rule_frozen.json"
FOLD_SEED = "2026-12-05-policy-folds-v1"
FOLDS = 5
SEGMENTS = ("low_prior_use", "high_prior_use", "no_comparable_history")
ARMS = (1, 2, 3)
UCB_Z = float(norm.ppf(0.95))


def make_segments(frame: pd.DataFrame, threshold: float) -> np.ndarray:
    comparable = frame.has_comparable_history.to_numpy(dtype=bool)
    prior = frame.pre_mean_m3.to_numpy(dtype=float)
    return np.where(~comparable, 2, np.where(prior <= threshold, 0, 1)).astype(int)


def fold_ids(frame: pd.DataFrame) -> np.ndarray:
    """Five arm-stratified folds determined without outcomes or costs."""
    fold = np.full(len(frame), -1, dtype=int)
    for arm in ARMS:
        positions = np.flatnonzero(frame.arm.to_numpy() == arm)
        positions = sorted(
            positions,
            key=lambda i: hashlib.sha256(f"{FOLD_SEED}:{frame.hhcode.iloc[i]}".encode()).hexdigest(),
        )
        fold[positions] = np.arange(len(positions)) % FOLDS
    if np.any(fold < 0):
        raise AssertionError("A household has no fold")
    return fold


def design_matrix(frame: pd.DataFrame, train_prior_mean: float) -> np.ndarray:
    comparable = frame.has_comparable_history.to_numpy(dtype=bool)
    prior = frame.pre_mean_m3.to_numpy(dtype=float)
    centered = np.where(comparable, prior - train_prior_mean, 0.0)
    return np.column_stack((np.ones(len(frame)), centered, (~comparable).astype(float)))


def fit_nuisance(train: pd.DataFrame, target: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, float]:
    """OLS within each observed arm, predicting Y and analytical K for target X."""
    observed_prior = train.loc[train.has_comparable_history, "pre_mean_m3"]
    if observed_prior.empty:
        raise AssertionError("No comparable pretreatment history in training")
    prior_mean = float(observed_prior.mean())
    x_train = design_matrix(train, prior_mean)
    x_target = design_matrix(target, prior_mean)
    yhat = np.zeros((len(target), 3))
    khat = np.zeros((len(target), 3))
    for arm in ARMS:
        take = train.arm.to_numpy() == arm
        if take.sum() <= x_train.shape[1]:
            raise AssertionError("Insufficient households per randomized arm")
        y_coef = np.linalg.lstsq(x_train[take], train.outcome_m3.to_numpy()[take], rcond=None)[0]
        yhat[:, arm - 1] = x_target @ y_coef
        if arm != 3:
            k_coef = np.linalg.lstsq(x_train[take], train.subsidy_2016_vnd.to_numpy()[take], rcond=None)[0]
            khat[:, arm - 1] = x_target @ k_coef
    return yhat, khat, prior_mean


def crossfit_scores(frame: pd.DataFrame) -> dict[str, np.ndarray]:
    frame = frame.reset_index(drop=True)
    folds = fold_ids(frame)
    yhat = np.zeros((len(frame), 3))
    khat = np.zeros((len(frame), 3))
    for fold in range(FOLDS):
        held = folds == fold
        yhat[held], khat[held], _ = fit_nuisance(frame.loc[~held], frame.loc[held])
    arms = frame.arm.to_numpy(dtype=int) - 1
    probs = np.bincount(arms, minlength=3) / len(frame)
    if (probs == 0).any():
        raise AssertionError("A randomized arm has no observations")
    rows = np.arange(len(frame))
    y = frame.outcome_m3.to_numpy(dtype=float)
    k = frame.subsidy_2016_vnd.to_numpy(dtype=float)
    aipw_y = yhat.copy()
    aipw_k = khat.copy()
    ipw_y = np.zeros_like(yhat)
    ipw_k = np.zeros_like(khat)
    aipw_y[rows, arms] += (y - yhat[rows, arms]) / probs[arms]
    aipw_k[rows, arms] += (k - khat[rows, arms]) / probs[arms]
    ipw_y[rows, arms] = y / probs[arms]
    ipw_k[rows, arms] = k / probs[arms]
    return {"aipw_y": aipw_y, "aipw_k": aipw_k, "ipw_y": ipw_y,
            "ipw_k": ipw_k, "propensities": probs, "folds": folds,
            "yhat": yhat, "khat": khat}


def rule_contributions(scores: np.ndarray, segments: np.ndarray, mapping: tuple[int, int, int]) -> np.ndarray:
    assigned = np.array(mapping, dtype=int)[segments] - 1
    return scores[np.arange(len(scores)), assigned]


def upper_cost_difference(cost_policy: np.ndarray, cost_reference: np.ndarray, factor: float = 1.0) -> tuple[float, float]:
    difference = cost_policy - factor * cost_reference
    mean = float(difference.mean())
    upper = mean + UCB_Z * float(difference.std(ddof=1) / np.sqrt(len(difference)))
    return mean, upper


def select_policy(frame: pd.DataFrame, scores: dict[str, np.ndarray], segments: np.ndarray,
                  budget_factor: float = 1.0) -> dict:
    uniform2_cost = scores["aipw_k"][:, 1]
    candidates = []
    for mapping in itertools.product(ARMS, repeat=3):
        value_score = rule_contributions(scores["aipw_y"], segments, mapping)
        cost_score = rule_contributions(scores["aipw_k"], segments, mapping)
        ipw_value = rule_contributions(scores["ipw_y"], segments, mapping)
        ipw_cost = rule_contributions(scores["ipw_k"], segments, mapping)
        gap, upper = upper_cost_difference(cost_score, uniform2_cost, budget_factor)
        candidates.append({
            "mapping": list(mapping),
            "uniform": len(set(mapping)) == 1,
            "value_m3": float(value_score.mean()),
            "cost_vnd": float(cost_score.mean()),
            "cost_gap_vs_budget_vnd": gap,
            "cost_gap_upper_95_one_sided_vnd": upper,
            "eligible": bool(upper <= 1e-8),
            "ipw_value_m3": float(ipw_value.mean()),
            "ipw_cost_vnd": float(ipw_cost.mean()),
        })
    feasible = [c for c in candidates if c["eligible"]]
    feasible_uniform = [c for c in feasible if c["uniform"]]
    feasible_personalized = [c for c in feasible if not c["uniform"]]
    if not feasible_uniform:
        raise AssertionError("No feasible uniform policy, including group 2")
    rank = lambda c: (-round(c["value_m3"], 6), c["cost_vnd"], c["mapping"])
    best_uniform = sorted(feasible_uniform, key=rank)[0]
    selected = sorted(feasible_personalized, key=rank)[0] if feasible_personalized else best_uniform
    return {
        "budget_factor": budget_factor,
        "reference_budget_vnd_per_household": float(uniform2_cost.mean()) * budget_factor,
        "n_candidates": len(candidates),
        "n_eligible": len(feasible),
        "n_personalized_eligible": len(feasible_personalized),
        "best_uniform_mapping": best_uniform["mapping"],
        "selected_mapping": selected["mapping"],
        "personalized_selected": not selected["uniform"],
        "candidates": candidates,
    }


def run() -> dict:
    frame = load_development_households().reset_index(drop=True)
    threshold = float(frame.loc[frame.has_comparable_history, "pre_mean_m3"].median())
    segments = make_segments(frame, threshold)
    scores = crossfit_scores(frame)
    primary = select_policy(frame, scores, segments)
    scenarios = {str(factor): select_policy(frame, scores, segments, factor)
                 for factor in (0.75, 1.25)}
    # The published artifact contains aggregates and mappings, never household IDs.
    result = {
        "status": "frozen_before_evaluation",
        "split_manifest_sha256": json.loads((ROOT / "outputs" / "split_summary.json").read_text())["canonical_manifest_sha256"],
        "protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),
        "n_development": len(frame),
        "n_evaluation_reserved": 446,
        "segments_in_mapping_order": list(SEGMENTS),
        "prior_use_median_threshold_m3": threshold,
        "segment_counts_development": {SEGMENTS[i]: int((segments == i).sum()) for i in range(3)},
        "folds": FOLDS,
        "fold_seed": FOLD_SEED,
        "propensities_development": {str(arm): float(scores["propensities"][arm - 1]) for arm in ARMS},
        "primary": primary,
        "budget_scenarios_development_only": {
            factor: {key: value for key, value in summary.items() if key != "candidates"}
            for factor, summary in scenarios.items()
        },
    }
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    return result


if __name__ == "__main__":
    result = run()
    print(json.dumps({"status": result["status"],
                      "selected_mapping": result["primary"]["selected_mapping"],
                      "best_uniform_mapping": result["primary"]["best_uniform_mapping"],
                      "n_evaluation_reserved": result["n_evaluation_reserved"]}, ensure_ascii=False))
