# Demo runbooks

Create a runbook when a scenario becomes executable. Record:

1. Business narrative and expected measurable outcomes.
2. Verified source commit/tag and compatible contract versions.
3. Generator revision, exact seed/configuration, reference dates, and scale.
4. Target environment, workspace/item mappings, and required access.
5. Provision/deploy/generate/execute commands in dependency order.
6. Validation commands, expected results, and dated evidence.
7. Presenter steps, checkpoints, and known limitations.
8. Reset, rerun, rollback, and cleanup commands with explicit target scope.

Verify the rebuild/reset path before declaring a release demo-ready.
A Git tag does not restore Fabric state or data. No verified runbooks exist yet.
