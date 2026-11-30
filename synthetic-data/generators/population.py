"""Exposure-based local sampling; large workloads require a Fabric implementation."""

from datetime import date, timedelta
import hashlib
import math
import random


LOCAL_POLICY_LIMIT = 100
LOCAL_REVIEW_OBJECT_LIMIT = 100
SLOTS = ((1, "HO", "PROD_0002"), (2, "CP", "PROD_0005"), (3, "PA", "PROD_0001"))
PERILS = {
    "WIND_HAIL": ("Wind/Hail", "Weather"),
    "WATER": ("Water damage", "Water"),
    "FIRE": ("Fire", "Fire"),
    "THEFT": ("Theft", "Crime"),
    "OTHER": ("Other", "Other"),
    "LIABILITY": ("Liability", "Liability"),
    "COLLISION": ("Collision", "Auto"),
}


def record_rng(seed: int, key: str) -> random.Random:
    token = f"zava-population-v2:{seed}:{key}".encode()
    return random.Random(int.from_bytes(hashlib.sha256(token).digest(), "big"))


def validate_profile(profile: dict) -> None:
    if set(profile) != {"policy_ownership_probability", "ownership_basis", "claim_models"}:
        raise ValueError("Invalid population_profile fields")
    if not isinstance(profile["ownership_basis"], str) or not profile["ownership_basis"]:
        raise ValueError("Document the policy ownership assumptions")
    ownership, models = profile["policy_ownership_probability"], profile["claim_models"]
    if set(ownership) != {"HO", "PA", "CP"} or set(models) != set(ownership):
        raise ValueError("Population profile must define HO, PA and CP")
    for lob, probability in ownership.items():
        if type(probability) not in (int, float) or not math.isfinite(probability) or not 0 <= probability <= 1:
            raise ValueError(f"{lob} ownership probability must be between 0 and 1")
        model = models[lob]
        if set(model) != {"annual_frequency", "exposure_unit", "basis", "source_url", "peril_weights"}:
            raise ValueError(f"Invalid {lob} claim model fields")
        frequency = model["annual_frequency"]
        if type(frequency) not in (int, float) or not math.isfinite(frequency) or frequency < 0:
            raise ValueError(f"{lob} annual claim frequency must be finite and nonnegative")
        for field in ("basis", "exposure_unit", "source_url"):
            if not isinstance(model[field], str) or field != "source_url" and not model[field]:
                raise ValueError(f"Document {lob} {field}")
        weights = model["peril_weights"]
        if not weights or not set(weights) <= set(PERILS):
            raise ValueError(f"Unsupported {lob} peril weights")
        if any(type(w) not in (int, float) or not math.isfinite(w) or w <= 0 for w in weights.values()):
            raise ValueError(f"{lob} peril weights must be positive finite numbers")


def local_policy_plan(config: dict) -> set[tuple[int, str]]:
    # Bound candidate identities/assets too, even if ownership probabilities are zero.
    if config["households"] > LOCAL_REVIEW_OBJECT_LIMIT or config["commercial_buildings"] > LOCAL_REVIEW_OBJECT_LIMIT:
        raise ValueError("Local review supports at most 100 candidate households/buildings. Large runs are Fabric-only.")
    selected = set()
    for i in range(1, config["households"] + 1):
        for _, lob, _ in SLOTS:
            mandatory = i <= 6 and lob in ("HO", "CP")
            probability = config["population_profile"]["policy_ownership_probability"][lob]
            if mandatory or record_rng(config["seed"], f"ownership:{i}:{lob}").random() < probability:
                selected.add((i, lob))
                if len(selected) > LOCAL_POLICY_LIMIT:
                    raise ValueError("Local generation exceeds 100 total policies. Large runs are Fabric-only; no local override.")
    return selected


def exposure_years(policy: dict, as_of: str) -> float:
    start = date.fromisoformat(policy["effective_date"])
    end = min(date.fromisoformat(policy["expiration_date"]), date.fromisoformat(as_of))
    return max(0, (end - start).days) / 365


def poisson_count(rng: random.Random, mean: float) -> int:
    if mean > LOCAL_REVIEW_OBJECT_LIMIT:
        raise ValueError("Requested claim intensity exceeds local review limits; use Fabric.")
    arrivals, count = 0.0, 0
    while True:
        arrivals += rng.expovariate(1)
        if arrivals >= mean:
            return count
        count += 1
        if count > LOCAL_REVIEW_OBJECT_LIMIT:
            raise ValueError("Sampled claim volume exceeds local review limits; use Fabric.")


def background_claims(policies: list[dict], config: dict) -> tuple[list[dict], list[dict]]:
    claims, transactions = [], []
    as_of = date.fromisoformat(config["as_of_date"])
    for policy in policies:
        if policy["cohort"] != "background":
            continue
        model = config["population_profile"]["claim_models"][policy["lob_code"]]
        rng = record_rng(config["seed"], f"frequency:{policy['policy_number']}")
        count = poisson_count(rng, model["annual_frequency"] * exposure_years(policy, config["as_of_date"]))
        for occurrence in range(1, count + 1):
            if len(claims) + 6 >= LOCAL_REVIEW_OBJECT_LIMIT:
                raise ValueError("More than 100 total claims sampled. Large runs are Fabric-only.")
            rng = record_rng(config["seed"], f"claim:{policy['policy_number']}:{occurrence}")
            start = date.fromisoformat(policy["effective_date"])
            days = int(round(365 * exposure_years(policy, config["as_of_date"])))
            loss = start + timedelta(days=rng.randrange(days))
            report = min(as_of, loss + timedelta(days=rng.randint(0, 14)))
            number = f"CLM-{loss.year}-{policy['policy_number']}-{occurrence:03d}"
            weights = model["peril_weights"]
            peril = rng.choices(sorted(weights), weights=[weights[p] for p in sorted(weights)])[0]
            claims.append({
                "claim_number": number, "policy_number": policy["policy_number"],
                "loss_date": loss.isoformat(), "report_date": report.isoformat(),
                "peril_code": peril, "origin": "synthetic_background",
                "roof_damage": "not_assessed", "downward_fire_spread": None,
                "uninhabitable": None, "cohort": "background",
            })
            reserve = rng.randint(200_000, 5_000_000)
            for suffix, kind, amount in (("01", "Case Reserve Change", reserve),
                                         ("02", "Paid Loss", reserve // 4),
                                         ("03", "Case Reserve Change", -(reserve // 4))):
                transactions.append({
                    "transaction_id": f"{number}-TXN-{suffix}", "claim_number": number,
                    "policy_number": policy["policy_number"], "transaction_date": report.isoformat(),
                    "transaction_type": kind, "amount_cents": amount, "currency": "USD",
                })
    return claims, transactions


def population_summary(tables: dict[str, list[dict]], config: dict) -> dict:
    policies = tables["enterprise-reference/policies.jsonl"]
    claims = tables["claims/claims.jsonl"]
    report = {}
    for _, lob, _ in SLOTS:
        background = [p for p in policies if p["lob_code"] == lob and p["cohort"] == "background"]
        numbers = {p["policy_number"] for p in background}
        observed = [c for c in claims if c["cohort"] == "background" and c["policy_number"] in numbers]
        exposure = sum(exposure_years(p, config["as_of_date"]) for p in background)
        rate = config["population_profile"]["claim_models"][lob]["annual_frequency"]
        report[lob] = {
            "background_policies": len(background), "background_exposure_years": round(exposure, 8),
            "target_claims_per_100_exposure_years": rate * 100,
            "expected_background_claims": round(rate * exposure, 8),
            "observed_background_claims": len(observed),
            "observed_claims_per_100_exposure_years": round(100 * len(observed) / exposure, 8) if exposure else None,
            "background_percent_policies_with_claim": round(
                100 * len({c["policy_number"] for c in observed}) / len(background), 8
            ) if background else None,
        }
    return {"by_lob": report, "scenario_policies": sum(p["cohort"] == "scenario" for p in policies),
            "scenario_claims": sum(c["cohort"] == "scenario" for c in claims),
            "local_policy_limit": LOCAL_POLICY_LIMIT}
