"""Generate one local insurance world and source-specific demo projections."""

import argparse
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
import random

from identity import master_customers
from names import NameCatalog
from evidence import retention_evidence
from projections import project_tables
from population import SLOTS, background_claims, local_policy_plan, validate_profile
from storage import write_dataset


ROOT = Path(__file__).resolve().parents[1]
GENERATOR_VERSION = "2.1"
# Display-name changes must not reseed existing financial/scenario streams.
WORLD_RANDOM_VERSION = "2.0"


def validate_config(config: dict) -> None:
    required = {
        "schema_version", "seed", "baseline_date", "as_of_date", "households",
        "commercial_buildings", "flagship_portfolio_value_usd", "include_identity_exceptions",
        "population_profile",
    }
    if set(config) != required:
        raise ValueError(f"Configuration fields must be exactly {sorted(required)}")
    for key in ("schema_version", "seed", "households", "commercial_buildings",
                "flagship_portfolio_value_usd"):
        if type(config[key]) is not int:
            raise ValueError(f"{key} must be an integer")
    if config["schema_version"] != 2 or config["households"] < 6:
        raise ValueError("schema_version must be 2 and households must be at least 6")
    validate_profile(config["population_profile"])
    if type(config["include_identity_exceptions"]) is not bool:
        raise ValueError("include_identity_exceptions must be boolean")
    value, buildings = config["flagship_portfolio_value_usd"], config["commercial_buildings"]
    if buildings < 2 or value != 15_000_000_000 or buildings > value:
        raise ValueError("Require multiple buildings and the inherited USD 15 billion fixture")
    baseline = date.fromisoformat(config["baseline_date"])
    as_of = date.fromisoformat(config["as_of_date"])
    if as_of < baseline + timedelta(days=250):
        raise ValueError("as_of_date must include the complete fixture (baseline + 250 days)")


def build_world(config: dict) -> dict[str, list[dict]]:
    validate_config(config)
    selected_policies = local_policy_plan(config)
    name_catalog = NameCatalog()
    baseline = date.fromisoformat(config["baseline_date"])

    def day(offset: int) -> str:
        return (baseline + timedelta(days=offset)).isoformat()

    def rng_for(key: str) -> random.Random:
        token = f"{WORLD_RANDOM_VERSION}:{config['seed']}:{key}".encode()
        return random.Random(int.from_bytes(hashlib.sha256(token).digest(), "big"))

    sources: dict[str, list[dict]] = {"MKT_CRM": [], "PL_PAS": [], "CL_PAS": []}
    for i in range(1, config["households"] + 1):
        aliases = name_catalog.aliases(config["seed"], i)
        for source in sources:
            sources[source].append({
                "source_system": source, "source_customer_id": f"{source}-P{i:08d}",
                "party_type": "Person", "display_name": aliases[source],
                "email": f"person{i:08d}@example.invalid",
                "date_of_birth": f"{1950 + i % 45}-01-{1 + i % 27:02d}",
                "registration_id": "", "valid_from": day(0), "updated_at": day(1),
            })
        sources["CL_PAS"].append({
            "source_system": "CL_PAS", "source_customer_id": f"CL_PAS-O{i:08d}",
            "party_type": "Organization", "display_name": f"Demo Property Company {i:06d}",
            "email": "", "date_of_birth": "", "registration_id": f"DEMO-ORG-{i:08d}",
            "valid_from": day(0), "updated_at": day(1),
        })

    # Independent similar-name control must not merge with the flagship person.
    control = {
        **sources["MKT_CRM"][0], "source_customer_id": "MKT_CRM-NAME-CONTROL",
        "display_name": "John D. Rockefeller", "email": "different.person@example.invalid",
        "date_of_birth": "1980-02-02",
    }
    sources["MKT_CRM"].append(control)
    if config["include_identity_exceptions"]:
        next(r for r in sources["CL_PAS"]
             if r["source_customer_id"] == "CL_PAS-P00000005")["email"] = ""
        sources["MKT_CRM"].append({
            **control, "source_customer_id": "MKT_CRM-MISSING", "email": "",
        })
        for source, source_id in (
            ("MKT_CRM", "MKT_CRM-AMBIGUOUS-1"),
            ("MKT_CRM", "MKT_CRM-AMBIGUOUS-2"),
            ("PL_PAS", "PL_PAS-AMBIGUOUS"),
        ):
            sources[source].append({
                **control, "source_system": source, "source_customer_id": source_id,
                "email": "shared.contact@example.invalid",
            })
        duplicate = {**control, "source_customer_id": "MKT_CRM-DUPLICATE"}
        sources["MKT_CRM"].extend([duplicate.copy(), duplicate.copy()])

    tables = {
        f"sources/{name}/customers.jsonl": rows
        for name, rows in zip(("marketing", "personal-lines", "commercial-lines"), sources.values())
    }
    mastered = master_customers(
        [r for rows in sources.values() for r in rows], day(40) + "T07:00:00Z"
    )
    for name, rows in mastered.items():
        tables[f"enterprise-reference/{name}.jsonl"] = rows
    crosswalk = {
        (r["source_system"], r["source_customer_id"]): r["enterprise_party_id"]
        for r in mastered["customer_crosswalk"]
    }
    roles, policies, buildings, claims, decisions, complaints = [], [], [], [], [], []
    renewals, transactions, premiums, consents, assessments = [], [], [], [], []
    policy_sources = {"PL_PAS": [], "CL_PAS": []}
    rule_change = "RULE-HO-FIRE-REPAIR"
    for i in range(1, config["households"] + 1):
        rng = rng_for(f"household:{i}")
        person_id = crosswalk["PL_PAS", f"PL_PAS-P{i:08d}"]
        org_id = crosswalk["CL_PAS", f"CL_PAS-O{i:08d}"]
        if i not in (3, 5) and (i, "CP") in selected_policies:
            roles.append({
                "role_id": f"ROLE-{i:08d}", "person_party_id": person_id,
                "organization_party_id": org_id, "role_type": "renewal_decision_maker",
                "valid_from": day(0), "valid_to": day(100) if i == 4 else None,
                "recorded_at": day(2), "published_at": day(40),
                "evidence_reference": f"DEMO-ROLE-REGISTER-{i:08d}",
            })
        for position, lob, product in SLOTS:
            if (i, lob) not in selected_policies:
                continue
            source = "CL_PAS" if lob == "CP" else "PL_PAS"
            source_customer_id = f"CL_PAS-O{i:08d}" if lob == "CP" else f"PL_PAS-P{i:08d}"
            number = f"ZAV-{lob}-{i:08d}"
            premium_rng = rng_for(f"premium:{number}")
            premium_cents = premium_rng.randint(150_000, 500_000) if lob != "CP" else premium_rng.randint(1_000_000, 5_000_000)
            policy = {
                "policy_number": number, "policy_key": 3 * (i - 1) + position,
                "policy_version": 1, "source_system": source,
                "source_policy_id": f"{source}-{lob}-{i:08d}",
                "source_customer_id": source_customer_id,
                "enterprise_party_id": crosswalk[source, source_customer_id],
                "lob_code": lob, "product_id": product, "state_code": "FL",
                "effective_date": day(0), "expiration_date": day(365),
                "written_premium_cents": premium_cents,
                "earned_premium_cents": premium_cents // 2, "currency": "USD",
                "cohort": "scenario" if i <= 6 else "background",
            }
            policies.append(policy)
            policy_sources[source].append({
                k: v for k, v in policy.items() if k != "enterprise_party_id"
            })
            premiums.append({
                "premium_txn_id": f"PRM-{lob}-{i:08d}", "policy_number": number,
                "transaction_date": day(1), "transaction_type": "New",
                "written_premium_cents": premium_cents,
                "earned_premium_cents": premium_cents // 2,
                "ceded_premium_cents": 0, "net_commission_cents": premium_cents // 10,
                "underwriting_expense_cents": premium_cents // 5, "currency": "USD",
            })
        if i == 1:
            count, total = config["commercial_buildings"], config["flagship_portfolio_value_usd"]
            for b in range(1, count + 1):
                buildings.append({
                    "building_id": f"BLDG-{b:08d}", "organization_party_id": org_id,
                    "policy_number": f"ZAV-CP-{i:08d}",
                    "building_value_usd": total // count + (1 if b <= total % count else 0),
                    "valuation_date": day(0), "valuation_basis": "synthetic_declared_building_value",
                    "currency": "USD", "ownership_percent": 100,
                })
        consents.extend([
            {"consent_record_id": f"CNS-{i:08d}-01", "customer_id": f"MKT_CRM-P{i:08d}",
             "consent_type": "Email Marketing", "consent_status": "granted",
             "consent_timestamp": day(5) + "T12:00:00Z"},
            {"consent_record_id": f"CNS-{i:08d}-02", "customer_id": f"MKT_CRM-P{i:08d}",
             "consent_type": "Email Marketing",
             "consent_status": "withdrawn" if i % 2 == 0 else "granted",
             "consent_timestamp": day(85) + "T12:00:00Z"},
        ])
        if (i, "CP") in selected_policies:
            renewals.append({
                "renewal_id": f"REN-{i:08d}", "policy_number": f"ZAV-CP-{i:08d}",
                "decision_date": day(200), "recorded_at": day(201),
                "outcome": "renewed" if i == 2 or i > 6 else "nonrenewed",
                "source_reason": "not_provided",
            })
        if i > 6:
            continue
        claim_number = f"CLM-{baseline.year}-{i:07d}"
        claims.append({
            "claim_number": claim_number, "policy_number": f"ZAV-HO-{i:08d}",
            "loss_date": day(60), "report_date": day(62), "peril_code": "FIRE",
            "origin": "bathroom_exhaust_fan" if i == 1 else "synthetic_fire",
            "roof_damage": "major" if i == 1 else "partial",
            "downward_fire_spread": False, "uninhabitable": i == 1,
            "cohort": "scenario",
        })
        decisions.append({
            "decision_id": f"DEC-{i:08d}", "claim_number": claim_number,
            "policy_number": f"ZAV-HO-{i:08d}", "policy_version": 1,
            "rule_id": rule_change, "rule_version": 1 if i == 6 else 2,
            "decision_date": day(70), "recorded_at": day(70),
            "outcome": "repair", "disputed": i <= 6,
        })
        if i <= 6:
            complaint_id = f"CMP-{i:08d}"
            complaints.append({
                "complaint_id": complaint_id, "claim_number": claim_number,
                "decision_id": f"DEC-{i:08d}", "raised_by_party_id": person_id,
                "event_date": day(80), "recorded_at": day(220) if i == 4 else day(81),
                "category": "repair_replace_dispute", "status": "open",
            })
            assessments.append({
                "assessment_id": f"ASM-{i:08d}", "complaint_id": complaint_id,
                "feature_cutoff_date": day(90), "assessment_date": day(91),
                "complaint_available_at_cutoff": i != 4,
                "review_status": "human_review_required" if i != 4 else "not_available_at_cutoff",
                "model_prediction": None,
                "legal_case_id": "LGL-00000001" if i == 1 else None,
                "case_open_date": day(120) if i == 1 else None,
            })
        reserve = rng.randint(2_000_000, 8_000_000)
        paid = reserve // 4
        for suffix, offset, kind, amount in (
            ("01", 63, "Case Reserve Change", reserve),
            ("02", 75, "Paid Loss", paid),
            ("03", 75, "Case Reserve Change", -paid),
        ):
            transactions.append({
                "transaction_id": f"TXN-{i:08d}-{suffix}", "claim_number": claim_number,
                "policy_number": f"ZAV-HO-{i:08d}",
                "transaction_date": day(offset), "transaction_type": kind,
                "amount_cents": amount, "currency": "USD",
            })

    sampled_claims, sampled_transactions = background_claims(policies, config)
    claims.extend(sampled_claims)
    transactions.extend(sampled_transactions)
    tables.update({
        "enterprise-reference/party_roles.jsonl": roles,
        "enterprise-reference/policies.jsonl": policies,
        "sources/personal-lines/policies.jsonl": policy_sources["PL_PAS"],
        "sources/commercial-lines/policies.jsonl": policy_sources["CL_PAS"],
        "commercial-lines/buildings.jsonl": buildings,
        "commercial-lines/renewals.jsonl": renewals,
        "personal-lines/settlement_rules.jsonl": [
            {"rule_id": rule_change, "rule_version": 1, "effective_from": day(0),
             "effective_to": None, "applicability": "unchanged_contract_cohort"},
            {"rule_id": rule_change, "rule_version": 2, "effective_from": day(30),
             "effective_to": None, "applicability": "synthetic_eligible_cohort"},
        ],
        "claims/claims.jsonl": claims,
        "claims/settlement_decisions.jsonl": decisions,
        "claims/complaints.jsonl": complaints,
        "claims/transactions.jsonl": transactions,
        "finance-reinsurance/premium_transactions.jsonl": premiums,
        "legal/complaint_assessments.jsonl": assessments,
        "sources/marketing/consent_events.jsonl": consents,
        "ground-truth/scenario_expectations.jsonl": [
            {"case": case, "renewal_id": f"REN-{i:08d}", "eligible_changed_rule_churn": i == 1}
            for i, case in enumerate(("A", "B", "C", "D", "E", "F"), 1)
        ],
    })
    hierarchy = json.loads((ROOT / "configuration" / "hierarchy.json").read_text())
    tables["enterprise-reference/company.jsonl"] = [hierarchy["company"]]
    for name, parent in (("departments", "company_id"), ("segments", "department_id"),
                         ("products", "segment_id"), ("subproducts", "product_id")):
        tables[f"enterprise-reference/{name}.jsonl"] = [
            {"id": row[0], "name": row[1],
             parent: row[2] if len(row) == 3 else hierarchy["company"]["id"]}
            for row in hierarchy[name]
        ]
    tables["enterprise-analytics/retention_evidence.jsonl"] = retention_evidence(tables, config["as_of_date"])
    tables["ground-truth/identity_groups.jsonl"] = [
        {"group": f"PERSON-{i:08d}", "members": [
            {"source_system": source, "source_customer_id": f"{source}-P{i:08d}"}
            for source in sources
            if not (config["include_identity_exceptions"] and i == 5 and source == "CL_PAS")
        ]}
        for i in range(1, config["households"] + 1)
    ]
    tables.update(project_tables(tables, config))
    return tables


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "configuration" / "demo.json")
    parser.add_argument("--output", type=Path, default=ROOT / "generated")
    parser.add_argument("--replace", action="store_true", help="Replace only a recognized generated dataset")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    tables = build_world(config)
    write_dataset(args.output, tables, config, GENERATOR_VERSION, replace=args.replace)
    print(f"Generated {len(tables)} tables in {args.output.resolve()}; run validation before use.")


if __name__ == "__main__":
    main()
