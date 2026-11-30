"""Rebuild pinned aggregate name dictionaries from downloaded public source files."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
NAME_COUNT = 10_000
NAME_PATTERN = re.compile(r"[A-Za-z]+(?:[-' ][A-Za-z]+)*")
EXCLUDED = {
    "all other names", "baby", "babyboy", "babygirl", "boy", "female", "girl",
    "infant", "male", "no name", "noname", "notnamed", "unknown", "unnamed",
}
SOURCES = {
    "first_names.json": {
        "publisher": "US Social Security Administration",
        "period": "1980 births; combined published sex categories",
        "official_url": "https://www.ssa.gov/oact/babynames/names.zip",
        "catalog_url": "https://catalog.data.gov/dataset/baby-names-from-social-security-card-applications-national-data",
        "retrieved_from": "https://raw.githubusercontent.com/wesm/pydata-book/a892791ce5a3831134cfa2989033ecbb9289f1ea/datasets/babynames/yob1980.txt",
        "source_sha256": "8c310a0d9f98addb28760a73465e87e90f06a3c0207de8e0da25b37c0519fe9d",
    },
    "last_names.json": {
        "publisher": "US Census Bureau",
        "period": "2010 Census surnames",
        "official_url": "https://www2.census.gov/topics/genealogy/2010surnames/names.zip",
        "catalog_url": "https://catalog.data.gov/dataset/2010-decennial-census-of-population-and-housing-surnames",
        "retrieved_from": "https://raw.githubusercontent.com/jacobkap/predictrace/dc04ef8d430c13ca777be824fb8fc4c8de48312f/data-raw/Names_2010Census.csv",
        "source_sha256": "b78ee2fc84f67f47bfc2e2895f482ffbfcfedb7d87f265bce04d05642d558fa0",
    },
}


def catalog_rows(path: Path, filename: str) -> list[dict]:
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCES[filename]["source_sha256"]:
        raise ValueError(f"Unrecognized source checksum for {filename}")
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        if filename == "first_names.json":
            pairs = ((name, int(count)) for name, _sex, count in csv.reader(stream))
        else:
            pairs = ((row["name"].title(), int(row["count"])) for row in csv.DictReader(stream))
        for name, count in pairs:
            if NAME_PATTERN.fullmatch(name) and name.casefold() not in EXCLUDED:
                counts[name] += count
    selected = sorted(counts, key=lambda name: (-counts[name], name))[:NAME_COUNT]
    if len(selected) != NAME_COUNT or len({name.casefold() for name in selected}) != NAME_COUNT:
        raise ValueError(f"Need {NAME_COUNT} distinct names in {filename}")
    return [{"name": name, "weight": counts[name]} for name in selected]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first-input", type=Path, required=True, help="Pinned SSA yob1980.txt")
    parser.add_argument("--last-input", type=Path, required=True, help="Pinned Names_2010Census.csv")
    args = parser.parse_args()
    rows = {
        "first_names.json": catalog_rows(args.first_input, "first_names.json"),
        "last_names.json": catalog_rows(args.last_input, "last_names.json"),
    }
    output = ROOT / "configuration" / "names"
    output.mkdir(parents=True, exist_ok=True)
    inventory = {}
    for filename, names in rows.items():
        payload = "[\n" + ",\n".join("  " + json.dumps(row) for row in names) + "\n]\n"
        data = payload.encode("utf-8")
        (output / filename).write_bytes(data)
        inventory[filename] = {
            **SOURCES[filename], "entries": len(names), "sha256": hashlib.sha256(data).hexdigest(),
        }
    (output / "catalog.json").write_bytes((json.dumps({
        "schema_version": 1,
        "selection": "Top 10000 by aggregate count, alphabetical tie-break; exclude placeholders",
        "rights": "US federal government aggregate statistics; public domain, not individual records",
        "files": inventory,
    }, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    print("Built 10,000 first names and 10,000 surnames from pinned aggregate sources.")


if __name__ == "__main__":
    main()
