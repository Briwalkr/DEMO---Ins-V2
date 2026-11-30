# Zava Insurance Fabric Demo

One monorepo for a reproducible, synthetic insurance demonstration in Microsoft
Fabric. Work is coordinated through the existing **PRJ_Zava_Ins** GitHub Project;
the repository is already linked to it.

## Business purpose

Zava is a fictional US property-and-casualty insurer covering personal auto,
homeowners, and commercial insurance. Treat this as one enterprise data platform
with business-owned products, not a collection of unrelated demos.

The first scenario follows a Personal Lines homeowner-fire repair/replace rule
change through claim complaints to commercial nonrenewal, where the homeowner
is a decision maker for a commercial insured. Neither LOB's silo explains the
connection. Enterprise Reference resolves identities and business roles; a
Fabric ontology is planned to expose the governed relationship path.

Start with the [business blueprint](docs/business-organizations/README.md) and
[fire-claim/churn scenario](scenarios/fire-claim-commercial-churn/README.md).
The [source-demo integration inventory](docs/architecture/source-demo-integration.md)
records how the five standalone repos map into this platform.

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
2. Create a short-lived branch such as `feature/fire-claim-commercial-churn` or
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

This is not a deployed application. Local deterministic
[data generation and validation](synthetic-data/README.md) now support
[Master Customer consolidation](scenarios/master-customer/README.md), shared
policy numbering, and data-level fire-claim/commercial-churn controls.
Local review is capped at 100 issued policies and separates mandatory scenario
cases from exposure-based background sampling. Large volumes are Fabric-only;
the distributed generation path remains to be implemented.
No Fabric items, deployment scripts, reports, trained models, or ontology bindings
have been migrated/deployed. There is no workflow claiming live demo readiness.

The eight workspace folders and five scenario folders reserve boundaries;
they do not imply that anything has been provisioned. Replace a workspace's
`.gitkeep` placeholder when its first Fabric-generated definition is committed.

## Known-good demos

Use tags such as `demo-v1.0` only after verification. Record the commit, generator
seed/configuration, environment mapping, validation evidence, and reset steps
in a [demo runbook](docs/demo-runbooks/README.md).
A tag preserves source, not live Fabric resources or data.
