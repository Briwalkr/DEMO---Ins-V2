# Security baseline

- Use synthetic demonstration data only; no production extracts or real personal
  records. Synthetic identities must not be copied from real people.
- Keep credentials and tokens out of Git, logs, fixtures, and screenshots.
  Use an approved secret store and minimum necessary permissions.
- Workspace folders and CODEOWNERS do not restrict repository read access.
  Enforce actual data/resource access in Fabric and the identity platform.
- Do not infer access requirements from business names. Document personas,
  allowed actions, denied actions, and the intended enforcement layer before
  implementing access tests.
- Keep live access checks isolated from the shared demo environment unless
  explicitly approved. Do not grant extra permissions to bypass a failing test.

No access controls, sensitivity labels, or compliance certifications are
established by this scaffold.

## Product access design

The [persona table](../business-organizations/README.md) defines intended uses,
not granted permissions. Before implementation, record a per-product matrix
of consumer role, business purpose, columns/rows, access route, enforcement
layer, approver, and allow/deny test identity.

Use approved curated OneLake shortcuts or semantic models for reuse. Verify
effective permissions for each shortcut access mode and source. Domain/subdomain
assignment does not change item visibility or accessibility.

Semantic-model RLS protects queries through that model; it does not secure direct
file, SQL endpoint, or other underlying access. Restrict those paths separately.
The ontology must not become a back door around product permissions: verify its
supported security behavior before enabling cross-product bindings. If it cannot
enforce the intended boundary, restrict the consuming item/workspace and publish
only approved derived signals to broader audiences.

For the first scenario, cross-LOB analysts may receive explicit access to the
identity/role and complaint evidence. Default commercial consumers receive only
approved retention signals, not personal complaint narratives. Executives
receive approved aggregates. Legal assessments require separate authorization;
a complaint does not imply a legal case.

Verify permitted and denied behavior through semantic models, ontology
exploration, shortcuts, OneLake files, and SQL endpoints where those routes
exist. Include an ordinary LOB user, an authorized cross-LOB user, and an
unrelated user. The future agent story must prove own-book access and denial
of another agent's book using real consumer test identities.
