# Verification boundaries

| Directory | Intended checks |
| --- | --- |
| [contracts](contracts/) | Schema compatibility, keys, required fields, and invalid input |
| [cross-workspace](cross-workspace/) | Referential integrity, reconciliation, and scenario outcomes |
| [access](access/) | Intended allow/deny behavior using approved test identities |

No executable tests or test framework exist yet. Introduce focused tests with
the behavior they verify, and document exact commands and prerequisites here.

Keep local checks separate from checks requiring live Fabric access. Live tests
must identify their target environment and required permissions. Do not mutate
shared demo state or broaden access just to make a test pass.

Use small synthetic fixtures. Validation must detect failed or missing inputs
rather than returning success-shaped empty results.
