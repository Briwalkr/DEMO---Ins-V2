# Shared contracts

Reserve canonical contracts for [customer](customer/), [policy](policy/),
[claim](claim/), and [payment](payment/). The
[local generation contract v2](customer/README.md) defines the implemented
identity/policy/event fixture; complete domain schemas remain to be agreed.

Before a contract is consumed, record:

- Producer and consuming workspaces; accountable reviewer(s).
- Entity meaning, row grain, stable keys, and relationships.
- Field types, nullability, allowed values, units, currency, and date semantics.
- Schema version, compatibility rules, and migration/deprecation approach.
- Delivery/interface expectations and freshness.
- Duplicate handling, lifecycle updates, and rerun/idempotency behavior.
- Quality and reconciliation rules, including tolerances.
- Synthetic-data constraints and representative valid/invalid examples.

Store executable schema definitions alongside the agreement when a format is
selected. Validate producers and consumers against the same contract; do not
copy independent definitions into each workspace.

These folders reserve names; they do not establish ownership or imply that
every entity must be produced by Enterprise Reference.

## First-slice contract backlog

Follow the [business product ownership](../docs/business-organizations/README.md)
and [scenario evidence path](../scenarios/fire-claim-commercial-churn/README.md).
Enterprise Reference stewards consolidated person/organization identity, source
crosswalks, and effective-dated business roles. LOBs retain policy ownership;
Claims owns claim/decision/complaint events.

Define identity and role contracts alongside `customer`, rule applicability and
versions alongside `policy`, and settlement decisions/complaints alongside
`claim`. Commercial renewal outcomes also require a policy-linked contract.
Do not publish an executable schema until grain, types, compatibility, temporal
rules, and access purpose are agreed. Product owners are business roles;
named maintainers still need assignment.
