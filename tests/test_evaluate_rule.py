"""Synthetic checks that never access the reserved households."""

import numpy as np
import pytest

from src.evaluate_rule import (
    aipw_matrix,
    bootstrap_one_sample,
    bootstrap_two_sample,
    verify_frozen_rule,
)


def test_frozen_artifact_matches_protocol_and_split():
    rule = verify_frozen_rule()
    assert rule["primary"]["selected_mapping"] == [2, 3, 2]
    assert rule["primary"]["best_uniform_mapping"] == [2, 2, 2]
    assert rule["n_evaluation_reserved"] == 446


def test_aipw_scores_use_only_observed_arm_residual():
    predictions = np.array([[1., 2., 3.], [4., 5., 6.], [7., 8., 9.]])
    actual = np.array([10., 20., 30.])
    got = aipw_matrix(np.array([1, 2, 3]), actual, predictions, np.repeat(1 / 3, 3))
    expected = np.array([[28., 2., 3.], [4., 50., 6.], [7., 8., 72.]])
    np.testing.assert_array_equal(got, expected)
    with pytest.raises(ValueError):
        aipw_matrix(np.array([1, 0, 3]), actual, predictions, np.repeat(1 / 3, 3))


def test_household_bootstraps_are_reproducible_and_joint_cost_gap_is_signed():
    scores = np.arange(10, dtype=float)
    assert bootstrap_one_sample(scores, "fixed") == bootstrap_one_sample(scores, "fixed")
    gap = bootstrap_two_sample(scores, scores + 100, "paired-partitions")
    assert np.isclose(gap["estimate"], -100)
    assert gap["ci95_individual"][1] < 0
