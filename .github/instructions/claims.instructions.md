---
applyTo: "workspaces/claims/**,contracts/claim/**"
---

# Claims

- Keep claims definitions in the claims sync root and shared claim contracts in
  `contracts/claim/`. Put explanatory domain docs outside the sync root.
- Before implementing reserves, payments, recoveries, or status transitions,
  establish their grain, effective dates, currency, and agreed meanings.
- Reuse shared customer/policy identifiers from their contracts. Do not create
  competing identity schemes inside claims.
- Changes affecting finance/reinsurance or actuarial consumers must identify
  those consumers and include matching contract and reconciliation updates.
- Do not assume a payment is an incurred loss or that a reserve is a cash flow.
  Seek an explicit modeling decision when the contract does not define it.
