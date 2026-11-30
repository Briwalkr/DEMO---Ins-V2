# Zava Insurance Fabric Demo

One monorepo for a reproducible, synthetic insurance demonstration in Microsoft
Fabric. Work is coordinated through the existing **PRJ_Zava_Ins** GitHub Project;
the repository is already linked to it.

## Repository map

| Path | Responsibility |
| --- | --- |
| [workspaces](workspaces/README.md) | Eight isolated Fabric workspace sync roots |
| [contracts](contracts/README.md) | Shared entity definitions and producer/consumer agreements |
| [synthetic-data](synthetic-data/README.md) | Deterministic generators, configuration, and validation |
| [platform](platform/README.md) | Provisioning, deployment, environment configuration, and monitoring |
| [scenarios](scenarios/README.md) | Cross-workspace demo stories and orchestration |
| [tests](tests/README.md) | Contract, cross-workspace, and access verification |
| [docs](docs/README.md) | Architecture, business context, security, and demo runbooks |

## Working safely

1. Select an issue in PRJ_Zava_Ins and identify its affected workspaces,
   contracts, and scenario.
2. Create a short-lived branch such as `feature/hurricane-scenario` or
   `fix/finance-reconciliation`. Do not use permanent business-function branches.
3. Keep Fabric-generated item definitions inside their workspace folder.
   Keep shared code, documentation, and automation outside the sync roots.
4. Coordinate producer/consumer changes in the same pull request. Document
   breaking changes and their migration/reset impact.
5. Validate the affected behavior and attach evidence before merging. A merged
   change is not automatically a verified demo.

See the [architecture boundaries](docs/architecture/README.md) and
[contribution guide](CONTRIBUTING.md).

## Current state

This is a repository scaffold, not a deployed application. No Fabric items,
data generators, or deployment scripts exist yet. An offline
[Build manifest check](platform/README.md#enterprise-reference-build-pilot-preflight)
and its focused tests do not validate or deploy Fabric resources. There is
deliberately no deployment or CI workflow that claims otherwise.

The eight workspace folders and three scenario folders reserve boundaries;
they do not imply that anything has been provisioned. Replace a workspace's
`.gitkeep` placeholder when its first Fabric-generated definition is committed.

## Known-good demos

Use tags such as `demo-v1.0` only after verification. Record the commit, generator
seed/configuration, environment mapping, validation evidence, and reset steps
in a [demo runbook](docs/demo-runbooks/README.md).
A tag preserves source, not live Fabric resources or data.
