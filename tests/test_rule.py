"""Guard policy mapping, budget uncertainty, and heldout-independent folds."""

import numpy as np
import pandas as pd

from src.learn_rule import fold_ids, rule_contributions, select_policy, upper_cost_difference


def test_mapping_and_budget_gap_are_paired():
    scores = np.array([[1., 2., 3.], [4., 5., 6.], [7., 8., 9.]])
    segments = np.array([0, 1, 2])
    np.testing.assert_array_equal(rule_contributions(scores, segments, (3, 1, 2)), [3., 4., 8.])
    reference = np.array([10., 20., 30.])
    gap, upper = upper_cost_difference(reference, reference)
    assert gap == 0 and upper == 0


def test_policy_candidates_include_all_uniforms_and_are_deterministic():
    n = 90
    arms = np.tile([1, 2, 3], 30)
    frame = pd.DataFrame({"arm": arms})
    segments = np.repeat([0, 1, 2], 30)
    y = np.tile([7., 8., 7.5], (n, 1))
    k = np.tile([300., 100., 0.], (n, 1))
    scores = {"aipw_y": y, "aipw_k": k, "ipw_y": y, "ipw_k": k}
    result = select_policy(frame, scores, segments)
    assert result["n_candidates"] == 27
    assert result["best_uniform_mapping"] == [2, 2, 2]
    assert next(c for c in result["candidates"] if c["mapping"] == [1, 1, 1])["eligible"] is False
    assert next(c for c in result["candidates"] if c["mapping"] == [3, 3, 3])["eligible"] is True
    assert result == select_policy(frame, scores, segments)


def test_folds_ignore_outcomes_and_preserve_each_arm():
    frame = pd.DataFrame({"hhcode": [f"H{a}-{i}" for a in (1, 2, 3) for i in range(20)],
                          "arm": np.repeat([1, 2, 3], 20)})
    first = fold_ids(frame)
    assert np.array_equal(first, fold_ids(frame.assign(outcome_m3=np.arange(60))))
    for arm in (1, 2, 3):
        counts = np.bincount(first[frame.arm.eq(arm)], minlength=5)
        assert counts.tolist() == [4, 4, 4, 4, 4]
