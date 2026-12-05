"""Check contrast direction, multiplicity labels, and aggregate-only inference."""

import numpy as np
import pandas as pd

from src.effects import fit_contrasts, permutation_p


def test_contrast_directions_and_p_adjustment():
    offsets = np.linspace(-0.5, 0.5, 30)
    frame = pd.DataFrame(
        {"arm": np.repeat([1, 2, 3], 30),
         "outcome_m3": np.concatenate([3 + offsets, 4 + offsets, 5 + offsets])}
    )
    result = fit_contrasts(frame, "outcome_m3")
    contrasts = result["contrasts"]
    assert abs(contrasts["1_minus_2"]["difference_m3_per_month"] + 1) < 1e-10
    assert abs(contrasts["1_minus_3"]["difference_m3_per_month"] + 2) < 1e-10
    assert abs(contrasts["2_minus_3"]["difference_m3_per_month"] + 1) < 1e-10
    assert all(v["p_holm_family_of_three"] >= v["p_individual"] for v in contrasts.values())
    assert sum(v["n"] for v in result["means"].values()) == 90


def test_global_permutation_reproducible():
    frame = pd.DataFrame(
        {"arm": np.repeat([1, 2, 3], 4),
         "outcome_m3": [1, 2, 3, 4, 2, 3, 4, 5, 3, 4, 5, 6]}
    )
    first = permutation_p(frame, "outcome_m3")
    assert first == permutation_p(frame, "outcome_m3")
    assert 0 < first["p_plus_one"] <= 1
