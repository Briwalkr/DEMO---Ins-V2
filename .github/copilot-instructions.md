# Repository instructions

## Purpose and boundaries

- This repository contains the complete Zava Insurance Fabric demonstration.
  Use synthetic data only. Never commit real customer/employee records, secrets,
  access tokens, or generated bulk datasets.
- Read the root README, the affected component's README, and applicable
  architecture/contracts before making changes.
- Keep changes surgical. Do not implement other domains or provision live
  resources unless the user requests it.
- Local Python data generation and tests exist; no Fabric resources are deployed.
  Follow exact commands in `synthetic-data/README.md`. Do not assume workspace
  placeholders or inherited standalone demos are working deployed components.
- Model one fictional US P&C insurer covering personal auto, homeowners, and
  commercial insurance. Read `docs/business-organizations/README.md` for product
  ownership, personas, and proposed service expectations.
- The first scenario is `scenarios/fire-claim-commercial-churn/README.md`, not
  hurricane: Personal Lines repair/replace rules affect homeowner fire claims,
  complaints, and commercial retention through shared people/business roles.
- Enterprise Reference owns consolidated party identity and temporal business
  roles; LOBs retain ownership of their policies and business decisions.
- Read `docs/architecture/source-demo-integration.md` before adapting source demos.
  Use the shared generator/crosswalk/policy registry rather than independent IDs
  or source-specific random populations. Marketing Customer 360 is not the master.
- Preserve `configuration/hierarchy.json` reference IDs, separating the 14 business
  departments from the nine workspace boundaries. The full path is
  `synthetic-data/configuration/hierarchy.json`.
- Never feed `ground-truth` outputs to mastering, consumer sources, models, or
  business explanations. Ground truth exists only for generator evaluation.
- Large-volume generation runs only in Fabric workspaces. Local review is capped
  at 100 issued policies with no override; preserve the related identity, asset,
  and claim safety caps. The distributed Fabric generator is not implemented yet.
- Keep public aggregate name dictionaries and curated nickname rules versioned
  under synthetic-data/configuration/names with provenance/hashes. Use stable
  per-person seeded selection; names/nicknames are not identity matching rules.
- Configure ownership and annual claim frequencies by product/exposure, citing
  benchmarks and labeling assumptions. Never assign every household a claim.
  Keep mandatory scenario cases labeled and excluded from background-rate metrics.
- Size Fabric from requested volume plus row width, transformations, runtime,
  concurrency, and pilot measurements; never guarantee a SKU from row count alone.
- Distinguish an operating/settlement rule change from a policy endorsement.
  Do not assume a new rule retroactively changes contractual coverage.
- Use an ontology to describe governed evidence paths, not to infer identity,
  bypass access controls, or claim causation from correlation.

## Source layout

- `workspaces/<domain>/` is a Fabric Git sync root. Store only Fabric-generated
  item definitions there; `.gitkeep` temporarily reserves an empty root.
- The nine domains are `enterprise-reference`, `personal-lines`,
  `commercial-lines`, `claims`, `legal`, `actuarial-risk`,
  `finance-reinsurance`, `enterprise-analytics`, and `marketing`.
- Do not place shared scripts, READMEs, generated data, or CI files inside sync
  roots. Keep domain documentation under `docs/business-organizations/`.
- Shared entity contracts belong under `contracts/`; deterministic generators,
  seed/configuration, and generation checks belong under `synthetic-data/`.
- Provisioning/deployment code belongs under `platform/`; cross-workspace
  scenario orchestration belongs under `scenarios/`.
- Keep environment differences in configuration, not copied workspace trees.
  Never invent Fabric workspace/item IDs or edit generated identities casually.
- Name Fabric workspaces `wksp_Zava_<domain>_<purpose>_<environment>`, using
  ASCII letters, digits, and underscores in components. Convert logical domain
  hyphens to underscores in workspace names, not repository folder names.
  Follow `platform/environments/README.md` for mappings and connection guidance.
- Keep the nine workspace boundaries, including Marketing for Campaign Analytics.
  Platform Operations and External Partner Exchange are future options, not
  additional sync roots.
- Use Build and Demo as separate live targets once provisioned. Do not create
  per-department Bronze/Silver/Gold workspaces by default; prefer layers within
  schema-enabled domain lakehouses where applicable.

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
