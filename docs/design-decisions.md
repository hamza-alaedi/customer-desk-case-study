# Design decisions

## 1. One source of proof
**Decision.** A rental is proved only by an ERP contract. Sheets, templates and CRM stages are evidence.
**Why.** Each claim source is right most of the time and wrong in its own way. Measured against the ERP over all
history: delivery log 97.4%, delivery templates 95.1%, CRM lifecycle 74.8%, sales sheet 72.7%. Mixing them as proof
had counted 227 deals as won with no contract behind them.
**Cost.** Outcomes wait for the ERP; a late ERP means more "pending", not fewer.

## 2. Pending is an answer
**Decision.** An enquiry is settled as "not rented" only when the contract data is known to be fresh past the
settlement window. Otherwise it is "pending".
**Why.** When a data feed is late, "no contract yet" is not "no rental". Labelling it as not rented would teach a
model a data gap as if it were a customer decision.

## 3. Proof travels with every number
**Decision.** The API returns every figure as a metric: value, source, as-of time, coverage, and sample deal ids.
**Why.** A manager who doubts a number can open the deals behind it. A number without its proof invites an argument
instead of a decision.

## 4. Contradictions are queued, not resolved by code
**Decision.** When evidence and the ERP disagree, the deal goes to a verification queue. A reviewer's decision is
audited and never silently changes the outcome.
**Why.** The code cannot know whether a sheet row or a missing contract is the error. People can, and their decisions
must be traceable.

## 5. AI last, on verified ground
**Decision.** Lead levels and outcomes use no AI. Models are trained only on data whose outcomes are settled from
contracts; the earlier LLM analysis was switched off while the settlement rules were rebuilt.
**Why.** A model trained on wrong labels learns the wrong lesson, confidently.

## 6. Mask before the model, cap before the bill
**Decision.** One AI gateway: IDs, e-mails and long numbers masked; JSON-only answers validated; daily and monthly
caps with a per-call reserve; every call in a cost ledger.
**Why.** The conversations are customers' private messages. Spend must be a decision, not a surprise.

## 7. Webhooks ring the doorbell, they do not deliver the parcel
**Decision.** An incoming webhook only triggers a re-read from the respond.io API; its body is never stored as data.
**Why.** An unsigned event can be forged or replayed. Re-reading from the source costs one API call and removes the
question.
