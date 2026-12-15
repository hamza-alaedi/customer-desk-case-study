# Design decisions

## 1. One source of proof
**Decision.** An outcome is proved only by a closed-deal record. Sheets, templates and CRM stages are evidence.
**Why.** Each claim source is right most of the time and wrong in its own way. Measured against the deal-outcome
records over all history: delivery log 97.4%, delivery templates 95.1%, CRM lifecycle 74.8%, sales sheet 72.7%.
Mixing them as proof had counted 227 deals as won with no closed-deal record behind them.
**Cost.** Outcomes wait for the records; late records mean more "pending", not fewer.

## 2. Pending is an answer
**Decision.** An enquiry is settled as "not won" only when the deal-outcome records are known to be fresh past the
settlement window. Otherwise it is "pending".
**Why.** When a data feed is late, "no record yet" is not "no deal". Labelling it as not won would teach a model a
data gap as if it were a customer decision.

## 3. Proof travels with every number
**Decision.** Every figure is returned as a metric: value, source, as-of time, coverage, and sample deal ids.
**Why.** Anyone who doubts a number can open the deals behind it. A number without its proof invites an argument
instead of a decision.

## 4. Contradictions are queued, not resolved by code
**Decision.** When evidence and the deal-outcome records disagree, the deal goes to a verification queue. A
reviewer's decision is audited and never silently changes the outcome.
**Why.** The code cannot know whether a sheet row or a missing record is the error. People can, and their decisions
must be traceable.

## 5. AI last, on verified ground
**Decision.** Lead levels and outcomes use no AI. Models are to be trained only on data whose outcomes are settled
from closed-deal records; the earlier LLM analysis pass was switched off while the settlement rules were rebuilt.
**Why.** A model trained on wrong labels learns the wrong lesson, confidently.

## 6. Mask before the model, cap before the bill
**Decision.** One AI gateway: IDs, e-mails and long numbers masked; JSON-only answers validated; daily and monthly
caps with a per-call reserve; every call in a cost ledger.
**Why.** The conversations are private messages. Spend must be a decision, not a surprise.

## 7. Webhooks ring the doorbell, they do not deliver the parcel
**Decision.** An incoming webhook only triggers a re-read from the messaging platform's API; its body is never
stored as data.
**Why.** An unsigned event can be forged or replayed. Re-reading from the source costs one API call and removes the
question.
