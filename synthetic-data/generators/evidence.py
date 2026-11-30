"""Temporal relationship evidence, not causal inference or an access layer."""


def retention_evidence(tables: dict[str, list[dict]], as_of: str) -> list[dict]:
    policies = {r["policy_number"]: r for r in tables["enterprise-reference/policies.jsonl"]}
    claims = {r["claim_number"]: r for r in tables["claims/claims.jsonl"]}
    decisions = {r["decision_id"]: r for r in tables["claims/settlement_decisions.jsonl"]}
    rules = {
        (r["rule_id"], r["rule_version"]): r
        for r in tables["personal-lines/settlement_rules.jsonl"]
    }
    results = []
    for renewal in tables["commercial-lines/renewals.jsonl"]:
        cutoff = min(renewal["decision_date"], as_of)
        if renewal["recorded_at"] > as_of:
            continue
        insured = policies[renewal["policy_number"]]["enterprise_party_id"]
        edges = set()
        for role in tables["enterprise-reference/party_roles.jsonl"]:
            if (role["organization_party_id"] != insured
                    or role["role_type"] != "renewal_decision_maker"
                    or role["valid_from"] > cutoff
                    or role["valid_to"] is not None and role["valid_to"] <= cutoff
                    or role["recorded_at"] > cutoff or role["published_at"] > cutoff):
                continue
            for complaint in tables["claims/complaints.jsonl"]:
                if (complaint["raised_by_party_id"] != role["person_party_id"]
                        or complaint["event_date"] > cutoff or complaint["recorded_at"] > cutoff):
                    continue
                decision = decisions[complaint["decision_id"]]
                claim = claims[complaint["claim_number"]]
                home = policies[claim["policy_number"]]
                rule = rules[decision["rule_id"], decision["rule_version"]]
                if (decision["rule_version"] != 2 or not decision["disputed"]
                        or claim["peril_code"] != "FIRE"
                        or home["enterprise_party_id"] != role["person_party_id"]
                        or decision["claim_number"] != claim["claim_number"]
                        or decision["decision_date"] > complaint["event_date"]
                        or decision["recorded_at"] > cutoff
                        or rule["effective_from"] > decision["decision_date"]
                        or rule["effective_to"] is not None and rule["effective_to"] <= decision["decision_date"]):
                    continue
                edges.add((role["role_id"], complaint["complaint_id"], decision["decision_id"]))
        if edges:
            results.append({
                "renewal_id": renewal["renewal_id"], "evidence_version": 1,
                "as_of_date": as_of, "renewal_outcome": renewal["outcome"],
                "explanation_status": "relationship_evidence_not_causal_proof",
                "evidence_edges": [
                    {"role_id": role, "complaint_id": complaint, "decision_id": decision}
                    for role, complaint, decision in sorted(edges)
                ],
            })
    return results
