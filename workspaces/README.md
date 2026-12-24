# Fabric workspace boundaries

Connect each Fabric workspace to its own folder below, on the shared integration
branch. Do not connect a workspace to this parent directory.

| Workspace boundary | Repository sync directory |
| --- | --- |
| Enterprise Reference | [enterprise-reference](enterprise-reference/) |
| Personal Lines | [personal-lines](personal-lines/) |
| Commercial Lines | [commercial-lines](commercial-lines/) |
| Claims | [claims](claims/) |
| Legal | [legal](legal/) |
| Actuarial Risk | [actuarial-risk](actuarial-risk/) |
| Finance & Reinsurance | [finance-reinsurance](finance-reinsurance/) |
| Enterprise Analytics | [enterprise-analytics](enterprise-analytics/) |
| Marketing | [marketing](marketing/) |

These are logical boundaries, not provisioned workspace names or IDs.
No live connections have been made.

Actual workspace names follow `wksp_Zava_<domain>_<purpose>_<environment>`.
Use underscores instead of hyphens in workspace-name components, while retaining
the sync-folder names above. See the
[environment naming rules](../platform/environments/README.md).

Only Fabric-generated item definitions belong inside a sync directory.
Remove its `.gitkeep` when adding the first exported item. Do not fabricate item
definitions merely to populate these folders.

Store actual environment-to-workspace mappings under
[platform/environments](../platform/environments/) when environments exist.
Temporary feature workspaces may use the matching folder on a feature branch;
they must not overwrite the shared demo environment.

Place domain descriptions in
[docs/business-organizations](../docs/business-organizations/), shared contracts
in [contracts](../contracts/README.md), and orchestration outside sync roots.
