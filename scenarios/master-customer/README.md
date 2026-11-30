# Master Customer across Marketing, Personal, and Commercial

Status: runnable local synthetic data scenario. No Fabric items or permissions
are deployed. This is the prerequisite to cross-LOB relationship discovery.

## Question and ownership

Can three source systems represent the same insured differently while Enterprise
Reference publishes one governed identity and preserves the original aliases?
Marketing Customer 360 consumes that reference; it does not become a second master.

Sources: Marketing CRM, Personal Lines policy administration, Commercial Lines
policy administration (person contacts and separately insured organizations).
Consumer persona: an authorized enterprise identity steward/cross-LOB analyst.

## Execute

From the repository root, with Python 3.10+ and no external packages:

```powershell
python synthetic-data\generators\generate.py
python synthetic-data\validation\validate.py
python -m unittest discover -s tests\cross-workspace -p "test_*.py" -v
```

Default output lives under ignored `synthetic-data\generated`. Review the
[generation guide](../../synthetic-data/README.md) before replacing it.

## Expected results

- The fictional Marketing `John D. Rockefeller`, Personal `John Rockefeller`,
  and Commercial contact `J. D. Rockefeller` resolve to one person by
  corroborating synthetic email/birth date, not names.
- Subsequent people use seeded realistic names. Cases 2/3 show Robert/Rob/Bob
  and William/Will/Bill families with a shared surname within each person's
  source records. Names and nickname rules come from the versioned
  [name inputs](../../synthetic-data/README.md#realistic-names-and-repeatable-variants),
  not real customer records; names alone never cause consolidation.
- Commercial insured organizations remain separate parties. Dated roles connect
  people to companies; those links do not merge them.
- A similar-name control with different corroborating evidence remains distinct.
- Seven raw occurrences are quarantined in the default configuration: two
  insufficient-evidence records (including the case-E commercial contact),
  two duplicate-key occurrences, and three ambiguous-evidence records.
- With 20 households, Master Customer contains 41 parties and the crosswalk has
  80 accepted source links. Every source key is linked or explicitly quarantined.
- Source-order changes do not affect results. Growing the household count does
  not renumber existing people, policies, or claims.
- Consent withdrawal survives consolidation. A crosswalk is not permission to
  contact a customer, view another LOB's facts, or expose hidden ground truth.

## Products and replay

Inputs are the three `sources/*/customers.jsonl` files. Output contracts and
matching limitations are in [customer contracts](../../contracts/customer/README.md).
The `ground-truth` directory is evaluation-only and is not passed to the matcher.

Replay regenerates a whole snapshot, using the same fixed seed/reference dates.
It does not maintain a live identity history or implement steward merge/split
workflows. See the [integration inventory](../../docs/architecture/source-demo-integration.md)
for inherited requirements still to migrate.
