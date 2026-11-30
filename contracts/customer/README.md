# Local generation contract v2

Scope: small synthetic engineering fixture, not a production MDM service or a
complete schema migration of the source repos. Executable rows are produced by
[generate.py](../../synthetic-data/generators/generate.py).

## Identity products

| Product | Grain / key | Required fields and types |
| --- | --- | --- |
| Source customer | One source record; source_system + source_customer_id (duplicates are intentional raw defects only) | Strings: source_system, source_customer_id, party_type, display_name, email, date_of_birth, registration_id, valid_from, updated_at |
| Master Customer | One accepted person or organization; enterprise_party_id | Strings: enterprise_party_id, party_type, display_name, survivor_source, published_at; integer customer_key |
| Source crosswalk | One accepted source identity; source_system + source_customer_id | Source name, enterprise_party_id, match_method, decision_status, valid_from, published_at; evidence_fields is an array of strings |
| Identity exceptions | One quarantined input occurrence | Strings: source_system, source_customer_id, reason |
| Party role | One dated person/company role; role_id | Person and organization party IDs, role_type, valid_from, nullable valid_to, recorded_at, published_at, evidence_reference |

Allowed source systems: `MKT_CRM`, `PL_PAS`, `CL_PAS`. Party type is `Person`
or `Organization`. Missing optional source attributes use the empty string.
Dates are ISO `YYYY-MM-DD`; publication timestamps include UTC `Z`.
Role intervals are start-inclusive/end-exclusive.

People match on normalized email + exact birth date, never on a name alone.
Organizations match on a separate synthetic registration ID. Missing corroboration,
duplicate source keys, or multiple same-source identities sharing match evidence
are quarantined; no fuzzy merge or person-to-company merge is performed.

These are deliberately conservative demo rules, not sufficient real-world proof
of identity. `rule_accepted` means this versioned demo rule accepted the match,
not that a human steward reviewed it or that a statistical confidence was measured.
Preferred display-name source is Marketing, then Personal, then Commercial;
every source alias is retained in the crosswalk. No birth dates/emails appear
in the master table, but it remains a restricted identity product.

Generator 2.1 replaces `Demo Person <sequence>` display names with seeded names
from the [versioned name catalog](../../synthetic-data/configuration/names/catalog.json).
Marketing retains the formal name; other sources use curated nicknames or a
first initial. The flagship aliases and negative identity controls are preserved.
Cases 2/3 intentionally demonstrate Robert/William families. Nickname families
are not matching rules; email/birth date and source-local keys are unchanged.
Names are reproducible for the same seed/catalog/revision and stable under
population expansion; changing the seed may change names but not party IDs.

Enterprise party IDs use a versioned UUID5 namespace over accepted match evidence.
Numeric customer keys are deterministic 60-bit hashes with collision detection.
They survive replay, seed changes, source order changes, and population expansion
when identity evidence stays fixed. Correcting match evidence can change a party ID;
incremental survivorship/merge-split history and a persistent identity registry are
not implemented. Do not use this snapshot matcher as a live enterprise MDM service.

Enterprise Reference owns the master/crosswalk/roles; source teams own source
records. A published crosswalk links identities, not authorization or marketing
consent. Ground truth is a separate generator/evaluation output and is never an
input to the matcher.

## Policy and event joins

| Identifier | Format / semantics |
| --- | --- |
| Canonical policy number | `ZAV-HO-00000001`, `ZAV-CP-00000001`, `ZAV-PA-00000001` |
| Policy surrogate | Stable integer; three reserved slots per household, HO/CP/PA respectively |
| Source policy ID | Source namespace + LOB + sequence; preserved separately from canonical number |
| Scenario claim number | `CLM-<baseline year>-<seven-digit sequence>` |
| Background claim number | `CLM-<loss year>-<canonical policy number>-<occurrence sequence>`; permits multiple claims per policy |
| Transaction ID | Scenario: `TXN-<household sequence>-<movement sequence>`; background: claim number + movement suffix; shared across accounting projections |
| Complaint / renewal | `CMP-<eight-digit sequence>` / `REN-<eight-digit sequence>` |

Policy classification uses the existing DataGen Product IDs. Policies carry a
source customer ID plus a mastered insured party ID in the conformed registry;
source-system exports omit the enterprise party ID. A commercial named insured
is a company, not its individual decision maker.

The current policy grain is one version-1 term per policy number. Coverage interval
is effective-inclusive/expiration-exclusive. Source-local IDs must never be joined
across source systems without a crosswalk. Every claim and transaction retains the
same canonical policy/claim number across Legal, Actuarial, and Insurance outputs.

Version 2 samples policy ownership instead of issuing all three products, but
preserves the reserved surrogate slots without renumbering surviving policies.
Changing the seed can change which optional policies/claims exist; identifiers
for surviving policies and party evidence remain stable.

Policies and claims have a required `cohort` string: `scenario` for the six
mandatory cases, otherwise `background`. Scenario claims do not contribute to
background frequency metrics. Frequencies are expected claims per exposure-year,
not an exact percentage of households; multiple claims per policy are allowed.
The [population configuration and sources](../../synthetic-data/README.md)
define the product/exposure assumptions and local safety caps.
Source contacts and candidate organizations can exist without policies.

Operational amounts use integer USD cents; adapter decimals are fixed two-place
strings. Building values use integer USD dollars at a stated valuation date/basis
and are not interchangeable with premium/limits/claim amounts.
Reserve changes are movements; the Insurance projection also carries a running
reserve balance. Do not sum those balances across dates as if they were movements.

## Compatibility, consumers, and quality

Config contract version 2 and generator version 2.1 apply to this snapshot. Incompatible
field/key/meaning changes require a version increment and coordinated adapter,
validation, and documentation updates. The output manifest records generator
version, complete configuration, generator/hierarchy/name input fingerprints, row
counts, file hashes, and separate background/scenario population metrics.
Version-1 configs are rejected explicitly; migrate them by adding the documented
population profile and changing `schema_version` to 2. Regenerate a whole owned
snapshot with `--replace`; do not append v2 rows to a v1 snapshot.

Intended consumers: authorized identity stewards and cross-LOB analysts for
identity/roles; LOBs for their own policies; Claims/Legal for approved complaint
evidence; Finance/Actuarial for approved financial projections; Marketing for
consented enrichment. No local file layout enforces these permissions.

Proposed batch freshness expectations remain in the
[business blueprint](../../docs/business-organizations/README.md). Local files
are fixed-as-of snapshots, not a running daily publication service.
Quality checks cover keys/references, policy-at-loss dates, source coverage and
quarantine, same-name negatives, temporal evidence, portfolio total, consent,
and monetary agreement across projections. See
[validation commands](../../synthetic-data/README.md).
