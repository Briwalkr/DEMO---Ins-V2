# Platform automation

| Directory | Intended contents |
| --- | --- |
| [provisioning](provisioning/) | Resource/workspace creation and teardown automation |
| [deployment](deployment/) | Definition promotion, rebinding, and dependency ordering |
| [environments](environments/) | Non-secret logical-to-physical environment mappings |
| [monitoring](monitoring/) | Health, freshness, and operational readiness checks |

No infrastructure or deployment implementation exists yet. Do not run
provisioning, Git sync, promotion, or teardown without an explicit request and a
reviewed target environment. The offline Build manifest check below does not
deploy or grant access.

Keep one source tree. Parameterize environment differences and keep credentials
in an approved secret store, not configuration files. Document actual workspace
and item mappings once known; never use invented IDs as if they were real.

Automation must surface failures, support deliberate reruns, and document its
permissions, prerequisites, exact commands, target selection, and rollback/reset
impact. Deployment order follows producer/consumer dependencies, not alphabetical
folder order.

## Enterprise Reference Build pilot preflight

The [manifest template](environments/enterprise-reference-build.example.json)
is deliberately unresolved, **not an approved target**. It records the requested
existing capacity name `fabcapzavadev`, not its ID, region, SKU, or proof of
access. It covers Enterprise Reference Build only; do not target the existing
Demo environment or create other workspaces. No capacity creation or resizing
is authorized. Row count does not guarantee a capacity SKU or performance.

The JSON template and `deployment/build_preflight.py` together define manifest
version 1. Copy the template outside the repository, fill in only non-secret
values, and arrange independent review before any write. The checker rejects
unknown or duplicate JSON keys, missing values, invalid IDs, duplicate
assignments, invalid roles, and inconsistent pilot defaults. Fields are:

| Field | Required meaning |
| --- | --- |
| `environment`, `tenant_id` | `Build` and the actual tenant's canonical lowercase UUID |
| `capacity` | Exact existing name `fabcapzavadev`, its UUID and region, verified in that tenant |
| `workspace` | Key `enterprise-reference` and approved name `wksp_Zava_EnterpriseReference_<purpose>_Build` (alphanumeric purpose) |
| `lakehouse` | Key `enterprise-reference-lakehouse` and approved name, distinct from the workspace name |
| `owner_id`, `operator_id` | Canonical lowercase identity object UUIDs, not names or credentials |
| `workspace_assignments` | Unique `principal_id` UUID and `role` pairs; roles are `Admin`, `Member`, `Contributor`, `Viewer`. Owner and operator must each be `Admin` |
| `capacity_assignments` | Unique `principal_id` UUID and `role` pairs; roles are `Admin` or `Contributor`. Operator must have one of these assignments |
| `approval_reference` | Non-secret reference to explicit approval of the complete target and assignments |
| `source` | Full 40-character commit SHA, non-secret review reference, generator version `2.1`, config schema `2`, and `config`, `hierarchy`, `name_catalog` artifacts, each with a repository-relative Git `path` and lowercase `sha256` of its exact bytes |
| `fixture` | Seed `27001`, baseline `2026-01-01`, as-of `2026-09-30`, 20 households, local maximum 100 policies |

Assignments describe intended permissions, **not evidence of effective
permissions**. IDs must be nonzero canonical lowercase UUIDs. The template's
nulls and empty lists must not be used as placeholders in a reviewed manifest.
Never put tokens, passwords, connection strings or other secrets in it.

### Source and fingerprints

The current checkout has no generator, schema-2 configuration, hierarchy, or
name catalog, despite the pilot's requested versions. Consequently no truthful
fingerprints or deployable reviewed revision can be recorded yet. Do not
substitute this scaffold's commit, invented hashes, or a partial configuration.
Obtain the complete generator and configuration artifacts, commit and review
them, publish the reviewed commit to the agreed remote, then pin its full SHA.
Record the entire configuration as a committed artifact, not just its seed or
summary. Verify that its actual contents and generator really match the declared
versions and defaults; the offline checker does not interpret their schemas.

For each exact committed artifact, compute its fingerprint from Git, not the
working tree (replace the arguments with the reviewed commit and path):

```sh
git show '<full-commit>:<repository-relative-path>' | sha256sum
```

The checker reads these three tracked blobs from the pinned commit, so local
uncommitted edits cannot change the fingerprinted input. Downstream tooling must
likewise deploy only the reviewed, published revision and consume these exact
artifacts, not the local working tree. A commit existing locally and a filled-in
review reference do **not** prove publication, review, approval, or runtime
compatibility; verify those independently.

### Authentication, validation, and ordered steps

Use the approved A2 user identity when available, after confirming its tenant
and object ID through the organization's approved sign-in process. The
automation has no browser-session integration. Obtain Fabric access using an
approved interactive authentication method or approved secret store; do not
paste credentials into the manifest, Git, command lines, logs, or evidence.
Confirm Fabric is enabled, workspace creation is permitted for the operator,
and the operator has effective authority to assign the existing capacity and
create/manage the workspace and lakehouse. Confirm the owner and all intended
principals exist and have their approved effective roles. Do not grant extra
permissions merely to make preflight pass.

Run the local checks from the repository root with Python 3 and Git:

```sh
python3 -m unittest discover -s tests -p 'test_build_preflight.py' -v
python3 platform/deployment/build_preflight.py /path/to/reviewed-manifest.json
python3 platform/deployment/build_preflight.py /path/to/reviewed-manifest.json --dry-run
```

The first manifest command checks structure, declared roles and the three pinned
fingerprints only. The dry-run always exits nonzero, even for a valid manifest:
there is currently no live target validator or deployment implementation. Before
any future write, a read-only target validation must independently verify the
signed-in identity and tenant, capacity ID/name/region and status, effective
permissions, approval, and inventory: reject duplicate or case-insensitively
ambiguous workspace names in the tenant and lakehouse names in the target
workspace, conflicting IDs, and unauthorized or unexpected existing resources.
Recheck immediately before a write; an offline check is not authorization.

Execute the following steps in order **only after** the dependent pilot issues
implement and document exact commands, target scoping, and checks. There are no
such commands in this repository yet; do not treat these labels as executable:

1. **Provision** (#3): revalidate the target; create or safely reconcile only
   the approved Enterprise Reference Build workspace and lakehouse.
2. **Load** (#4): generate and load the three feeds from the pinned artifacts.
3. **Master** (#5): run mastering inside Fabric, not a precomputed upload.
4. **Validate** (#6): read back results and verify non-admin access; the default
   fixture expects 41 master parties, 80 crosswalk links and 7 quarantined raw
   occurrences. Record execution evidence.
5. **Reset/replay** (#7): after separate explicit approval, reset only the
   identified Build pilot resources/data, rerun in the same order, and compare
   identities and results. Never reset Demo or capacity. Record the exact scope,
   commands, evidence, and recovery procedure once implemented.

No Fabric resource has been inspected or changed by this preflight.
