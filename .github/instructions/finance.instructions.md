---
applyTo: "workspaces/finance-reinsurance/**,contracts/payment/**"
---

# Finance and reinsurance

- Keep Fabric definitions in the finance-reinsurance sync root; put shared
  payment contracts in `contracts/payment/` and documentation outside sync roots.
- Consume agreed policy, claim, and payment contracts rather than undocumented
  producer internals.
- Establish currency, sign conventions, accounting period, valuation date,
  rounding/tolerance, and gross/ceded/net meanings before implementing amounts.
- Do not invent accounting or reinsurance rules. Document decisions and obtain
  agreement where multiple domains depend on them.
- Include reconciliation to source contracts and document late adjustments,
  duplicate handling, and rerun/reset behavior for financial-close changes.
