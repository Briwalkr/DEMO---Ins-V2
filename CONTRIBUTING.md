# Contributing

## Change isolation

- Start from the shared integration branch (`main` once initialized).
- Use a temporary `feature/`, `fix/`, or `docs/` branch for one coherent change.
- Name affected workspaces and shared dependencies in the issue and pull request.
- Keep independent tasks in separate branches and PRs. When working concurrently,
  use separate checkouts or Git worktrees rather than sharing a mutable checkout.
- Do not overwrite another contributor's edits or Fabric-generated identifiers.
- Check the current Fabric Git status before exporting or updating an attached
  workspace. Resolve pending workspace changes deliberately; never force an
  overwrite as a routine sync strategy.

One coordinated PR may change multiple workspaces when they depend on the same
contract. Separate unrelated business-function changes instead of bundling them.

## Contracts first

Before introducing a cross-workspace dependency, document its producer,
consumers, keys, grain, schema, version compatibility, and reconciliation rules
under [contracts](contracts/README.md). Consumers must not depend on undocumented
internal tables. Record deployment order and migration steps for breaking changes.

## Validation

Local data-generation checks use Python 3.10+ without external packages:

```powershell
python -m unittest discover -s tests\cross-workspace -p "test_*.py" -v
python synthetic-data\generators\generate.py
python synthetic-data\validation\validate.py
```

For an existing owned output, generation requires explicit `--replace`; see
[output safety](synthetic-data/README.md). No Fabric runtime or access checks
are implemented. Do not mark those as successful based on local tests.

Each implementation PR must add or identify its relevant validation command
and document it in the affected component's README. Validate changed contracts,
deterministic generation, cross-workspace reconciliation, and access behavior
as applicable. State explicitly which checks were not run and why.

Documentation-only changes require checking relative links and
`git diff --check`; they do not require Fabric execution.

## Review and ownership

Use the [PR template](.github/pull_request_template.md). Shared-contract and
cross-workspace changes need review covering both producer and consumers.
An issue's business function is a coordination label, not a security boundary.

No domain owners or branch protection rules have been configured by this
scaffold. Add `CODEOWNERS` once actual reviewers are agreed; enforce required
reviews through GitHub rulesets separately. Folder ownership never restricts
repository read access.

## Tracking in PRJ_Zava_Ins

Recommended Project fields (not configured by this scaffold):

- Business function: Enterprise Reference, Personal Lines, Commercial Lines,
  Claims, Legal, Actuarial Risk, Finance & Reinsurance, Enterprise Analytics,
  or Platform.
- Scenario: Master Customer (prerequisite), Fire Claim / Commercial Churn (first
  business slice), Hurricane, Underwriting
  Profitability, Financial Close, Governed Sharing, or Shared. Governed Sharing
  is initially a cross-cutting validation story, not a separate workspace.
- Work type: Infrastructure, Data, Security, Analytics, Documentation.
- Status: Backlog, Ready, In Progress, Blocked, Verified.
- Target release.

Use issue dependencies for blockers and views by business function, scenario,
and demo readiness. Mark work Verified only when its acceptance criteria have
evidence. Project membership does not distribute Copilot instructions.
