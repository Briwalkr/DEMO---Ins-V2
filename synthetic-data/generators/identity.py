"""Conservative demo mastering over source records, never generator truth."""

from collections import Counter, defaultdict
from datetime import date
import hashlib
import json
from uuid import NAMESPACE_URL, uuid5


SOURCE_PRIORITY = {"MKT_CRM": 0, "PL_PAS": 1, "CL_PAS": 2}


def identity_key(record: dict) -> tuple[str, ...] | None:
    party_type = record["party_type"]
    if party_type == "Organization":
        registration = record.get("registration_id", "").strip().upper()
        return (party_type, registration) if registration else None
    if party_type != "Person":
        raise ValueError(f"Unknown party type: {party_type}")
    email = record.get("email", "").strip().casefold()
    birth_date = record.get("date_of_birth", "")
    if not email or "@" not in email or not birth_date:
        return None
    date.fromisoformat(birth_date)
    return party_type, email, birth_date


def master_customers(records: list[dict], published_at: str) -> dict[str, list[dict]]:
    """Match exact corroborating attributes; quarantine collisions, not names."""
    counts = Counter((r["source_system"], r["source_customer_id"]) for r in records)
    groups: dict[tuple[str, ...], list[dict]] = defaultdict(list)
    exceptions = []
    for record in records:
        source = record["source_system"]
        if source not in SOURCE_PRIORITY:
            raise ValueError(f"Unknown source system: {source}")
        source_id = record["source_customer_id"]
        reason = ""
        if counts[source, source_id] > 1:
            reason = "duplicate_source_key"
        else:
            key = identity_key(record)
            if key is None:
                reason = "insufficient_identity_evidence"
            else:
                groups[key].append(record)
        if reason:
            exceptions.append({
                "source_system": source, "source_customer_id": source_id,
                "reason": reason,
            })

    masters, crosswalk = [], []
    for key, members in sorted(groups.items()):
        # Two customers in one source with the same match attributes are ambiguous.
        if len({r["source_system"] for r in members}) != len(members):
            exceptions.extend({
                "source_system": r["source_system"],
                "source_customer_id": r["source_customer_id"],
                "reason": "ambiguous_identity_evidence",
            } for r in members)
            continue
        token = json.dumps(key, separators=(",", ":"), ensure_ascii=True)
        party_id = "PTY-" + str(uuid5(NAMESPACE_URL, "zava-demo:v1:" + token))
        party_key = int(hashlib.sha256(token.encode()).hexdigest()[:15], 16)
        survivor = min(members, key=lambda r: SOURCE_PRIORITY[r["source_system"]])
        masters.append({
            "enterprise_party_id": party_id, "customer_key": party_key,
            "party_type": key[0], "display_name": survivor["display_name"],
            "survivor_source": survivor["source_system"],
            "published_at": published_at,
        })
        for record in sorted(members, key=lambda r: r["source_system"]):
            crosswalk.append({
                "source_system": record["source_system"],
                "source_customer_id": record["source_customer_id"],
                "source_display_name": record["display_name"],
                "enterprise_party_id": party_id,
                "match_method": "exact_email_dob" if key[0] == "Person" else "exact_registration",
                "decision_status": "rule_accepted",
                "evidence_fields": ["email", "date_of_birth"] if key[0] == "Person" else ["registration_id"],
                "valid_from": record["valid_from"],
                "published_at": published_at,
            })
    if len({r["customer_key"] for r in masters}) != len(masters):
        raise ValueError("Numeric customer-key collision; no master published.")
    return {
        "master_customer": masters,
        "customer_crosswalk": crosswalk,
        "identity_exceptions": sorted(
            exceptions, key=lambda r: (r["source_system"], r["source_customer_id"], r["reason"])
        ),
    }
