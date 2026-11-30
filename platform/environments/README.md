# Environment and deployment manifest design

No environments or manifest-consuming automation exist yet. This document
defines the required version-controlled manifest, not an executable deployment.
Do not invent resource IDs or named owners to fill missing information.

Use `wksp_Zava_<domain>_<purpose>_<environment>` as the workspace naming
pattern, with explicit mappings for the eight logical
[workspace roots](../../workspaces/README.md). Keep Build and Demo distinct;
do not provision full Dev/Test/Demo sets by default.

Use only ASCII letters, digits, and underscores in each substituted component.
Convert hyphens in logical domain keys to underscores for workspace names:
`personal-lines` becomes `personal_lines`, for example
`wksp_Zava_personal_lines_data_Demo`. Repository sync-folder names remain unchanged.
Preserve the exact configured name in manifests and connection configuration;
resolve and use workspace IDs where APIs require them. This convention avoids
hyphens in workspace names but does not replace connector-specific quoting or
escaping requirements.

Before provisioning, implement and validate a non-secret manifest containing:

- Manifest/schema version, environment name, and source revision.
- Logical workspace key, proposed/actual name, domain/subdomain, accountable
  business owner, operator, and environment-specific workspace ID when resolved.
- Capacity assignment and region; initially share demo capacity unless an
  isolation scenario requires otherwise.
- Fabric item logical keys/types, resolved IDs, dependencies, and rebinding.
- Product contract versions, approved sharing routes, persona/permission
  assignments, and settings that deployment does not carry.
- Generator revision, seed, fixed baseline date, scale, and scenario parameters.
- Ordered provision/deploy/load/inject/validate/reset operations and explicit
  target checks. Mark unknown required values as unresolved and block execution.

Keep credentials in a secret store and store only approved secret references.
Validate against a schema once a serialization format/toolchain is selected.
Record resolved environment state separately from portable source definitions.

Operations must load baseline data separately from definition deployment,
inject scenarios idempotently, validate dependency freshness/access/results,
and reset only the explicitly selected environment. Reset must include
scenario-derived products and evidence, not just raw input batches.

Fabric deployment pipelines do not copy data, permissions, or all workspace
settings. Document the separate provisioning/seeding steps and verify a full
rebuild before tagging a release.

## Generation execution and capacity sizing

Low-volume review can run locally, subject to the
[100-policy safety cap](../../synthetic-data/README.md). Large volumes must execute
in Fabric workspaces, not on local hardware. No distributed generation notebook,
remote submission, or automatic capacity resize is implemented yet.

Before enabling that path, implement partitioned Spark/Delta generation with
stable per-record seeds and bounded writes; do not collect the whole population
on the driver or simply remove the local cap. Keep the same contracts, cohort
separation, cross-workspace identities, and scenario acceptance cases.

For a requested scale, record policy/exposure mix, product-specific claim rates,
observation period, financial/event rows per claim, projections/copies, estimated
row widths/storage, transformation/join complexity, completion window, and
concurrent Spark/BI/pipeline demand. Estimate distinct claims from exposure, not
household count or transaction row count.

Use those inputs to choose a preliminary supported F-SKU for a representative
pilot, then measure runtime, memory/spill, throttling, and concurrent CU demand
before recommending a committed capacity. Include headroom and existing
workloads. Volume informs sizing but is not a guaranteed rows-to-SKU conversion.
No benchmark-validated SKU recommendation exists for this generator yet.

Do not resize/provision/run automatically. Cost estimates additionally require
the Azure region, workload profile, and live pricing; no fixed prices or
unvalidated per-volume SKU guarantees belong in the manifest.

Reference: [Fabric deployment behavior](https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/understand-the-deployment-process).
