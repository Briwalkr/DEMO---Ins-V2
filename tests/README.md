# Verification boundaries

| Directory | Intended checks |
| --- | --- |
| [contracts](contracts/) | Schema compatibility, keys, required fields, and invalid input |
| [cross-workspace](cross-workspace/) | Referential integrity, reconciliation, and scenario outcomes |
| [access](access/) | Intended allow/deny behavior using approved test identities |

Local shared-world tests use Python 3.10+ standard-library `unittest`:

```powershell
python -m unittest discover -s tests\cross-workspace -p "test_*.py" -v
python synthetic-data\generators\generate.py
python synthetic-data\validation\validate.py
```

See the [generation guide](../synthetic-data/README.md) for existing-output
replacement and [test cases](cross-workspace/test_shared_world.py) for source
mastering, stable IDs/replay, projections, temporal controls, and output safety.
No live Fabric/permission tests exist yet.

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
