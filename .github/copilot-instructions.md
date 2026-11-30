# Repository instructions

## Purpose and boundaries

- This repository contains the complete Zava Insurance Fabric demonstration.
  Use synthetic data only. Never commit real customer/employee records, secrets,
  access tokens, or generated bulk datasets.
- Read the root README, the affected component's README, and applicable
  architecture/contracts before making changes.
- Keep changes surgical. Do not implement other domains or provision live
  resources unless the user requests it.
- The scaffold contains no implementation, build commands, or deployed resources.
  Do not assume placeholders represent working components.

## Source layout

- `workspaces/<domain>/` is a Fabric Git sync root. Store only Fabric-generated
  item definitions there; `.gitkeep` temporarily reserves an empty root.
- The eight domains are `enterprise-reference`, `personal-lines`,
  `commercial-lines`, `claims`, `legal`, `actuarial-risk`,
  `finance-reinsurance`, and `enterprise-analytics`.
- Do not place shared scripts, READMEs, generated data, or CI files inside sync
  roots. Keep domain documentation under `docs/business-organizations/`.
- Shared entity contracts belong under `contracts/`; deterministic generators,
  seed/configuration, and generation checks belong under `synthetic-data/`.
- Provisioning/deployment code belongs under `platform/`; cross-workspace
  scenario orchestration belongs under `scenarios/`.
- Keep environment differences in configuration, not copied workspace trees.
  Never invent Fabric workspace/item IDs or edit generated identities casually.

## Dependency discipline

- Agree on shared keys, grain, schema, compatibility, and reconciliation before
  adding a cross-workspace dependency. Identify the producer and consumers.
- Do not invent canonical insurance fields, accounting rules, or lifecycle
  semantics as though already agreed. Document proposals and request decisions
  when they affect multiple domains.
- Keep producer/consumer changes consistent in one PR where practical. Explain
  breaking changes, deployment order, and reset/migration requirements.
- Use short-lived branches, not permanent branches per business function.
- GitHub Project PRJ_Zava_Ins tracks work; it does not supply inherited
  instructions. Keep durable rules here and in path-specific instructions.

## Verification and releases

- Reuse existing validation tools once introduced. Add focused tests for new
  behavior and document exact commands in the component README.
- Report unrun checks and blockers honestly. Never treat scaffold checks as
  evidence of Fabric runtime readiness.
- For a demo release, record the source revision, data seed/configuration,
  environment mapping, validation evidence, and rebuild/reset steps.
- A Git tag does not snapshot live Fabric resources or data.
