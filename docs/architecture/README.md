# Architecture baseline

## Decisions

1. One repository versions the complete demonstration.
2. Nine business boundaries map to separate Fabric workspaces and separate
   [sync directories](../../workspaces/README.md). Distribution remains a
   business relationship, not a workspace; Legal has its own boundary.
3. Short-lived branches isolate changes, not business organizations.
4. Shared contracts, generation, platform automation, and scenario orchestration
   live outside Fabric sync roots.
5. Environment-specific configuration does not fork the source tree.
6. PRJ_Zava_Ins coordinates backlog/dependencies/readiness but does not provide
   instruction inheritance.
7. Release tags identify verified source. Live resources/data require a separate
   rebuild and reset process.
8. The first vertical slice is
   [fire-claim/commercial churn](../../scenarios/fire-claim-commercial-churn/README.md).
   Hurricane follows, rather than driving the initial model.
9. Marketing has a separate workspace for the planned Campaign Analytics scenario.
   Platform Operations and External Partner Exchange remain future boundaries,
   introduced only for demonstrated ownership, permission, or operational
   isolation needs.

## Organization versus infrastructure

| Fabric concept | Job in this platform |
| --- | --- |
| Domains/subdomains | Business discovery, stewardship, and delegated governance |
| Workspaces | Collaboration, ownership, permissions, and deployment boundaries |
| Capacities | Compute allocation and workload isolation |
| Lakehouses, warehouses, schemas | Storage, processing, and data organization |

Proposed domain mapping: Enterprise Reference to Shared Services; Personal Lines
and Commercial Lines to Insurance with corresponding subdomains; Claims to
Claims; Legal and Finance & Reinsurance to Corporate Services; Actuarial Risk
to Risk; Enterprise Analytics to Enterprise Insights; and Marketing to
Marketing & Distribution. Domain assignments do not grant or restrict item
access.

Use schema-enabled lakehouses with Bronze/Silver/Gold layers where appropriate;
do not create three workspaces per department by default. Split engineering and
consumption only for real permission or release-cycle differences. Workload
and item choices remain subject to design and tenant capability validation.

Build and Demo are separate live targets with one source tree. Start on a shared
demo capacity; split capacities only when compute isolation is itself in scope.
Do not multiply every domain into Dev/Test/Demo solely for symmetry.

Curated products are shared through approved OneLake shortcuts or semantic
models, not indiscriminate raw-data copies. A shortcut is not an access grant:
verify effective source/consumer permissions for the chosen access mode.

## Preventing collisions

Treat cross-workspace interfaces as explicit contracts. Identify the producer
and consumers before changing a shared field, key, grain, or lifecycle meaning.
Coordinate compatible changes in one PR; document migration and deployment order
for breaking changes.

Use temporary feature workspaces when isolated live development is necessary.
Do not point two active branches at the same shared workspace and assume Git
isolates the live state. Record target mappings and verify sync status before
updates. Repository folders do not enforce permissions inside Fabric.

## Still to decide

The baseline does not select concrete Fabric items, executable schemas,
capacities, regions, tooling, named owners, or deployment mechanisms.
Record each decision with its context, alternatives, consequences, and affected
contracts before implementing dependent work.

Separate repositories are warranted only when genuinely independent access,
ownership, or release cycles outweigh coordinated demo changes. CODEOWNERS is
review routing, not read-access isolation.

## References

- [Fabric Git integration concepts](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/git-integration-process)
- [Fabric domains and access boundaries](https://learn.microsoft.com/en-us/fabric/governance/domains)
- [GitHub Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)
- [Copilot repository instructions](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions)
