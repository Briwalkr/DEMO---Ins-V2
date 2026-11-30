# Platform automation

| Directory | Intended contents |
| --- | --- |
| [provisioning](provisioning/) | Resource/workspace creation and teardown automation |
| [deployment](deployment/) | Definition promotion, rebinding, and dependency ordering |
| [environments](environments/) | Non-secret logical-to-physical environment mappings |
| [monitoring](monitoring/) | Health, freshness, and operational readiness checks |

No infrastructure or deployment implementation exists yet. Do not run
provisioning, Git sync, promotion, or teardown without an explicit request and a
reviewed target environment.

Keep one source tree. Parameterize environment differences and keep credentials
in an approved secret store, not configuration files. Document actual workspace
and item mappings once known; never use invented IDs as if they were real.

Automation must surface failures, support deliberate reruns, and document its
permissions, prerequisites, exact commands, target selection, and rollback/reset
impact. Deployment order follows producer/consumer dependencies, not alphabetical
folder order.

Use separate Build and Demo targets once provisioned; keep Demo stable while
testing changes in Build. A future Platform Operations workspace does not
change the location of source automation in this repository.

See the [environment manifest requirements](environments/README.md). Deployment
pipelines promote supported definitions, not a complete environment snapshot:
provisioning must handle permissions/settings and seeding must handle data.
