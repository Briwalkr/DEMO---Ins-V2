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
