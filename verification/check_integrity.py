"""Verify the exact bytes of frozen research artifacts; no numerical tolerance."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "verification" / "frozen_artifacts.sha256"
EXPECTED = {
    "docs/02_protocolo_efectos.md",
    "docs/04_protocolo_regla.md",
    "outputs/audit_summary.json",
    "outputs/effects_development.json",
    "outputs/evaluation_results.json",
    "outputs/rule_frozen.json",
    "outputs/split_summary.json",
    "outputs/evaluation_chart_data.csv",
}


def main() -> None:
    entries: dict[str, str] = {}
    for line in MANIFEST.read_text(encoding="ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  ([^\s]+)", line)
        if not match:
            raise ValueError(f"Invalid manifest line: {line!r}")
        digest, name = match.groups()
        if name in entries:
            raise ValueError(f"Duplicate manifest entry: {name}")
        entries[name] = digest
    if set(entries) != EXPECTED:
        raise AssertionError(
            f"Manifest coverage differs: missing={EXPECTED - set(entries)}, "
            f"unexpected={set(entries) - EXPECTED}"
        )
    for name, expected in entries.items():
        path = ROOT / name
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise AssertionError(f"SHA-256 mismatch: {name}")
    print(f"PASS: {len(entries)} frozen files match their exact SHA-256 hashes")


if __name__ == "__main__":
    main()
