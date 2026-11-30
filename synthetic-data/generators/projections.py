"""Project common facts without independently inventing customer/policy IDs."""

from datetime import date, timedelta
from decimal import Decimal
from population import PERILS, exposure_years


def dollars(cents: int) -> str:
    return f"{Decimal(cents) / 100:.2f}"


def project_tables(tables: dict[str, list[dict]], config: dict) -> dict[str, list[dict]]:
    masters = {r["enterprise_party_id"]: r for r in tables["enterprise-reference/master_customer.jsonl"]}
    policies = tables["enterprise-reference/policies.jsonl"]
    by_number = {r["policy_number"]: r for r in policies}
    claims = {r["claim_number"]: r for r in tables["claims/claims.jsonl"]}
    crosswalk = {
        (r["source_system"], r["source_customer_id"]): r["enterprise_party_id"]
        for r in tables["enterprise-reference/customer_crosswalk.jsonl"]
    }
    latest_consent = {}
    for event in tables["sources/marketing/consent_events.jsonl"]:
        key = event["customer_id"]
        if key not in latest_consent or event["consent_timestamp"] > latest_consent[key]["consent_timestamp"]:
            latest_consent[key] = event
    marketing = []
    for source_id, event in sorted(latest_consent.items()):
        party_id = crosswalk["MKT_CRM", source_id]
        marketing.append({
            "customer_id": source_id, "enterprise_party_id": party_id,
            "policy_count": sum(p["enterprise_party_id"] == party_id for p in policies),
            "email_marketing_allowed": event["consent_status"] == "granted",
            "consent_as_of": config["as_of_date"],
        })

    raw_transactions, claim_facts = [], []
    balances: dict[str, int] = {}
    for index, txn in enumerate(tables["claims/transactions.jsonl"]):
        claim = claims[txn["claim_number"]]
        amount = dollars(txn["amount_cents"])
        if txn["amount_cents"] < 0:
            amount = f"(${abs(Decimal(amount)):,.2f})"
        else:
            amount = f"${Decimal(amount):,.2f}"
        when = date.fromisoformat(txn["transaction_date"])
        kind = txn["transaction_type"]
        balances[txn["claim_number"]] = balances.get(txn["claim_number"], 0) + (
            txn["amount_cents"] if kind == "Case Reserve Change" else 0
        )
        raw_transactions.append({
            "TransactionID": txn["transaction_id"], "ClaimNumber": txn["claim_number"],
            "PolicyNumber": txn["policy_number"],
            "TransactionDate": when.strftime("%m/%d/%Y %H:%M") if index % 2 else when.isoformat(),
            "TransactionType": kind, "Amount": amount,
            "LossDate": claim["loss_date"], "ReportDate": claim["report_date"],
            "CauseOfLossCode": claim["peril_code"], "StateCode": " fl " if index % 2 else "FL",
            "AdjusterID": "ADJ-0001",
        })
        policy = by_number[txn["policy_number"]]
        claim_facts.append({
            "claim_txn_key": index + 1,
            "date_key": int(when.strftime("%Y%m%d")),
            "accident_date_key": int(claim["loss_date"].replace("-", "")),
            "policy_key": policy["policy_key"], "product_key": int(policy["product_id"][-4:]),
            "geo_key": 1, "coverage_key": 1, "claim_id": txn["claim_number"],
            "accident_year": int(claim["loss_date"][:4]), "txn_type": kind,
            "paid_loss": dollars(txn["amount_cents"] if kind == "Paid Loss" else 0),
            "incurred_loss": dollars(txn["amount_cents"]),
            "case_reserve": dollars(balances[txn["claim_number"]]),
            "ibnr_reserve": "0.00", "alae": "0.00",
        })
    raw_transactions.append({
        **raw_transactions[0], "TransactionID": "VOID-DEMO-0001",
        "TransactionType": "VOID", "Amount": "$1.00",
    })
    actuarial_policies = [{
        "PolicyNumber": p["policy_number"], "LOBCode": p["lob_code"],
        "StateCode": p["state_code"], "EffectiveDate": p["effective_date"],
        "ExpirationDate": p["expiration_date"],
        "InsuredName": masters[p["enterprise_party_id"]]["display_name"],
        "WrittenPremium": dollars(p["written_premium_cents"]),
        "EarnedPremium": dollars(p["earned_premium_cents"]),
        "ExposureUnits": f"{exposure_years(p, config['as_of_date']):.8f}",
        "AgentID": "AGT-0001",
    } for p in policies]
    premium_facts = []
    for index, txn in enumerate(tables["finance-reinsurance/premium_transactions.jsonl"]):
        policy = by_number[txn["policy_number"]]
        premium_facts.append({
            "premium_txn_key": index + 1, "date_key": int(txn["transaction_date"].replace("-", "")),
            "policy_key": policy["policy_key"], "product_key": int(policy["product_id"][-4:]),
            "geo_key": 1, "customer_key": masters[policy["enterprise_party_id"]]["customer_key"],
            "reinsurer_key": 1, "txn_type": txn["transaction_type"],
            "written_premium": dollars(txn["written_premium_cents"]),
            "ceded_premium": "0.00", "net_written_premium": dollars(txn["written_premium_cents"]),
            "earned_premium": dollars(txn["earned_premium_cents"]),
            "net_earned_premium": dollars(txn["earned_premium_cents"]),
            "net_commission": dollars(txn["net_commission_cents"]),
            "underwriting_expense": dollars(txn["underwriting_expense_cents"]),
            "rate_change_pct": "0.00",
        })
    calendar = []
    current = date.fromisoformat(config["baseline_date"])
    end = min(date.fromisoformat(config["as_of_date"]),
              max(date.fromisoformat(p["expiration_date"]) for p in policies))
    while current <= end:
        calendar.append({
            "Date": current.isoformat(), "Year": current.year, "Quarter": (current.month - 1) // 3 + 1,
            "Month": current.month, "MonthName": current.strftime("%B"),
            "DayOfWeek": current.strftime("%A"), "IsWeekend": int(current.weekday() >= 5),
        })
        current += timedelta(days=1)
    return {
        "marketing/customer360.jsonl": marketing,
        "adapters/actuarial/policies.csv": actuarial_policies,
        "adapters/actuarial/claims_transactions.csv": raw_transactions,
        "adapters/actuarial/dim_line_of_business.csv": [
            {"LOBCode": code, "LOBName": name, "LOBGroup": group}
            for code, name, group in (("HO", "Homeowners", "Property"), ("PA", "Personal Auto", "Auto"),
                                      ("CP", "Commercial Property", "Property"))
        ],
        "adapters/actuarial/dim_state.csv": [
            {"StateCode": "FL", "StateName": "Florida", "Region": "South", "IsCatProne": 1}
        ],
        "adapters/actuarial/dim_peril.csv": [
            {"CauseOfLossCode": code, "CauseOfLossDescription": name,
             "PerilCategory": category, "IsCatastrophe": 0}
            for code, (name, category) in PERILS.items()
        ],
        "adapters/actuarial/dim_adjuster.csv": [
            {"AdjusterID": "ADJ-0001", "AdjusterName": "Demo Adjuster", "Region": "South",
             "YearsExperience": 5}
        ],
        "adapters/actuarial/dim_calendar.csv": calendar,
        "adapters/insurance/dim_customer.csv": [
            {"customer_key": r["customer_key"], "customer_name": r["display_name"],
             "industry": "Property" if r["party_type"] == "Organization" else "Household",
             "size_band": "Demo"}
            for r in masters.values()
        ],
        "adapters/insurance/dim_policy.csv": [{
            "policy_key": p["policy_key"], "policy_number": p["policy_number"],
            "effective_date": p["effective_date"], "expiry_date": p["expiration_date"],
            "status": "Active" if config["as_of_date"] < p["expiration_date"] else "Expired",
            "is_renewal": False, "prior_policy_key": "",
            "customer_key": masters[p["enterprise_party_id"]]["customer_key"],
            "product_key": int(p["product_id"][-4:]), "geo_key": 1,
        } for p in policies],
        "adapters/insurance/fact_claim_txn.csv": claim_facts,
        "adapters/insurance/fact_premium_txn.csv": premium_facts,
    }
