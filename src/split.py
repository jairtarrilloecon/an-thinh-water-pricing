"""Freeze a household-level holdout using identifiers and randomized arms only.

This module never reads consumption, prices, survey answers, or outcomes.
The local row-level manifest is gitignored; only aggregate metadata is published.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "raw" / "Usage_July15_May18.dta"
MANIFEST = ROOT / "data" / "derived" / "assignment_split.csv"
SUMMARY = ROOT / "outputs" / "split_summary.json"
SEED = "2026-12-05-an-thinh-v1"
DEV_SHARE = 0.70


def assign_households(identifiers: pd.DataFrame) -> pd.DataFrame:
    """Assign unique IDs within each arm without consulting any other column."""
    if set(identifiers.columns) != {"hhcode", "group"}:
        raise ValueError("Only hhcode and group may enter the split")
    if identifiers.hhcode.isna().any():
        raise ValueError("Household identifier is missing")
    assignments = identifiers.loc[identifiers.group.notna()].drop_duplicates().copy()
    if assignments.groupby("hhcode").group.nunique().ne(1).any():
        raise ValueError("Household appears in multiple arms")
    if not assignments.group.isin([1, 2, 3]).all():
        raise ValueError("Unknown randomized arm")
    assignments["arm"] = assignments.group.astype(int)
    assignments = assignments[["hhcode", "arm"]]
    assignments["score"] = assignments.hhcode.map(
        lambda code: hashlib.sha256(f"{SEED}:{code}".encode()).hexdigest()
    )
    assignments = assignments.sort_values(["arm", "score", "hhcode"]).copy()
    assignments["rank"] = assignments.groupby("arm").cumcount()
    arm_sizes = assignments.groupby("arm").hhcode.size()
    dev_sizes = {arm: round(DEV_SHARE * int(size)) for arm, size in arm_sizes.items()}
    assignments["partition"] = assignments.apply(
        lambda row: "development" if row["rank"] < dev_sizes[row["arm"]] else "evaluation",
        axis=1,
    )
    result = assignments[["hhcode", "arm", "partition"]].sort_values("hhcode").reset_index(drop=True)
    if result.hhcode.duplicated().any():
        raise AssertionError("Split is not one row per household")
    return result


def freeze_split() -> dict:
    # Read *only* identity and assignment columns from the source file.
    identifiers = pd.read_stata(SOURCE, convert_categoricals=False, columns=["hhcode", "group"])
    split = assign_households(identifiers)
    if len(split) != 1485:
        raise AssertionError(f"Unexpected analytic sample: {len(split)}")
    counts = pd.crosstab(split.arm, split.partition)
    canonical = "\n".join(
        f"{row.hhcode},{row.arm},{row.partition}" for row in split.itertuples(index=False)
    ) + "\n"
    digest = hashlib.sha256(canonical.encode()).hexdigest()
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    split.to_csv(MANIFEST, index=False)
    summary = {
        "source": "https://doi.org/10.5281/zenodo.10965745",
        "algorithm": "SHA-256(seed:hhcode), sorted within arm; first round(70%*n) to development",
        "seed": SEED,
        "development_share_target": DEV_SHARE,
        "households": len(split),
        "counts_by_arm": {
            str(arm): {
                "development": int(counts.loc[arm, "development"]),
                "evaluation": int(counts.loc[arm, "evaluation"]),
            }
            for arm in [1, 2, 3]
        },
        "canonical_manifest_sha256": digest,
        "manifest_file": "data/derived/assignment_split.csv (gitignored)",
        "blinding": "Only hhcode and group read; no consumption or outcome columns read",
    }
    SUMMARY.parent.mkdir(exist_ok=True)
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(freeze_split(), indent=2, ensure_ascii=False))
