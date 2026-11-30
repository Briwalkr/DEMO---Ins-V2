"""Seeded synthetic display names; nickname families are not identity rules."""

from bisect import bisect_right
import hashlib
from itertools import accumulate
import json
from pathlib import Path

from build_name_catalog import EXCLUDED, NAME_COUNT, NAME_PATTERN


NAME_ROOT = Path(__file__).resolve().parents[1] / "configuration" / "names"


class NameCatalog:
    def __init__(self, directory: Path = NAME_ROOT):
        manifest = json.loads((directory / "catalog.json").read_text(encoding="utf-8"))
        if manifest["schema_version"] != 1:
            raise ValueError("Unsupported name catalog version")
        self.pools = {}
        for filename in ("first_names.json", "last_names.json"):
            path = directory / filename
            metadata = manifest["files"][filename]
            if hashlib.sha256(path.read_bytes()).hexdigest() != metadata["sha256"]:
                raise ValueError(f"Name dictionary checksum mismatch: {filename}")
            rows = json.loads(path.read_text(encoding="utf-8"))
            if len(rows) != NAME_COUNT or metadata["entries"] != NAME_COUNT:
                raise ValueError(f"{filename} must contain exactly {NAME_COUNT} names")
            for row in rows:
                if (set(row) != {"name", "weight"} or not isinstance(row["name"], str)
                        or not NAME_PATTERN.fullmatch(row["name"])
                        or row["name"].casefold() in EXCLUDED
                        or type(row["weight"]) is not int or row["weight"] <= 0):
                    raise ValueError(f"Invalid name/weight in {filename}")
            names = tuple(row["name"] for row in rows)
            if len({name.casefold() for name in names}) != NAME_COUNT:
                raise ValueError(f"Duplicate names in {filename}")
            self.pools[filename] = (names, tuple(accumulate(row["weight"] for row in rows)))
        self.families = json.loads((directory / "nickname_families.json").read_text(encoding="utf-8"))
        first_names = set(self.pools["first_names.json"][0])
        for formal, aliases in self.families.items():
            if (formal not in first_names or not isinstance(aliases, list) or len(aliases) < 2
                    or not all(isinstance(alias, str) and NAME_PATTERN.fullmatch(alias) for alias in aliases)):
                raise ValueError(f"Invalid nickname family: {formal}")
            if len({formal.casefold(), *(alias.casefold() for alias in aliases)}) != len(aliases) + 1:
                raise ValueError(f"Duplicate nickname in family: {formal}")
        if not {"Robert", "William"} <= self.families.keys():
            raise ValueError("Robert and William nickname fixtures are required")

    @staticmethod
    def token(seed: int, sequence: int, field: str) -> int:
        value = f"zava-names-v1:{seed}:{sequence}:{field}".encode("utf-8")
        return int.from_bytes(hashlib.sha256(value).digest(), "big")

    def pick(self, filename: str, seed: int, sequence: int) -> str:
        names, cumulative = self.pools[filename]
        position = self.token(seed, sequence, filename) % cumulative[-1]
        return names[bisect_right(cumulative, position)]

    def aliases(self, seed: int, sequence: int) -> dict[str, str]:
        if type(seed) is not int or type(sequence) is not int or sequence < 1:
            raise ValueError("Name seed must be an integer and sequence must be a positive integer")
        if sequence == 1:
            return {"MKT_CRM": "John D. Rockefeller", "PL_PAS": "John Rockefeller",
                    "CL_PAS": "J. D. Rockefeller"}
        surname = self.pick("last_names.json", seed, sequence)
        if sequence in (2, 3):
            # Oversample two familiar families so even the six-case review shows nicknames.
            first = ("Robert", "William")[(sequence - 2 + self.token(seed, 0, "fixtures")) % 2]
        else:
            first = self.pick("first_names.json", seed, sequence)
        variants = self.families.get(first)
        if variants:
            if sequence in (2, 3):
                variants = variants[:2]
            offset = self.token(seed, sequence, "aliases") % len(variants)
            personal, commercial = variants[offset], variants[(offset + 1) % len(variants)]
        else:
            personal, commercial = first, first[0] + "."
        return {"MKT_CRM": f"{first} {surname}", "PL_PAS": f"{personal} {surname}",
                "CL_PAS": f"{commercial} {surname}"}
