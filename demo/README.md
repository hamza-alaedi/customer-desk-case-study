# Demo — the truth layer

A clean-room, standard-library-only Python re-implementation of the Sales-Conversation Dataset truth layer, written for this case
study. Six synthetic deals (`desk_demo/synthetic.py`), each built to show one rule. No real customer, message or
contract.

```bash
python -m unittest -v    # 11 tests, Python 3.10+, no install
python run_demo.py
```

```
deal     outcome     proof   level      evidence
deal-01  won         C-1001  rented     -
deal-02  lost        -       qualified  sales_sheet says won (disagrees)
deal-03  lost        -       qualified  -
deal-04  not_a_lead  -       enquiry    -
deal-05  won         C-1002  booked     delivery_log says won (agrees)
deal-06  won         C-1003  rented     crm_stage says lost (disagrees)

Verification queue
  deal-02: claim_won_without_contract
  deal-06: contract_but_claim_lost

Win rate 60%  (source: closed-deal records (won) / fresh outcome windows (lost); as of 2026-11-30; coverage 100%; e.g. deal-01, deal-05, deal-06)
```

## The rules (`desk_demo/truth.py`)

| Rule | Where |
|---|---|
| **Won** only with a closed-deal record (a hire or booking contract) from 1 day before to 14 days after the enquiry, or within 3 days of the date asked for | `in_window`, `settle` |
| **Lost** only when the deal-outcome data is fresh past the window; otherwise **pending** | `settle` |
| We wrote and the person never answered → **not a lead** | `settle` |
| Each lead level (enquiry → engaged → qualified → booked → rented) stores the message or record that proved it; no model involved | `lead_levels` |
| Sheets, templates and CRM stages are **evidence**, marked as agreeing or not with the deal-outcome records | `settle` |
| Contradictions go to a **verification queue**; code never decides who is wrong | `verification_flags` |
| A metric carries its **proof**: source, as-of date, coverage, sample deal ids. Pending deals lower the coverage, never the rate | `win_rate` |
