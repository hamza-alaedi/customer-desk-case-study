"""A handful of synthetic deals, each built to show one rule. No real customer, message or contract."""
from datetime import date

from .truth import Claim, Contract, Deal, Message

D = date(2026, 11, 2)


def msgs(*pairs):
    return [Message(f"m{i}", who, D, text) for i, (who, text) in enumerate(pairs, start=1)]


DEALS = [
    # Rented: a real conversation, a price quote, a hire contract 3 days later.
    Deal("deal-01", "cust-01", D, msgs(("customer", "Hi, SUV for next week?"), ("staff", "Yes, price is 250/day"),
                                         ("customer", "Great, book it"))),
    # Sheet says won, but there is no contract: a claim, not a rental -> verification queue.
    Deal("deal-02", "cust-02", D, msgs(("customer", "Need a sedan"), ("staff", "Price 150/day"), ("customer", "ok")),
         claims=[Claim("sales_sheet", "won")]),
    # No contract and the outcome data is fresh past the window: lost.
    Deal("deal-03", "cust-03", D, msgs(("customer", "How much for a month?"), ("staff", "Price 4,000"),
                                         ("customer", "Too expensive"))),
    # We wrote first and the person never answered: not a lead.
    Deal("deal-04", "cust-04", D, msgs(("staff", "Hello! Any car needs this month?"))),
    # A booking made for the date the customer asked for, three weeks out: won through the wanted-date rule.
    Deal("deal-05", "cust-05", D, msgs(("customer", "Car for 25 Nov"), ("staff", "Noted"), ("customer", "Confirm")),
         wanted_date=date(2026, 11, 25), claims=[Claim("delivery_log", "won")]),
    # Won by contract, but a CRM stage says lost: contradiction to review.
    Deal("deal-06", "cust-06", D, msgs(("customer", "Convertible?"), ("staff", "Price 600/day"), ("customer", "Yes")),
         claims=[Claim("crm_stage", "lost")]),
]

CONTRACTS = [
    Contract("C-1001", "cust-01", "hire", date(2026, 11, 5)),
    Contract("C-1002", "cust-05", "booking", date(2026, 11, 24)),
    Contract("C-1003", "cust-06", "hire", date(2026, 11, 3)),
    Contract("C-1004", "cust-03", "hire", date(2026, 12, 20)),  # same customer, far outside the window: not this deal
]

OUTCOMES_FRESH_UNTIL = date(2026, 11, 30)
