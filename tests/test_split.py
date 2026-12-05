"""Guard the independent evaluation split against order and data leakage."""

import pandas as pd
import pytest

from src.split import assign_households


def test_split_is_order_invariant_and_disjoint():
    ids = pd.DataFrame(
        [(f"H{int(arm)}-{i:03}", arm) for arm in (1.0, 2.0, 3.0) for i in range(10)],
        columns=["hhcode", "group"],
    )
    ids = pd.concat([ids, ids.iloc[:4], pd.DataFrame([("excluded", float("nan"))], columns=ids.columns)])
    first = assign_households(ids)
    shuffled = assign_households(ids.sample(frac=1, random_state=71))
    pd.testing.assert_frame_equal(first, shuffled)
    assert len(first) == 30
    assert first.hhcode.is_unique
    assert first.groupby(["arm", "partition"]).size().to_dict() == {
        (arm, "development"): 7 for arm in (1, 2, 3)
    } | {(arm, "evaluation"): 3 for arm in (1, 2, 3)}


def test_split_refuses_outcome_columns_and_inconsistent_arms():
    ids = pd.DataFrame({"hhcode": ["A", "B"], "group": [1, 2]})
    with pytest.raises(ValueError, match="Only hhcode and group"):
        assign_households(ids.assign(C=[4.0, 9.0]))
    with pytest.raises(ValueError, match="multiple arms"):
        assign_households(pd.concat([ids, pd.DataFrame({"hhcode": ["A"], "group": [2]})]))
