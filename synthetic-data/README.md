# Synthetic data

- [generators](generators/): source code for deterministic synthetic generation.
- [configuration](configuration/): versioned seeds, scale, distributions, and
  scenario parameters; never secrets.
- [validation](validation/): generation-specific quality checks.

The local generator uses Python 3.10+ and the standard library only. It implements
a small connected engineering fixture; it does not deploy Fabric items.

## Generate, validate, and replay

Run from the repository root in PowerShell:

```powershell
python synthetic-data\generators\generate.py
python synthetic-data\validation\validate.py
python -m unittest discover -s tests\cross-workspace -p "test_*.py" -v
```

Parameters live in [configuration/demo.json](configuration/demo.json); corporate
IDs/classification live in [configuration/hierarchy.json](configuration/hierarchy.json).
Default seed is `27001`, baseline is `2026-01-01`, and as-of is `2026-09-30`.
At least six households and 250 days are required to preserve the scenario
controls. Scale households independently of the fixed USD 15 billion building
fixture within the local limits below; IDs and mandatory cases survive expansion.

## Population realism and local safety

The version-2 `population_profile` configures product ownership probabilities,
annual claim frequencies, exposure units, peril weights, and source/assumption
metadata. A household no longer automatically receives all three policies or
a claim. Candidate source contacts/companies may exist without an issued policy.

Current background benchmarks (sources checked 2026-11-30):

- Homeowners: **5.57 claims per 100 house-years**, the Triple-I/Verisk weighted
  2020-2024 benchmark. The published population excludes tenants/condos, Alaska,
  Texas, and Puerto Rico; it is not a Florida-specific calibration. Homeowners
  peril selection uses the same period's rounded frequency weights, normalized
  for sampling.
- Personal Auto: **4.16 paid collision claims per 100 covered vehicle-years**
  (2024). This models collision only with one covered vehicle per policy, not
  the frequency of all auto claims. The source excludes Massachusetts, Michigan,
  and Puerto Rico; the coverage/deductible scope is not every auto policy.
- Commercial Property: **4 claims per 100 policy-years is a demo assumption**,
  not an industry benchmark. Building-level risk calibration remains future work.
- Ownership probabilities (HO 65%, PA 75%, CP 10%) and independence between
  products are explicitly **demo assumptions**, not sourced market penetration.

Sources: [Triple-I homeowners](https://www.iii.org/fact-statistic/facts-statistics-homeowners-and-renters-insurance)
and [Triple-I/ISO auto](https://www-legacy.iii.org/table-archive/21040).
The selected rates are configurable, not a claim that one national rate describes
every geography, coverage, or insurer.

Background claims use deterministic Poisson sampling with
`expected claims = annual frequency * observed exposure years`, permitting zero,
one, or multiple claims per policy. Exposure is actual days from policy start to
the earlier of expiration and the as-of cutoff, divided by 365. The as-of cutoff
is exclusive for loss sampling. Claim frequency is not the percentage of distinct
policies with claims and must not be calculated from payment/reserve row counts.

The first six cases form an explicit `scenario` cohort with mandatory Homeowners
and Commercial Property policies and six fire claims. Optional policies in those
six cases also belong to that cohort. They remain intentionally oversampled and
are **excluded** from background frequency/exposure metrics. The manifest and
validator separately report expected/observed background counts, annualized
frequency, percent of policies with claims, and scenario totals. Tiny review
samples may have no background claims; do not force a claim to hit a percentage.

Local generation is capped at **100 total issued policies**, including the
scenario cohort, with no override. Candidate households, buildings, and total
claims are also capped at 100 to prevent large allocations through other
parameters. The policy plan is checked before source generation and no output is
written when a request fails a cap. **Large volumes are Fabric-workspace-only.**
The distributed Fabric generator is not implemented yet; increasing limits or
running this in-memory script on a Fabric driver is not the large-volume solution.
See [execution and capacity planning](../platform/environments/README.md).

Background severity amounts are illustrative, not calibrated; background reporting
lags are capped at the as-of date and transactions are simplified. The background
does not yet simulate realistic cancellation, household/product correlations,
catastrophe clustering, or complete policy lifecycle.

Use `--config <path>` and `--output <path>` to generate an alternate snapshot.
To regenerate an existing owned output explicitly:

```powershell
python synthetic-data\generators\generate.py --replace
python synthetic-data\validation\validate.py
```

Replacement is refused for unrecognized, incomplete, or unexpectedly modified
file inventories. It rewrites known generated files only; it does not recursively
delete directories or reset live Fabric. If a write is interrupted, keep the
incomplete output for diagnosis and generate to a new empty directory.

The manifest is written last and records version, full configuration, generator
and hierarchy/name input fingerprints, table row counts, population/cohort metrics,
and SHA-256 hashes.
Validation checks inventory/hashes and cross-domain
semantics; a successful generation message alone is not validation evidence.

## Realistic names and repeatable variants

The versioned [name catalog](configuration/names/catalog.json) pins **10,000
distinct first names** and **10,000 distinct surnames**:

- [first_names.json](configuration/names/first_names.json): names reported in
  US Social Security Administration **1980** birth aggregates, combining the
  published sex categories and selecting the top 10,000 by count.
- [last_names.json](configuration/names/last_names.json): the top 10,000 surnames
  by count from the US Census Bureau **2010** surname aggregates.
- Each entry is `{"name": "...", "weight": 123}`. Weights are aggregate source
  counts, not counts of generated customers. Ties are alphabetical.
- [nickname_families.json](configuration/names/nickname_families.json) supplies
  curated demo variants such as Robert/Rob/Bob/Bobby and William/Will/Bill/Billy.

These are US-used names, not an assertion about citizenship or origin, and not
linked records of real people. Placeholder categories are excluded; surnames
are title-cased from uppercase Census spellings. Only name/count fields are
retained, not source demographic attributes. Historical first-name counts and
2010 surnames are not a calibrated model of today's insured population.

The existing integer **`seed`** in [demo.json](configuration/demo.json) controls
names too; no new parameter or online dependency is required during generation.
Seed, person sequence, and a versioned SHA-256 namespace select names using the
stored weights. The same seed, catalog, and generator revision reproduce the
same names between deployments, regardless of iteration order/population size.
Changing the seed changes names without changing email/DOB-based party IDs;
it also continues to change the existing optional policies and sampled facts.

The flagship retains John D. Rockefeller / John Rockefeller / J. D. Rockefeller.
Cases 2 and 3 deliberately oversample Robert and William, in seed-selected order
with seeded surnames, so even the minimum six-case review demonstrates nicknames.
Marketing uses the formal name; Personal/Commercial show Rob/Bob and Will/Bill
in seeded order. Other people draw weighted first/surnames; names without a curated
family use the same formal name in Personal and a first initial in Commercial.
Names may collide and are **never** sufficient matching evidence. Nickname
families are generation fixtures, not identity equivalence rules.

Generator **2.1** changes display names without reseeding financial/scenario
streams. Config schema remains 2. Regenerate an owned snapshot with `--replace`
and validate; do not append new names to an old snapshot. Output manifests hash
all name dictionaries, nickname rules, and source metadata for release replay.
The name folder pins JSON line endings to LF so Git checkout on Windows does not
invalidate the dictionary checksums.

### Rebuild the reference dictionaries

Normal generation uses checked-in JSON offline. To rebuild the identical
reference inputs, download the two immutable `retrieved_from` URLs recorded in
[catalog.json](configuration/names/catalog.json), then run:

```powershell
python synthetic-data\generators\build_name_catalog.py --first-input <path-to-yob1980.txt> --last-input <path-to-Names_2010Census.csv>
```

The importer verifies pinned raw SHA-256 hashes before writing either catalog.
It preserves only name/count aggregates and emits deterministic JSON plus
provenance. The original publishers' download endpoints were unavailable to this
environment; the catalog records the pinned public raw-data mirrors actually
used and the official government dataset URLs. The underlying government
aggregate statistics are public domain. No third-party generator code is copied.
These small reference dictionaries are intentionally versioned; the local
100-policy cap still applies to generated insurance data.

## Output boundaries

| Output under generated | Contents |
| --- | --- |
| `sources/marketing`, `sources/personal-lines`, `sources/commercial-lines` | Separate source customer representations; policy source exports omit master IDs |
| `enterprise-reference` | Master Customer, crosswalk, quarantine, hierarchy, roles, conformed policy registry |
| `claims`, `personal-lines`, `commercial-lines` | Shared claim/decision/complaint/transaction facts, rule versions, renewals, building schedule |
| `marketing`, `legal`, `finance-reinsurance` | Consent-aware Customer 360 seed, legal assessment fixtures, premium movements |
| `enterprise-analytics` | Local temporal retention evidence; not a deployed ontology or causal conclusion |
| `adapters/actuarial` | Seven source-shaped CSVs, including deliberate currency/date/state cleanup |
| `adapters/insurance` | Selected shared dimension and premium/claim accounting CSV projections |
| `ground-truth` | Evaluation-only identity groups and expected scenario results; never consumer source data |

The Actuarial raw transaction file contains one extra `VOID` cleanup row.
Filter it before comparing to curated accounting totals; validation checks that
the remaining rows agree with the shared transactions.

See [source investigation and migration limits](../docs/architecture/source-demo-integration.md)
and [local generation contracts](../contracts/customer/README.md). Outputs are not
drop-in replacements for every standalone notebook/model schema. No source repo,
source dataset, report, Fabric binding, or workspace is modified by this command.

Generation must use a recorded seed and explicit reference dates rather than
uncontrolled randomness or the current clock. Preserve shared identifiers and
referential integrity across domains. Do not derive demo records from real
people or production extracts.

Write bulk output to the ignored `generated/` or `output/` directory, or approved
external storage. Do not put generated data inside workspace sync roots.
Small, explicitly synthetic test fixtures may be versioned alongside tests.

A release records the generator revision, seed, complete configuration, and
validation evidence so a reset can reproduce the intended demo state.

## One connected world

Generate centrally for consistency, then deliver separate simulated source
systems to the owning workspaces. Do not bypass producer ownership by publishing
one omniscient reporting table as every department's source.

Maintain Party -> Quote -> Policy -> Exposure -> Claim -> Payment -> Recovery
links. Include source-local IDs plus approved enterprise crosswalks, distinct
people/organizations, dated decision-maker roles, policy versions/endorsements,
renewals/cancellations, late claims, and reserve revisions.

Keep transaction, effective, loss, reporting, and ingestion dates distinct.
Inject a small set of explicit duplicates, missing values, and reconciliation
exceptions into source batches; publish exception counts and curated handling.

The [Master Customer](../scenarios/master-customer/README.md) and data-level
[fire-claim/churn fixture](../scenarios/fire-claim-commercial-churn/README.md)
run together. Keep
synthetic scenario motivation/ground truth separate from the source facts and
from analytical evidence, so reports do not claim to infer planted causality.

The fixture intentionally oversamples scenario complaints and nickname families;
realistic names do not imply calibrated population distributions.
Full policy lifecycle, catastrophe/recovery tracks, legal ML, broad marketing
engagement, and performance-volume generation remain future work.
