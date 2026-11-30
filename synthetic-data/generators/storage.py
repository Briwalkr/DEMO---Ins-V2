"""Local generated-output inventory, checksums, and scoped replacement."""

import csv
import hashlib
import json
from pathlib import Path
from population import population_summary


DATASET_KIND = "zava-insurance-synthetic-v1"


def write_dataset(output: Path, tables: dict[str, list[dict]], config: dict,
                  version: str, *, replace: bool = False) -> None:
    output = output.resolve()
    marker = output / "manifest.json"
    if output.exists() and any(output.iterdir()):
        if not replace:
            raise ValueError("Output is not empty. Use --replace for an owned generated dataset.")
        if not marker.is_file():
            raise ValueError("Refusing replacement: no generated dataset manifest.")
        previous = json.loads(marker.read_text())
        if previous.get("dataset_kind") != DATASET_KIND or set(previous["tables"]) != set(tables):
            raise ValueError("Refusing replacement: unrecognized dataset or changed file inventory.")
        actual = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}
        if actual != set(tables) | {"manifest.json"}:
            raise ValueError("Refusing replacement: unexpected or missing files in output.")
    for name in tables:
        path = output / Path(name)
        if Path(name).is_absolute() or ".." in Path(name).parts or not path.resolve().is_relative_to(output):
            raise ValueError(f"Unsafe output table path: {name}")
    output.mkdir(parents=True, exist_ok=True)
    # A missing manifest marks an incomplete write; never leave an old success marker.
    marker.unlink(missing_ok=True)
    inventory = {}
    for name, rows in sorted(tables.items()):
        path = output / Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as stream:
            if name.endswith(".csv"):
                if not rows:
                    raise ValueError(f"CSV projection has no schema rows: {name}")
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            else:
                for row in rows:
                    stream.write(json.dumps(row, sort_keys=True, ensure_ascii=True) + "\n")
        inventory[name] = {
            "rows": len(rows), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    marker.write_text(json.dumps({
        "dataset_kind": DATASET_KIND, "generator_version": version, "config": config,
        "population_summary": population_summary(tables, config),
        "input_sha256": {
            **{f"generators/{p.name}": hashlib.sha256(p.read_bytes()).hexdigest()
               for p in sorted(Path(__file__).parent.glob("*.py"))},
            "configuration/hierarchy.json": hashlib.sha256(
                (Path(__file__).resolve().parents[1] / "configuration" / "hierarchy.json").read_bytes()
            ).hexdigest(),
            **{f"configuration/names/{p.name}": hashlib.sha256(p.read_bytes()).hexdigest()
               for p in sorted((Path(__file__).resolve().parents[1] / "configuration" / "names").glob("*.json"))},
        },
        "tables": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
