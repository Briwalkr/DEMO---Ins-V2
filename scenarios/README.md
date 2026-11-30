# Demo scenarios

Reserved stories:

- [hurricane](hurricane/)
- [underwriting-profitability](underwriting-profitability/)
- [financial-close](financial-close/)

These are placeholders, not executable scenarios. Keep cross-workspace
orchestration and scenario configuration here, not inside a single workspace's
sync root.

For each implemented scenario, define the business narrative, prerequisites,
participating workspaces, contract versions, seed/configuration, execution order,
expected measurable results, validation command, and reset behavior.
Link the presenter-facing steps from [demo runbooks](../docs/demo-runbooks/README.md).

Keep scenario knobs in configuration rather than maintaining copies of workspace
definitions for each story.
