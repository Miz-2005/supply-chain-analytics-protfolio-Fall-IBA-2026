# KPI catalogue

> Illustrative model built from public information and synthetic data. Not company internal data.

| KPI | Formula | Level | Left out | Double-counting or misuse risk |
|---|---|---|---|---|
| PR-to-PO cycle time | PO issued date - PR created date | PO line | Cancelled lines | A PR line split across suppliers appears once per PO line |
| PR approval time | Last PR approval - PR created | PR line | Rejected PRs | Use PR line, not PO line, to count approvals |
| Bids per competitive RFQ | Bids received / RFQ | RFQ | Contract call-offs, direct quotes | Annual contract RFQs cover many POs |
| Committed spend | Ordered qty x landed unit price (PKR, excl. tax) | PO line | Cancelled lines | Never add receipts or invoices to it |
| Invoiced spend | Billed qty x billed price x (1 - discount) x FX at invoice | Invoice line | - | Exclude tax when comparing with committed |
| Paid spend | Sum of payment allocations (PKR at payment FX) | Payment allocation | - | Includes tax; share across invoice lines by gross |
| Price variance (PPV) | (PO landed price - standard price) x ordered qty | PO line | Cancelled | Standard = January price list of that year |
| Committed saving | (PR estimate - PO landed price) x ordered qty | PO line | Regulated gas | Estimate = RFQ reference or last-price proxy |
| Realised saving | PR estimate x invoiced qty - (invoiced net + credit notes), landed | PO line | Regulated | Counts only what was billed |
| Invoice leakage | Invoiced net - entitled net + credit notes (excl. tax), floor 0 | PO line | - | Entitled = billed qty x PO price x (1 - agreed discount) |
| Off-contract premium | (Price paid - contract price) x qty, for spot buys or call-offs above contract | PO line | Lines without a contract | Contract price landed at that year's FX |
| Emergency premium | (Emergency price - standard price) x qty, floor 0 | PO line | Non-emergency | Part of it is unavoidable |
| OTIF | Lines with the final receipt on or before the promise and at least 99.5% accepted or pending / lines due | PO line | Regulated supply, lines not yet due | Line-level, so a multi-drop line is late if its last drop is late |
| Contract compliance | Contract materials bought on contract at no more than the contract price / contract-material lines | PO line | Non-contract materials | - |
| Supplier concentration (HHI) | Sum of squared supplier shares of addressable spend x 10,000 | Supplier | Regulated | Below 1,500 = unconcentrated |
| Open payables | Gross + debit notes - credit notes - payments, per invoice | Invoice | - | Converted at invoice FX |
| Overdue | Open payables past due date at the snapshot | Invoice | - | - |
| Days of cover | Month-end stock / (monthly BOM use / 30) | Site, material, month | - | Derived; opening stock assumed |
| Expected sourcing cost | Price + quality + delivery + safety stock + risk terms, plus probability-weighted failure cost | Material category | - | See docs/05 |
