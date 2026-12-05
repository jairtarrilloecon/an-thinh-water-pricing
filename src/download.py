"""Download the public, non-identifying replication files from Zenodo.

The end-2016 household roster contains names and is deliberately excluded.
"""

from __future__ import annotations

import hashlib
import json
import urllib.request
from pathlib import Path

RECORD = "10965745"
API = f"https://zenodo.org/api/records/{RECORD}"
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
FILES = {
    "Usage_July15_May18.dta",
    "Usage_Sep2012_Jul2015.dta",
    "admin2016.dta",
    "README.pdf",
    "MAIN.do",
    "process.do",
    "Table1.do",
    "Table2.do",
}


def md5(path: Path) -> str:
    digest = hashlib.md5()  # Zenodo's published file checksum uses MD5.
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(API, timeout=60) as response:
        record = json.load(response)
    listed = {item["key"]: item for item in record["files"]}
    if missing := FILES - listed.keys():
        raise RuntimeError(f"Files absent from Zenodo record: {sorted(missing)}")
    for name in sorted(FILES):
        item = listed[name]
        expected = item["checksum"].removeprefix("md5:")
        target = RAW / name
        if not target.exists() or md5(target) != expected:
            temporary = target.with_suffix(target.suffix + ".download")
            urllib.request.urlretrieve(item["links"]["self"], temporary)
            if md5(temporary) != expected:
                temporary.unlink()
                raise ValueError(f"Checksum mismatch: {name}")
            temporary.replace(target)
        print(f"{name}: {target.stat().st_size} bytes, md5:{expected}")


if __name__ == "__main__":
    main()
