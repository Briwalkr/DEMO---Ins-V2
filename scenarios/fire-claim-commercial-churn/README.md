# Homeowner fire claims and commercial churn

Status: local shared-world data generation and temporal acceptance checks are
implemented. No Fabric ontology item, reporting experience, or live permissions
are deployed. Conceptual ontology names below are not Fabric API payloads.

## Business question

Which commercial property renewals are exposed to dissatisfaction with Zava's
homeowner fire repair-versus-replace decisions, because an affected homeowner
is also a decision maker for the commercial insured?

The Personal Lines report shows fire claims/complaints but no commercial
relationship. The Commercial Lines report shows renewal outcomes but no personal
claim history. An explicitly authorized enterprise investigation connects the
two; it does not broaden either LOB's default permissions.

## Business sequence

1. Enterprise Reference links synthetic source customers to a person and records
   that person's effective-dated role at a separate commercial organization.
2. Personal Lines publishes a versioned settlement rule with explicit
   applicability. This is an operating rule, not automatically a policy
   endorsement; coverage obligations remain attached to the policy version.
3. A covered homeowner fire occurs. Claims records the loss date, decision date,
   applied rule/policy versions, repair/replace outcome, and disputed outcome.
4. A complaint is recorded. Legal may publish an escalation assessment; complaint,
   forecast risk, and an actual legal case remain distinct states.
5. A subsequent commercial renewal is declined/nonrenewed. Preserve the source
   reason code (including unknown); do not manufacture a reason in LOB source data
   that already explains the cross-LOB story.
6. The approved enterprise view returns the relationship path, event dates,
   provenance, and limitations, rather than labeling every nonrenewal as caused
   by the rule.

## Product dependencies and conceptual ontology

| Entity or relationship | Owning product |
| --- | --- |
| Person, Organization, source identity crosswalk, Person HAS_ROLE_AT Organization | Enterprise Reference party/role products |
| Person HOLDS HomePolicy; policy version; SettlementRule version and applicability | Personal Lines policy/rule products |
| FireClaim UNDER HomePolicy; SettlementDecision FOR FireClaim and APPLIES SettlementRule | Claims decisions joined to Personal Lines rule contract |
| Complaint ABOUT SettlementDecision and RAISED_BY Person | Claims complaint product |
| Organization HOLDS CommercialPolicy; Renewal FOR CommercialPolicy | Commercial Lines policy/renewal products |
| Optional escalation assessment REFERS_TO Complaint | Legal assessment product |

Approved evidence traversal:

Commercial renewal -> policy -> insured organization <- active decision-maker
role <- person -> homeowner policy -> fire claim -> settlement decision ->
applied rule and complaint.

Entity types must distinguish person/organization, home/commercial policy, and
event/version records. A multi-role person can link to several organizations;
do not collapse these into one customer row or multiply-count a renewal.
The ontology exposes relationships already supported by curated product keys;
it does not perform identity resolution or itself authorize access.

Proposed output grain: one row per RenewalId + EvidenceVersion, with referenced
evidence edges stored separately to preserve many-to-many paths. Include product
versions/watermarks, person/organization IDs subject to authorization, rule and
decision IDs, event chronology, and explanation status. Publish a candidate risk
signal separately from any confirmed churn attribution.

Temporal evaluation must use both effective/event time and recorded/available
time. A decision-maker role must be active at the renewal decision; the complaint
must precede that decision, and the rule must apply to the settlement decision.
Keep an as-of cutoff so later complaints or corrections cannot leak into an
earlier risk assessment.

## Proposed deterministic fixture

The [generation configuration](../../synthetic-data/configuration/demo.json)
uses seed `27001`, baseline `2026-01-01`, and as-of `2026-09-30`. Dates are UTC
date-grain; publication/consent events include UTC timestamps.
The inherited DataGen fixture adds three fictional source-name variants and a
distinct-building USD 15 billion commercial portfolio. Detailed dwelling and
loss-of-use coverage/estimate workflows are not implemented yet.

| Synthetic case | Injected facts | Expected evidence |
| --- | --- | --- |
| A: linked nonrenewal | Eligible changed rule, disputed fire decision, prior complaint, active decision-maker role, later commercial nonrenewal | One eligible relationship explanation, not proven causation |
| B: linked renewal | Same eligible path but commercial policy renews | Retention signal candidate; not churn |
| C: unrelated nonrenewal | Complaint exists but no person-to-commercial-insured role | No cross-LOB attribution |
| D: temporal negative | Role ended before renewal, or complaint arrived after the as-of cutoff | No eligible as-of explanation |
| E: unresolved commercial contact | Commercial contact lacks corroborating identity evidence; separate duplicate/ambiguous/same-name controls are also present | Quarantine; no inferred cross-LOB relationship |
| F: unaffected rule | Claim uses original rule or is outside changed-rule applicability | Not attributed to changed rule |

Keep baseline and injected event batches separate. Preserve transaction,
effective, loss, reporting, and ingestion timestamps; include policy versions,
endorsements, renewals, cancellations, late events, and reserve revisions in the
shared world as needed. Do not make every complaint lead to churn.

## Acceptance evidence required before calling this demo-ready

- Both silo reports remain useful but do not expose the complete cross-LOB
  explanation; the authorized enterprise path does.
- Case A returns exactly one renewal-level explanation with all provenance edges.
  B is not counted as churn; C-F are excluded from changed-rule churn attribution
  for their stated reasons. Multiple claims/roles never duplicate renewal counts.
- Missing keys, ambiguous matches, invalid intervals, and stale dependencies
  fail/quarantine explicitly; report exception counts.
- Separate observed nonrenewal, candidate relationship evidence, and confirmed
  attribution. If synthetic ground truth supplies a motivation, label it as
  generator truth unavailable to source LOB reports, not a discovered causal fact.
- An authorized cross-LOB analyst can inspect approved evidence. Ordinary LOB
  users cannot retrieve raw opposite-LOB complaints/roles through reports, graph
  queries, shortcuts, files, or SQL. Test as consumer identities, not admin.
- Same seed/configuration and baseline yield identical business keys and facts.
  Reapplying an injection does not duplicate events or financial transactions.
- Reset restores the baseline and removes scenario-derived output and stale
  evidence; re-running reproduces the same eligible results.

Run the [generation/validation commands](../../synthetic-data/README.md) and
[focused local tests](../../tests/README.md). Local evidence contains A
(nonrenewed) and B (renewed); only A qualifies as changed-rule nonrenewal evidence.
Cases C-F are excluded. This does not verify Fabric access, reports, or ontology
behavior. Publish actual presentation steps under
[demo runbooks](../../docs/demo-runbooks/README.md) after live execution.

## Implementation order and limitations

The local [v2 fixture contracts](../../contracts/customer/README.md) now drive
source-system projections and shared facts. Ratify detailed business semantics
before replacing the demo rule with actual coverage logic. Publish curated products,
validate identities and access, author supported ontology bindings, and build
LOB versus enterprise views. Add optional Legal assessments after the core
evidence path works; no forecasting model or legal-case prediction is promised.

Fabric capability goals: governed OneLake product reuse, enterprise identity,
Fabric ontology relationship exploration, and cross-domain reporting. Concrete
items, bindings, permissions, and query support require validation in the target
tenant before implementation; this design is not a deployed ontology.
