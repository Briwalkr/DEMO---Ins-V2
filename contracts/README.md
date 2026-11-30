# Shared contracts

Reserve canonical contracts for [customer](customer/), [policy](policy/),
[claim](claim/), and [payment](payment/). Schemas are not defined yet.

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
