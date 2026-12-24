# Business blueprint: Zava Insurance

## Business story and scope

Zava is a fictional US property-and-casualty insurer offering personal auto,
homeowners, and commercial property/other commercial insurance. Complexity comes
from business relationships, temporal dependencies, and governance. All people,
companies, documents, and events are synthetic.

The first story connects a homeowner fire-claim experience to a commercial
renewal decision. Personal Lines changes a repair-versus-replace settlement rule;
Claims applies the eligible rule, records a dispute and complaint, and the same
person acts as a decision maker for a commercial property company. Commercial
Lines observes nonrenewal but cannot explain the personal experience from its
own reporting. Enterprise Reference supplies the identity/role bridge and
Enterprise Analytics supplies a governed ontology-based evidence path.

This is a fictional business narrative, not a statement about actual insurance
law, settlement obligations, or causal proof. Rule applicability must respect
the synthetic contract/version, jurisdiction, and effective dates.

## Organizations and product ownership

These are role-based business owners, not configured GitHub reviewers or Fabric
permissions. Product names and initial service expectations are design proposals
to refine into executable contracts.

| Organization / accountable role | Published product and grain | Keys / version | Approved consumer intent |
| --- | --- | --- | --- |
| Enterprise Reference / data steward | Party identity: one person or organization; source-party crosswalk; person-to-company role interval | EnterprisePartyId; SourceSystem + SourcePartyId; RoleId | Approved identity joins for LOBs, Claims, Legal, and Analytics; no universal access to all relationships |
| Personal Lines / homeowners product owner | Policy version and settlement rule version/applicability | PolicyId + PolicyVersion; RuleId + RuleVersion | Claims applies eligible rules; Analytics explains changes; Legal reviews applicability |
| Commercial Lines / commercial underwriting owner | Commercial policy version, renewal opportunity, exposure version | PolicyId + PolicyVersion; RenewalId; ExposureId + Version | Risk, Finance, approved retention analytics |
| Claims / claims operations owner | Claim lifecycle event, settlement decision, payment, complaint event | ClaimId; ClaimEventId; DecisionId; PaymentId; ComplaintEventId | Personal Lines service improvement; Finance reconciliation; Legal triage; restricted Analytics evidence |
| Legal / compliance and legal operations owner | Complaint escalation assessment and legal-case lifecycle event | AssessmentId; CaseEventId; related ComplaintId | Authorized Claims/Legal operations; approved aggregate risk indicators |
| Actuarial & Risk / chief actuary delegate | Valuation snapshot and catastrophe exposure assessment | ValuationDate + ClaimId; AssessmentId | Finance and approved portfolio analytics |
| Finance & Reinsurance / finance controller | Accounting entry and recovery transaction | EntryId; RecoveryId; source PaymentId/ClaimId | Authorized reconciliation and aggregate Analytics |
| Enterprise Analytics / enterprise insights owner | Cross-LOB retention evidence and executive aggregates | RenewalId + EvidenceVersion; aggregate period/segment | Authorized cross-LOB analyst; executives receive aggregates, not complaint detail |
| Marketing / Campaign Analytics product owner (role TBD) | Campaign Analytics product (definition pending) | Keys and versioning TBD | Consumer purpose and approved consumers to be defined in the scenario specification |

Distribution remains a business relationship (agent/book of business) even
though it is not a workspace. Enterprise Reference stewards agent identity;
LOBs own policy-to-agent assignments. Do not reintroduce a Distribution sync
root to model it.

Platform administration is a technical responsibility across the nine
workspaces; its source automation lives under [platform](../../platform/README.md).
A future Platform Operations workspace may isolate monitoring/run metadata.
External Partner Exchange remains future scope; no external access is implied.

## Initial product service expectations

For the first slice, propose a daily batch cadence: inputs through 00:00 UTC,
source products ready by 06:00 UTC, consolidated identity/roles by 07:00 UTC,
and cross-LOB evidence by 08:00 UTC. These are demo design targets, not deployed
SLAs. Late events update the next published version with their original event
times; do not silently rewrite prior evidence.

Each product contract must declare its schema, owner, permitted consumer
purposes/personas, freshness watermark, delivery method, and compatibility policy.
Initial quality gates:

- Unique non-null product keys and no orphan references in published products.
- Ambiguous source identities are quarantined; no fuzzy-name auto-merges.
- Required effective/recorded timestamps and valid role/version intervals.
- Every settlement decision traces to its applied rule and policy version.
- Every commercial renewal outcome traces to its commercial insured.
- Raw intentional defects are counted and quarantined or explicitly resolved;
  passing curated checks must not hide ingestion exceptions.
- Stale/missing dependencies block a ready result and surface a failed check.

## Personas and responsibilities

| Persona | Intended use | Boundary |
| --- | --- | --- |
| Claims adjuster | Work assigned claims and settlement decisions | No unrelated commercial book or cross-LOB graph access |
| Personal Lines underwriter/product analyst | Evaluate policy/rule and service outcomes | No blanket commercial decision-maker access |
| Commercial underwriter/retention analyst | Work own commercial book and approved retention signals | No raw homeowner complaints by default |
| Actuary | Approved loss/exposure analysis | No automatic access to identifiable complaints |
| Finance analyst | Payment/entry/recovery reconciliation | No identity-role graph unless separately approved |
| Legal reviewer | Authorized complaint escalation and case assessment | No assertion that a complaint is already a legal case |
| Cross-LOB analyst | Investigate approved identity/role/evidence paths | Explicitly authorized restricted products only |
| Executive | Portfolio-level outcomes | Suppressed/aggregated detail as defined in the access design |
| Platform administrator | Deploy and operate platform | Administrative identity is not a valid consumer-access test |
| Agent (future sharing story) | Own assigned book | No other agent's policies, raw complaints, or enterprise graph |

Concrete assignments and enforcement tests belong in the
[security design](../security/README.md); nothing here grants access.

## Shared world and ontology

Preserve Customer/Party -> Quote -> Policy -> Exposure -> Claim -> Payment ->
Recovery relationships across simulated source systems. A party is either a
person or organization; a commercial insured is not the same entity as its
individual decision maker.

Enterprise Reference owns the stable EnterprisePartyId, source crosswalk, and
dated person-to-organization roles. Personal Lines and Commercial Lines own
their policy IDs and versions; Claims owns claims, decisions, and complaints.
Consumers use the governed crosswalk, not their own name/address joins or an
ontology algorithm, to connect source customers. The local
[Master Customer scenario](../../scenarios/master-customer/README.md) implements
an explicitly bounded synthetic match rule; it is not production identity proof.

The [source-demo integration inventory](../architecture/source-demo-integration.md)
maps DataGen's 14-department corporate hierarchy onto the nine current workspace
boundaries without changing the hierarchy identifiers. Marketing has a workspace
for the planned Campaign Analytics scenario and remains a Customer 360 consumer,
not a competing identity master.

The planned ontology expresses typed entities and relationships over approved
products. Its proposed paths, temporal rules, and negative controls are in the
[first scenario](../../scenarios/fire-claim-commercial-churn/README.md).
Ontology definitions, bindings, and graph queries are not authored or deployed
yet. Verify supported Fabric ontology functionality and its access behavior
before choosing concrete bindings; ontology relationships are not security rules.

## Delivery order

1. Establish this blueprint and agree on unresolved business semantics.
2. Design workspace/product access and consumer-persona tests.
3. Implement source contracts, identity/role contracts, and seeded generation.
4. Complete and reset the fire-claim/churn vertical slice end to end.
5. Add hurricane, profitability, close, and governed sharing incrementally.
6. Generalize deployment/reset automation and validate a tagged demo rebuild.

Build reset/idempotency and validation into the first slice rather than waiting
for every domain. Do not populate unrelated domains just to fill folders.

Open decisions: exact settlement-rule semantics and contractual applicability;
definition/window for complaint and commercial churn; permitted role types;
named stewards/reviewers; approved access matrix; binding/workload choices;
final freshness targets and fixture parameters.
