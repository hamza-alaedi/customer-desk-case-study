# Customer Desk — the truth about every sales conversation

**Case study** · sole engineer · October 2026 – present · **in development** · Python / FastAPI / PostgreSQL / React

Customer Desk is the sales-conversation platform I am building for a UAE car-rental group whose sales run on
WhatsApp (through respond.io). Its job is simple to say and hard to do: **for every enquiry, tell the truth** — who
the person is, whether they were a real lead, whether they rented, what we did, and why deals were lost.

> This repository is a write-up plus a small clean-room demo. The production code belongs to my employer and is not
> published; the employer is not named; every number below was measured from the production repository or a dated
> internal report. The system is in development and is described as such.

---

## The goal

The sales manager's brief had twenty points. In plain words:

1. The **true outcome** of every WhatsApp enquiry, and the **lost deals** with their cause.
2. A **case desk** for customers already renting (delivery, deposit, fines, extensions) with an owner, deadlines and
   an escalation ladder: salesperson → team lead → department head → management.
3. **Objection coaching** built from the replies that actually won deals.
4. **Fair scorecards** for salespeople and teams — credit follows who really wrote.
5. A **customer card** that includes what the person did on the website before they ever wrote to us.

## The hard part: what counts as "won"?

The first version settled deals from every signal it could find: sales sheets, delivery templates, CRM stages. The
numbers looked good and were partly wrong. So the system was rebuilt around one rule:

> **Only an ERP contract proves a rental. Everything else is a claim, shown as a claim.**

- A deal is **won** when the linked customer has a hire or booking contract from one day before the enquiry to 14
  days after it (or within 3 days of the date they asked for).
- It is **lost** only when the ERP data is fresh past that window; otherwise it is **pending** — never guessed.
- Each lead level (enquiry → engaged → qualified → booked → rented) stores the message or contract that proved it.
  No AI is involved in deciding any of this.
- Sheets, templates and CRM stages are kept next to each deal as **evidence**, with whether they agree with the ERP.
- Contradictions go to a **verification queue** (a claimed win with no contract, a contract on a deal marked "not a
  lead", a win resting on a weak link…). A reviewer's decision is audited and never silently rewrites the outcome.
- Every number the API serves carries its **proof**: source, as-of time, coverage, and the deal ids behind it.

## What the rebuild found

| What | Result | When |
|---|---|---|
| History re-settled from the ERP | **36,250 deals** for **29,451 contacts** | 26 Nov 2026 |
| Rental contracts linked to the conversation that produced them | **93%** (561 of 605 contracts since 13 Oct) | 26 Nov 2026 |
| Deals that sheet or template signals had counted as "won" with no contract behind them | **227**, removed | 26 Nov 2026 |
| How far each claim source agrees with the ERP | delivery log **97.4%** · delivery templates **95.1%** · CRM lifecycle 74.8% · sales sheet 72.7% | all history, 26 Nov 2026 |

The last row is the useful one: it says which signals the team can trust when the ERP is late, and which they cannot.

## AI — built, governed, and deliberately paused

Deal analysis (loss reason from a 12-code taxonomy, objections scored on a 6-criterion rubric, satisfaction,
qualification, dialect and tone checks) and weekly coaching cards run on `gpt-5-mini` through one gateway:

- JSON-only answers, validated, and every finding cites the message ids it rests on;
- Emirates ID numbers, e-mails and any long number are masked before anything reaches the model;
- hard daily and monthly spend caps, a per-call reserve so parallel calls cannot overrun, a cost ledger per model and
  purpose — measured at about **USD 0.015 per deal analysed**;
- a blind human spot check of the model's dialect verdicts, scored with Cohen's kappa.

In November 2026 I **switched the AI off** while the truth layer was rebuilt: an AI that explains why a deal was lost
is only as good as the knowledge that it was lost. It returns as a separate study on verified data, with a gold set
first.

## Next phase (in progress)

Preparing training data from the group's archive of sales conversations — about **2.4 million messages** since 2022 —
for a multilingual AI sales assistant that answers customers reliably. The archive has been collected; the
training-data pipeline (cleaning, masking, labelling, an evaluation set) is the next step.

## Architecture

```mermaid
flowchart LR
  RIO[respond.io API v2<br/>+ webhook doorbell] --> ID[Identity links]
  ERP[ERP<br/>read-only, behind a port] --> ID
  GA[GA4 / BigQuery<br/>website journeys] --> ID
  SH[Sales sheets<br/>read-only] --> EV
  ID --> DEALS[Deals]
  DEALS --> TRUTH[Truth layer<br/>outcome = ERP contract]
  EV[Evidence<br/>claims vs ERP] --> TRUTH
  TRUTH --> VQ[Verification queue]
  TRUTH --> API[API v2<br/>every number with proof]
  API --> UI[React UI<br/>Arabic RTL + English]
  API --> SVC[Read-only service APIs<br/>pricing & fleet systems]
  AI[AI gateway<br/>masked · capped · paused] -.-> DEALS
```

- **FastAPI + asyncpg + PostgreSQL**, 23 scheduled jobs, React 19 + Vite + TanStack Query, Arabic RTL and English.
- **respond.io ingestion** with one shared rate limiter, a resumable full backfill, and a webhook "doorbell": an
  unsigned event only triggers a re-read, it is never trusted as data.
- **The ERP behind a port** (`ErpSource`): when the company changed ERP in October 2026, a new adapter was added and
  the deal logic did not change.
- **Read-only service APIs** feed the pricing system (what customers asked for, car by car) and the fleet system.

**Codebase** (28 Nov 2026): 89 API routes · 67 tables · 23 scheduled jobs · **388 tests** · 30 screens · ~56K lines ·
158 commits.

## Demo in this repo

[`demo/`](demo) is a clean-room, standard-library-only Python re-implementation of the truth layer on synthetic
deals: outcome settlement from contracts, pending vs lost, lead levels with proof, claims as evidence, the
verification queue, and metrics that carry their proof.

```bash
cd demo
python -m unittest -v      # Python 3.10+, no install
python run_demo.py
```

## My role

Sole engineer: requirements with the sales manager, data model, ingestion, the truth rules, AI governance, API, UI
and tests. Built with Claude Code as an AI pair programmer, with tests and data audits as the gate for every change.

---

Hamza Alaedi · [LinkedIn](https://www.linkedin.com/in/hamza-alaedi) · [GitHub](https://github.com/hamza-alaedi)
