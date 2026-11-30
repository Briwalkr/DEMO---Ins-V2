# Architecture baseline

## Decisions

1. One repository versions the complete demonstration.
2. Eight business boundaries map to separate Fabric workspaces and separate
   [sync directories](../../workspaces/README.md). Legal replaces Distribution.
3. Short-lived branches isolate changes, not business organizations.
4. Shared contracts, generation, platform automation, and scenario orchestration
   live outside Fabric sync roots.
5. Environment-specific configuration does not fork the source tree.
6. PRJ_Zava_Ins coordinates backlog/dependencies/readiness but does not provide
   instruction inheritance.
7. Release tags identify verified source. Live resources/data require a separate
   rebuild and reset process.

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

The baseline does not select Fabric workloads, lakehouse layering, a canonical
insurance schema, capacities, regions, tooling, owners, or deployment mechanisms.
Record each decision with its context, alternatives, consequences, and affected
contracts before implementing dependent work.

Separate repositories are warranted only when genuinely independent access,
ownership, or release cycles outweigh coordinated demo changes. CODEOWNERS is
review routing, not read-access isolation.

## References

- [Fabric Git integration concepts](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/git-integration-process)
- [GitHub Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)
- [Copilot repository instructions](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions)
