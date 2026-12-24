# Integration of the standalone demos

Investigated 2026-11-30. Source repositories were read-only; none were modified.
The revisions below pin the evidence, not a dependency that executes remote code.
The integrated generator is new local standard-library Python, not a wholesale
copy of old notebooks or a claim that their deployments have migrated.

## Source inventory and disposition

| Source / pinned revision | Observed scenario and implementation | Integration disposition |
| --- | --- | --- |
| [Marketing](https://github.com/Briwalkr/DEMO---Zava-Marketing/tree/8a6e05976a6c51f5dd6788198984b0ce0827cf66) | CRM, policy administration, claims, billing, digital/campaign engagement, service, VoC, consent, and Customer 360 | Adopt source-local identities and consent history; adapt products to P&C. Enterprise Reference, not Marketing, owns mastering. Local output implements identity, a small consent history, and a Customer 360 seed projection; the full engagement stack remains to migrate. |
| [Legal](https://github.com/Briwalkr/DEMO---Zava_Legal/tree/4982349be57b7deb0e2242a1e9dbdc0912478d28) | Complaint surveillance, deadline compliance, litigation prediction, explainability, regulations, case investigation, responsible AI | Reuse shared claim/complaint IDs and preserve feature-cutoff discipline and human review. Local output is a complaint-assessment/case fixture, not a trained/scored model or full legal schema. |
| [Insurance, supplied as Personal Lines](https://github.com/Briwalkr/DEMO---Zava-Insurance/tree/370efcd4d76b05ebae300b365f26ae177ca5ea0c) | Snowflake/Fabric P&C premium/claims accounting, profitability, BI/Data Agent, Direct Lake/DirectQuery and performance | The inspected product catalog is largely commercial, not a completed homeowners model. Adapt conformed policy/customer keys and core accounting projections across LOBs. Defer Snowflake, benchmark scale, report/model rebinding, and historical performance claims. |
| [Actuarial](https://github.com/Briwalkr/DEMO---Actuarial/tree/e2db75c4ac5629adb3d70211a00256a7415706a4) | Seeded large CSV, Dataflow Gen2 cleanup, claims/policy analytics, semantic model and NL questions | Preserve the seven-file CSV shape, messy currency/date/state fields, a raw VOID filter control, reporting lag, and claim transaction grouping. Generate those files from shared facts, not an independent policy population. Large-file performance scale is deferred. |
| [DataGen](https://github.com/Briwalkr/DEMO---DataGen/tree/85f731b2325ceb9e931a913efd1b29101ba9df5c) | Corporate reference hierarchy, date dimension, and newer integrated mesh charter including roof-fire/commercial relationship | Preserve company/department/segment/product/subproduct identifiers and the distinct-building USD 15 billion fixture. Add Marketing + Personal + Commercial Master Customer scenario here. Fourteen business departments remain reference data, not fourteen new workspaces. |

### Concrete reconciliation findings

- Marketing's CRM generator uses seeded `random` but also `uuid4()` and
  `datetime.now()`. Its policy/VoC generators draw independent customer/policy IDs.
  A shared seed alone therefore does not reconcile sources or freeze replay.
  Its Customer 360 transform aggregates around the CRM customer, not an
  enterprise cross-LOB master.
- Marketing includes Life/Annuity/Retirement assumptions. These are not added to
  this P&C scope merely to preserve the old catalog.
- Insurance uses `POL` plus nine digits and integer surrogate keys; Actuarial
  uses `POL-` plus eight digits; Legal uses `CUS-`/`POL-`/`CLM-` local identifiers.
  Matching those strings or integers across repos would create false joins.
- Some Legal docs reference `src/fabric_insurance_demo/`, which is absent from
  the inspected Git tree. Its notebooks contain inline generators. Treat the
  docs as intended capability, not proof that referenced reusable modules exist.
- DataGen's charter refers to `Corp_Dims` paths while the reviewed files live
  under `CorpData/SourceData`. Its Company CSV and company notebook also differ
  in columns. This repo normalizes the hierarchy to `id`, `name`, and parent ID;
  it does not reproduce those stale physical paths.
- DataGen specifies Homeowners and Commercial Property first, with Auto in the
  catalog. This repo retains a small Personal Auto policy population for the
  already agreed broader world, but its flagship claim remains Homeowners.

Evidence: [Marketing generators](https://github.com/Briwalkr/DEMO---Zava-Marketing/tree/8a6e05976a6c51f5dd6788198984b0ce0827cf66/Fabric/Notebooks/Setup/Data%20Generation),
[Marketing Customer 360](https://github.com/Briwalkr/DEMO---Zava-Marketing/blob/8a6e05976a6c51f5dd6788198984b0ce0827cf66/notebooks/epic2/2.4-gold-customer360.ipynb),
[Legal model](https://github.com/Briwalkr/DEMO---Zava_Legal/blob/4982349be57b7deb0e2242a1e9dbdc0912478d28/docs/02_data_model_spec.md),
[Insurance model](https://github.com/Briwalkr/DEMO---Zava-Insurance/blob/370efcd4d76b05ebae300b365f26ae177ca5ea0c/specs/02-data-model-and-kpis.md),
[Actuarial generator](https://github.com/Briwalkr/DEMO---Actuarial/blob/e2db75c4ac5629adb3d70211a00256a7415706a4/scripts/generate_data.py),
[DataGen charter](https://github.com/Briwalkr/DEMO---DataGen/blob/85f731b2325ceb9e931a913efd1b29101ba9df5c/specs/Project_Specifications.md).

## Integrated identity, hierarchy, and numbering

See the [local generation contracts](../../contracts/customer/README.md).
Marketing, Personal Lines, and Commercial Lines publish distinct source customer
IDs. Enterprise Reference publishes the Master Customer and source crosswalk;
Marketing consumes it for enrichment. People and commercial insured companies
remain separate parties connected by dated roles.

The [hierarchy configuration](../../synthetic-data/configuration/hierarchy.json)
normalizes DataGen reference data: 14 departments, three segments, 15 products,
and 45 subproducts. Keys such as `Dept_Bus_0014`, `PROD_0002` (Homeowners),
and `PROD_0005` (Commercial Property) retain their meaning. Company `Co_001`
follows the company notebook. Reference classification does not move claims
ownership out of Claims.

Keep nine workspace roots. Marketing's current source fixtures remain under
synthetic-data, while the new Marketing workspace is reserved for the Campaign
Analytics scenario. Its scenario definition and product contracts are pending;
do not infer them from the workspace addition. Marketing remains a consumer of
the Enterprise Reference identity crosswalk, not a competing master. Legal
remains separate from Claims even though its fixtures reference claims.

The inherited recognizable flagship names are explicitly fictional aliases:
Marketing `John D. Rockefeller`, Personal `John Rockefeller`, Commercial contact
`J. D. Rockefeller`. No real person's data is used. A same-name control is a
different synthetic person. Source names remain intact after consolidation.

## What is executable here

The [generator](../../synthetic-data/README.md) creates source records, a
conservative Master Customer, hierarchy, policy registry, role intervals,
building schedule, fire claims, settlement decisions, complaints, financial
movements, renewals, consent, legal fixtures, and selected CSV projections.
Local temporal evidence connects the claim complaint to the commercial renewal.
It is a data-level acceptance harness, not a Fabric ontology implementation.

The candidate population has 20 households and 41 master parties (people and
organizations), with seven quarantined identity rows. Version 2 samples policy
ownership and exposure-adjusted background claims instead of issuing three
policies and one claim per household. Six mandatory fire-claim cases are tagged
separately and excluded from background frequency statistics. There is exactly
one eligible changed-rule nonrenewal explanation. A complained-but-renewed control
is retained. Distinct commercial buildings total USD 15 billion, not premium,
claim value, insured limit, or personal wealth.

All background people are explicitly labeled `Demo Person <sequence>`. This
small engineering fixture does not yet satisfy the inherited charter's broad
weighted-name/distribution realism or million/billion-row performance goals.
Those are deferred, not silently reported as delivered.

## Remaining migration boundaries

- Import/rebind Fabric items only after validating their target-tenant support
  and receiving approval. Do not copy old workspace IDs or `.platform` identities.
- The Insurance CSV projections are selected core tables, not all dimensions,
  measures, and financial marts needed to run the old report unchanged.
- Marketing's remaining billing/digital/campaign/contact/VoC schemas and
  preference enforcement, and Legal's regulations/deadlines/ML/fairness pipelines,
  still need focused adapters and tests.
- Detailed roof repair estimates, dwelling/loss-of-use terms, reviewed scope,
  displacement expenses, and evidence-backed payment corrections are not yet
  generated. Relationship wealth must never determine covered loss valuation.
- Policy versions beyond the first term, endorsements, cancellations, catastrophe
  injection, recovery/reinsurance allocations, and financial-close exceptions
  remain follow-on data products.
- The local replace operation regenerates a snapshot; it is not incremental
  mastering, scenario injection, live reset, permission enforcement, or ALM.

No imported historical timing, deployed model, report, or scenario-readiness claim
is treated as validation evidence for this environment.
