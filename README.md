# Sales-Conversation Dataset

**Case study** · independent, ongoing (Oct 2026 – present) · Python / PostgreSQL / OpenAI

My own ongoing project: building a **clean, verified, privacy-safe dataset from sales conversations to train
multilingual (Arabic/English) customer-facing AI models**. The data was gathered from several sources. The project
starts from one principle: a model trained on wrong labels learns the wrong lesson, so the data has to tell the truth
before any model sees it.

> This repository is a write-up plus a small clean-room demo on synthetic data. The dataset itself is private and is
> not published; every number below is dated.

---

## The goal

1. **Verified outcomes.** Every enquiry carries the outcome that really happened, proved by a closed-deal record, not
   by a salesperson's note or a CRM stage.
2. **A clean dataset.** The full conversation archive, de-duplicated and stripped of system and template noise.
3. **Privacy first.** Phone numbers, e-mails, IDs, long numbers and links are masked before any model sees a message.
4. **A training format.** Conversations in a training format with labels, ready for training and evaluating
   customer-facing models (the goal of Step 2, in progress).

## Step 1: a verified data foundation

The first version settled outcomes from every signal it could find: sales sheets, delivery templates, CRM stages. The
numbers looked good and were partly wrong. So the foundation was rebuilt around one rule:

> **Only a closed-deal record proves an outcome. Everything else is a claim, shown as a claim.**

- An enquiry is **won** when the linked customer has a closed-deal record (a hire or a booking) from one day before
  the enquiry to 14 days after it (or within 3 days of the date they asked for).
- It is settled as **not won** only when the deal-outcome records are known to be fresh past that window; otherwise
  it is **pending**, never guessed.
- Each lead level (enquiry → engaged → qualified → booked → rented) stores the message or record that proved it.
  No AI is involved in deciding any of this.
- Sheets, templates and CRM stages are kept next to each enquiry as **evidence**, with whether they agree with the
  deal-outcome records.
- Contradictions go to a **verification queue**. A reviewer's decision is audited and never silently rewrites the
  outcome.
- Every number carries its **proof**: source, as-of time, coverage, and the ids behind it.

| What the foundation found | Result | When |
|---|---|---|
| History re-settled from the deal-outcome records | **36,250 deals** for **29,451 contacts** | 26 Nov 2026 |
| Recent closed deals linked to the conversation that produced them | **93%** (561 of 605 closed deals since 13 Oct) | 26 Nov 2026 |
| Deals that sheet or template signals had counted as "won" with no closed-deal record behind them | **227**, caught | 26 Nov 2026 |
| How far each claim source agrees with the deal-outcome records | delivery log **97.4%** · delivery templates **95.1%** · CRM lifecycle 74.8% · sales sheet 72.7% | all history, 26 Nov 2026 |

The last row decides which signals can be trusted as labels and which cannot.

## Step 2: the training dataset (in progress)

Done so far:

- **Collected and verified** the archive: about **2.4 million messages** in about **36,000 conversations**,
  2022 to 2026.
- **Cleaned and de-duplicated** it, and removed system and template messages that would teach a model nothing.
- **Masked personal data** (phone numbers, e-mails, IDs, long numbers, links) before any model sees the text.
- **Converted** the conversations to a training format; labelling is under way, with outcomes taken from the verified
  foundation rather than from claims.

Next: a held-out evaluation set, then training and evaluating the first customer-facing models on it.

## An earlier LLM analysis pass, governed

An earlier pass read each conversation with `gpt-5-mini` (structured findings, each citing the message ids it rested
on) through one gateway: JSON-only validated answers, personal data masked before the model, hard daily and monthly
spend caps with a per-call reserve, and a cost ledger per model and purpose, at about **USD 0.015 per deal
analysed**. It was switched off in November 2026: an analysis is only as good as the outcomes under it, so the effort
went into making the data itself trustworthy first.

## Architecture

```mermaid
flowchart LR
  MSG[Messaging-platform API<br/>+ webhook doorbell] --> ID[Identity links]
  REC[Deal-outcome records<br/>read-only, behind a port] --> ID
  SH[Sales sheets<br/>read-only] --> EV
  ID --> DEALS[Enquiries]
  DEALS --> TRUTH[Verified outcomes<br/>outcome = closed-deal record]
  EV[Evidence<br/>claims vs records] --> TRUTH
  TRUTH --> VQ[Verification queue]
  TRUTH --> DS[Training dataset<br/>clean · de-duplicated · masked · labelled]
```

- **Python + PostgreSQL**, scheduled jobs.
- **Message ingestion** with one shared rate limiter, a resumable full backfill, and a webhook "doorbell": an
  unsigned event only triggers a re-read, it is never trusted as data.
- **The deal-outcome records behind a port**: a new source is a new adapter, and nothing downstream changes.

## Demo in this repo

[`demo/`](demo) is a clean-room, standard-library-only Python re-implementation of the verified-outcome layer on
synthetic data: settlement from closed-deal records, pending vs settled, lead levels with proof, claims as evidence,
the verification queue, and metrics that carry their proof. These are exactly the rules that decide which labels are
safe to train on.

```bash
cd demo
python -m unittest -v      # Python 3.10+, no install
python run_demo.py
```

## My role

Everything: data model, ingestion, the outcome rules, privacy and cost controls, the dataset pipeline and tests.
Built with AI coding agents under my own design, review and testing.

---

Hamza Alaedi · [LinkedIn](https://www.linkedin.com/in/hamza-alaedi) · [GitHub](https://github.com/hamza-alaedi) ·
[This repository](https://github.com/hamza-alaedi/sales-conversation-dataset)
