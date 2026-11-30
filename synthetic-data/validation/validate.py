"""Validate local output integrity, cross-domain keys, and scenario controls."""

import argparse
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generators"))

from evidence import retention_evidence
from generate import validate_config
from storage import DATASET_KIND
from population import LOCAL_POLICY_LIMIT, PERILS, local_policy_plan, population_summary


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def unique(rows: list[dict], *keys: str) -> set[tuple]:
    values = [tuple(row[k] for k in keys) for row in rows]
    require(len(values) == len(set(values)) and all(all(v is not None and v != "" for v in key) for key in values),
            f"Missing or duplicate keys: {keys}")
    return set(values)


def validate_tables(tables: dict[str, list[dict]], config: dict) -> dict:
    validate_config(config)
    master = tables["enterprise-reference/master_customer.jsonl"]
    party_ids = {row["enterprise_party_id"] for row in master}
    unique(master, "enterprise_party_id")
    unique(master, "customer_key")
    crosswalk = tables["enterprise-reference/customer_crosswalk.jsonl"]
    unique(crosswalk, "source_system", "source_customer_id")
    source_keys = {
        (r["source_system"], r["source_customer_id"])
        for name in ("marketing", "personal-lines", "commercial-lines")
        for r in tables[f"sources/{name}/customers.jsonl"]
    }
    mapping = {(r["source_system"], r["source_customer_id"]): r["enterprise_party_id"] for r in crosswalk}
    require(set(mapping) <= source_keys and all(v in party_ids for v in mapping.values()),
            "Crosswalk contains an orphan source or enterprise party")
    exceptions = tables["enterprise-reference/identity_exceptions.jsonl"]
    exception_keys = {(r["source_system"], r["source_customer_id"]) for r in exceptions}
    require(set(mapping).isdisjoint(exception_keys) and set(mapping) | exception_keys == source_keys,
            "Every source key must be mapped or explicitly quarantined, never both")
    require(len(exceptions) == (7 if config["include_identity_exceptions"] else 0),
            "Unexpected identity exception count")
    for group in tables["ground-truth/identity_groups.jsonl"]:
        members = [(r["source_system"], r["source_customer_id"]) for r in group["members"]]
        require(all(key in mapping for key in members) and len({mapping[key] for key in members}) == 1,
                f"Expected source aliases did not consolidate: {group['group']}")
    flagship = mapping["PL_PAS", "PL_PAS-P00000001"]
    require(mapping["MKT_CRM", "MKT_CRM-NAME-CONTROL"] != flagship,
            "Similar-name negative control was incorrectly merged")
    require(len(party_ids) == 2 * config["households"] + 1, "Unexpected master population")

    hierarchy = {}
    for name in ("departments", "segments", "products", "subproducts"):
        rows = tables[f"enterprise-reference/{name}.jsonl"]
        unique(rows, "id")
        hierarchy[name] = {r["id"] for r in rows}
    require(all(r["department_id"] in hierarchy["departments"] for r in tables["enterprise-reference/segments.jsonl"]),
            "Orphan segment")
    require(all(r["segment_id"] in hierarchy["segments"] for r in tables["enterprise-reference/products.jsonl"]),
            "Orphan product")
    require(all(r["product_id"] in hierarchy["products"] for r in tables["enterprise-reference/subproducts.jsonl"]),
            "Orphan subproduct")
    policies = tables["enterprise-reference/policies.jsonl"]
    require(len(policies) <= LOCAL_POLICY_LIMIT, "Large generation is Fabric-only; local policy cap is 100")
    plan = local_policy_plan(config)
    require({p["policy_number"] for p in policies} == {
        f"ZAV-{lob}-{i:08d}" for i, lob in plan
    }, "Issued policy set does not match the configured ownership/fixture plan")
    unique(policies, "policy_number")
    unique(policies, "policy_key")
    by_number = {r["policy_number"]: r for r in policies}
    for policy in policies:
        require(policy["cohort"] == ("scenario" if int(policy["policy_number"][-8:]) <= 6 else "background"),
                "Policy fixture/background cohort is inconsistent")
        require(policy["enterprise_party_id"] == mapping[policy["source_system"], policy["source_customer_id"]],
                "Policy insured does not agree with the source crosswalk")
        require(policy["product_id"] in hierarchy["products"], "Unknown policy product")
        require(policy["effective_date"] < policy["expiration_date"], "Invalid policy interval")
    claims = tables["claims/claims.jsonl"]
    require(sum(c["cohort"] == "scenario" for c in claims) == 6, "Required scenario claim cohort changed")
    unique(claims, "claim_number")
    by_claim = {r["claim_number"]: r for r in claims}
    for claim in claims:
        policy = by_number[claim["policy_number"]]
        require(policy["effective_date"] <= claim["loss_date"] < policy["expiration_date"]
                and claim["loss_date"] <= claim["report_date"] <= config["as_of_date"],
                "Claim outside policy or report before loss")
        require(claim["peril_code"] in PERILS, "Unknown claim peril")
        require(claim["cohort"] == policy["cohort"], "Claim/policy cohort mismatch")
    transactions = tables["claims/transactions.jsonl"]
    unique(transactions, "transaction_id")
    for txn in transactions:
        claim = by_claim[txn["claim_number"]]
        require(txn["policy_number"] == claim["policy_number"]
                and claim["report_date"] <= txn["transaction_date"] <= config["as_of_date"],
                "Transaction has inconsistent claim/policy/date")
    buildings = tables["commercial-lines/buildings.jsonl"]
    unique(buildings, "building_id")
    require(sum(r["building_value_usd"] for r in buildings) == 15_000_000_000,
            "Flagship distinct building value must be exactly USD 15 billion")
    require(all(by_number[r["policy_number"]]["enterprise_party_id"] == r["organization_party_id"]
                for r in buildings), "Building ownership and insured disagree")

    evidence = tables["enterprise-analytics/retention_evidence.jsonl"]
    require(evidence == retention_evidence(tables, config["as_of_date"]), "Stale retention evidence")
    unique(evidence, "renewal_id", "evidence_version")
    observed = {r["renewal_id"] for r in evidence if r["renewal_outcome"] == "nonrenewed"}
    expected = {r["renewal_id"] for r in tables["ground-truth/scenario_expectations.jsonl"]
                if r["eligible_changed_rule_churn"]}
    require(observed == expected, "Changed-rule churn evidence violates scenario negative controls")
    require(any(r["renewal_outcome"] == "renewed" for r in evidence),
            "Missing complained-but-renewed control")

    canonical_txns = {r["transaction_id"]: r for r in transactions}
    raw_txns = tables["adapters/actuarial/claims_transactions.csv"]
    unique(raw_txns, "TransactionID")
    void_rows = [r for r in raw_txns if r["TransactionType"] == "VOID"]
    require(len(void_rows) == 1, "Missing or unexpected raw VOID cleanup control")
    raw_txns = [r for r in raw_txns if r["TransactionType"] != "VOID"]
    require(len(raw_txns) == len(transactions), "Actuarial projection lost transactions")
    for raw in raw_txns:
        txn = canonical_txns[raw["TransactionID"]]
        text = raw["Amount"].replace("$", "").replace(",", "")
        amount = -Decimal(text[1:-1]) if text.startswith("(") else Decimal(text)
        require(amount * 100 == txn["amount_cents"] and raw["PolicyNumber"] == txn["policy_number"]
                and raw["ClaimNumber"] == txn["claim_number"], "Actuarial projection changed a fact")
    raw_policies = tables["adapters/actuarial/policies.csv"]
    require({r["PolicyNumber"] for r in raw_policies} == set(by_number), "Actuarial policy set differs")
    insurance_policies = tables["adapters/insurance/dim_policy.csv"]
    require({r["policy_number"] for r in insurance_policies} == set(by_number), "Insurance policy set differs")
    require(sum(Decimal(r["incurred_loss"]) for r in tables["adapters/insurance/fact_claim_txn.csv"]) * 100
            == sum(r["amount_cents"] for r in transactions), "Insurance incurred-loss total differs")
    require(sum(Decimal(r["written_premium"]) for r in tables["adapters/insurance/fact_premium_txn.csv"]) * 100
            == sum(r["written_premium_cents"] for r in policies), "Insurance premium total differs")
    consent_events = tables["sources/marketing/consent_events.jsonl"]
    for row in tables["marketing/customer360.jsonl"]:
        latest = max((e for e in consent_events if e["customer_id"] == row["customer_id"]),
                     key=lambda e: e["consent_timestamp"])
        require(row["email_marketing_allowed"] == (latest["consent_status"] == "granted"),
                "Marketing ignored current consent")
    for row in tables["legal/complaint_assessments.jsonl"]:
        complaint = next(c for c in tables["claims/complaints.jsonl"] if c["complaint_id"] == row["complaint_id"])
        require(row["complaint_available_at_cutoff"] == (complaint["recorded_at"] <= row["feature_cutoff_date"]),
                "Legal fixture leaks unavailable complaint evidence")
        require(row["model_prediction"] is None, "A fixture must not imply a trained model")
    return {"master_customers": len(master), "crosswalk_links": len(crosswalk),
            "quarantined_rows": len(exceptions), "policies": len(policies),
            "claims": len(claims), "eligible_nonrenewal_explanations": len(observed),
            "population_summary": population_summary(tables, config)}


def load_dataset(root: Path) -> tuple[dict, dict]:
    root = root.resolve()
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    require(manifest["dataset_kind"] == DATASET_KIND, "Unknown dataset kind")
    inventory = manifest["tables"]
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    require(actual == set(inventory) | {"manifest.json"}, "Output inventory differs from manifest")
    tables = {}
    for name, metadata in inventory.items():
        path = root / Path(name)
        require(not Path(name).is_absolute() and ".." not in Path(name).parts
                and path.resolve().is_relative_to(root), "Unsafe table path in manifest")
        require(hashlib.sha256(path.read_bytes()).hexdigest() == metadata["sha256"],
                f"Checksum mismatch: {name}")
        with path.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream)) if name.endswith(".csv") else [
                json.loads(line) for line in stream if line.strip()
            ]
        require(len(rows) == metadata["rows"], f"Row count mismatch: {name}")
        tables[name] = rows
    require(manifest["population_summary"] == population_summary(tables, manifest["config"]),
            "Population summary differs from generated facts")
    return tables, manifest["config"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).resolve().parents[1] / "generated")
    args = parser.parse_args()
    tables, config = load_dataset(args.input)
    print(json.dumps({"result": "passed", **validate_tables(tables, config)}, indent=2))


if __name__ == "__main__":
    main()
