# Demo scenarios

Runnable local data prerequisite:

- [master-customer](master-customer/README.md): Marketing, Personal, and Commercial
  source identities -> Enterprise Reference Master Customer/crosswalk -> governed
  consumer enrichment.

First business vertical slice:

- [fire-claim-commercial-churn](fire-claim-commercial-churn/README.md):
  settlement rule -> homeowner claim complaint -> shared decision maker ->
  commercial nonrenewal. Demonstrates identity, ontology, and governed evidence.

Planned Marketing scenario:

- Campaign Analytics will use the [Marketing workspace](../workspaces/marketing/).
  Its scenario definition and product contracts will be added from the source demo;
  no behavior or schema is specified here yet.

Subsequent reserved stories:

- [hurricane](hurricane/)
- [underwriting-profitability](underwriting-profitability/)
- [financial-close](financial-close/)

Governed sharing is a cross-cutting access story: an agent sees only their book,
while corporate consumers see approved aggregates. External Partner Exchange is
future scope, not an additional workspace.

Master Customer and fire-claim/churn have local data-generation checks; the
Fabric ontology/report experience and other stories remain designs/placeholders.
Keep cross-workspace
orchestration and scenario configuration here, not inside a single workspace's
sync root.

For each implemented scenario, define the business narrative, prerequisites,
participating workspaces, contract versions, seed/configuration, execution order,
expected measurable results, validation command, and reset behavior.
Link the presenter-facing steps from [demo runbooks](../docs/demo-runbooks/README.md).

Keep scenario knobs in configuration rather than maintaining copies of workspace
definitions for each story.
