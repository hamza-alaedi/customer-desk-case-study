# Sales Conversation Data & Model Training

**Case study** · sole engineer · October – December 2026 · **stopped when my contract ended (9 Dec 2026)** · Python / FastAPI / PostgreSQL / OpenAI

Faster Rent a Car, a UAE car-rental group, runs its sales on WhatsApp (through respond.io). This project turns those conversations into a
**clean, verified, privacy-safe dataset for training multilingual (Arabic/English) customer-facing AI models**, and it
starts from one principle: a model trained on wrong labels learns the wrong lesson, so the data has to tell the truth
before any model sees it.

> This repository is a write-up plus a small clean-room demo. The production code belongs to my employer, Faster Rent a Car, and is not
> published; every number below was measured from the production repository or a dated
> internal report. The work stopped at the data stage when my contract ended on 9 Dec 2026; no model was trained,
> and the project is described as such.

---

## The goal

1. **Verified outcomes.** Every enquiry carries the outcome that really happened, proved by a rental contract, not
   by a salesperson's note or a CRM stage.
2. **A clean dataset.** The full conversation archive, de-duplicated and stripped of system and template noise.
3. **Privacy first.** Phone numbers, e-mails, IDs, long numbers and links are masked before any model sees a message.
4. **A training format.** Conversations in a training format with labels, for training and evaluating customer-facing
   models (the work stopped before this was finished; see Step 2).

## Step 1: a verified data foundation

The first version settled outcomes from every signal it could find: sales sheets, delivery templates, CRM stages. The
numbers looked good and were partly wrong. So the foundation was rebuilt around one rule:

> **Only a rental contract proves a rental. Everything else is a claim, shown as a claim.**

- An enquiry is **won** when the linked customer has a hire or booking contract from one day before the enquiry to
  14 days after it (or within 3 days of the date they asked for).
- It is settled as **not rented** only when the contract data is known to be fresh past that window; otherwise it is
  **pending**, never guessed.
- Each lead level (enquiry → engaged → qualified → booked → rented) stores the message or contract that proved it.
  No AI is involved in deciding any of this.
- Sheets, templates and CRM stages are kept next to each enquiry as **evidence**, with whether they agree with the
  contracts.
- Contradictions go to a **verification queue**. A reviewer's decision is audited and never silently rewrites the
  outcome.
- Every number the API serves carries its **proof**: source, as-of time, coverage, and the ids behind it.

| What the foundation found | Result | When |
|---|---|---|
| History re-settled from the contract system | **36,250 deals** for **29,451 contacts** | 26 Nov 2026 |
| Rental contracts linked to the conversation that produced them | **93%** (561 of 605 contracts since 13 Oct) | 26 Nov 2026 |
| Deals that sheet or template signals had counted as "won" with no contract behind them | **227**, caught | 26 Nov 2026 |
| How far each claim source agrees with the contracts | delivery log **97.4%** · delivery templates **95.1%** · CRM lifecycle 74.8% · sales sheet 72.7% | all history, 26 Nov 2026 |

The last row decides which signals can be trusted as labels and which cannot.

## Step 2: the training dataset (stopped 9 Dec 2026)

- **Collected and verified** the full sales archive: about **2.4 million messages** in about **36,000 conversations**,
  2022 to 2026.
- **Cleaned and de-duplicated** it, and removed system and template messages that would teach a model nothing.
- **Masked personal data** (phone numbers, e-mails, IDs, long numbers, links) before any model sees the text.
- **Converted** the conversations to a training format and started labelling, with outcomes taken from the verified
  foundation rather than from claims.

**Where it stopped:** the work ended with my contract on 9 Dec 2026, at this stage. The planned next steps (a held-out
evaluation set, then training and evaluating the first models) were not started, and no model was trained.

## What came before: an LLM analysis pipeline, governed and paused

An earlier pipeline read each conversation with `gpt-5-mini` (structured findings, each citing the message ids it
rested on) through one gateway: JSON-only validated answers, personal data masked before the model, hard daily and
monthly spend caps with a per-call reserve, and a cost ledger per model and purpose, at about **USD 0.015 per
deal analysed**. It was switched off in November 2026: an analysis is only as good as the outcomes under it,
and the effort moved to making the data itself trustworthy.

## Architecture

```mermaid
flowchart LR
  RIO[respond.io API v2<br/>+ webhook doorbell] --> ID[Identity links]
  ERP[Contract system<br/>read-only, behind a port] --> ID
  SH[Sales sheets<br/>read-only] --> EV
  ID --> DEALS[Enquiries]
  DEALS --> TRUTH[Verified outcomes<br/>outcome = contract]
  EV[Evidence<br/>claims vs contracts] --> TRUTH
  TRUTH --> VQ[Verification queue]
  TRUTH --> DS[Training dataset<br/>clean · de-duplicated · masked · labelled]
  TRUTH --> API[API<br/>every number with proof]
```

- **FastAPI + asyncpg + PostgreSQL**, scheduled jobs, React 19 + Vite, Arabic RTL and English.
- **respond.io ingestion** with one shared rate limiter, a resumable full backfill, and a webhook "doorbell": an
  unsigned event only triggers a re-read, it is never trusted as data.
- **The contract system behind a port** (`ErpSource`): when the company changed ERP in October 2026, a new adapter
  was added and nothing downstream changed.
- **Read-only service APIs** feed the group's pricing and fleet systems.

**Codebase** (28 Nov 2026): 89 API routes · 67 tables · 23 scheduled jobs · **388 tests** · ~56K lines · 158 commits.

## Demo in this repo

[`demo/`](demo) is a clean-room, standard-library-only Python re-implementation of the verified-outcome layer on
synthetic data: settlement from contracts, pending vs settled, lead levels with proof, claims as evidence, the
verification queue, and metrics that carry their proof. These are exactly the rules that decide which labels are
safe to train on.

```bash
cd demo
python -m unittest -v      # Python 3.10+, no install
python run_demo.py
```

## My role

Sole engineer: data model, ingestion, the outcome rules, privacy and cost controls, the dataset pipeline, API and
tests. Built with AI coding agents under my own design, review and testing.

---

Hamza Alaedi · [LinkedIn](https://www.linkedin.com/in/hamza-alaedi) · [GitHub](https://github.com/hamza-alaedi)
