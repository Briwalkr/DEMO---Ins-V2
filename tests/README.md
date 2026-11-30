# Verification boundaries

| Directory | Intended checks |
| --- | --- |
| [contracts](contracts/) | Schema compatibility, keys, required fields, and invalid input |
| [cross-workspace](cross-workspace/) | Referential integrity, reconciliation, and scenario outcomes |
| [access](access/) | Intended allow/deny behavior using approved test identities |

The offline Build manifest checks use Python's standard `unittest` and Git:

```sh
python3 -m unittest discover -s tests -p 'test_build_preflight.py' -v
```

These tests check manifest validation and fail-closed dry-run behavior, not
Fabric access or runtime readiness. See the [platform README](../platform/README.md)
for prerequisites and limitations.

Keep local checks separate from checks requiring live Fabric access. Live tests
must identify their target environment and required permissions. Do not mutate
shared demo state or broaden access just to make a test pass.

Use small synthetic fixtures. Validation must detect failed or missing inputs
rather than returning success-shaped empty results.

First implementation target:
[fire-claim/commercial-churn acceptance cases](../scenarios/fire-claim-commercial-churn/README.md).
Cover temporal role joins, ambiguous identity quarantine, unaffected-rule and
unrelated-churn negatives, renewal-level deduplication, access denial through
every implemented route, repeatable injection, and baseline reset.
Data-level checks now cover this initial fixture. Access enforcement, actual
Fabric graph/report behavior, live reset, and freshness services remain future
tests; local files do not implement those capabilities.
