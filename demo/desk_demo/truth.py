"""The truth layer: settle sales enquiries from closed-deal records (contracts), keep everything else as evidence, queue contradictions.

Clean-room demo for the Sales-Conversation Dataset case study. Synthetic data only.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

WIN_BEFORE = timedelta(days=1)       # a contract may start the day before the enquiry
WIN_AFTER = timedelta(days=14)       # ...or up to 14 days after it
WANTED_GRACE = timedelta(days=3)     # ...or within 3 days of the date the customer asked for

LEVELS = ("enquiry", "engaged", "qualified", "booked", "rented")


@dataclass(frozen=True)
class Message:
    msg_id: str
    sender: str            # "customer" or "staff"
    day: date
    text: str


@dataclass(frozen=True)
class Contract:
    contract_id: str
    customer_id: str
    kind: str              # "hire" or "booking"
    start: date


@dataclass(frozen=True)
class Claim:
    source: str            # e.g. "sales_sheet", "delivery_log", "crm_stage"
    says: str              # "won" or "lost"


@dataclass
class Deal:
    deal_id: str
    customer_id: str
    opened: date
    messages: list[Message]
    wanted_date: date | None = None
    claims: list[Claim] = field(default_factory=list)


@dataclass
class Settlement:
    deal_id: str
    outcome: str                         # won, lost, pending, not_a_lead
    proof: str | None                    # contract id or None
    level: str
    level_proof: dict[str, str]          # level -> message/contract id that proved it
    evidence: list[tuple[str, str, bool]]  # (source, says, agrees_with_record)
    flags: list[str] = field(default_factory=list)


def in_window(deal: Deal, c: Contract) -> bool:
    if deal.opened - WIN_BEFORE <= c.start <= deal.opened + WIN_AFTER:
        return True
    return deal.wanted_date is not None and abs((c.start - deal.wanted_date).days) <= WANTED_GRACE.days


def lead_levels(deal: Deal, contract: Contract | None) -> tuple[str, dict[str, str]]:
    """Walk the levels; each one needs a concrete message or contract that proves it. No model involved."""
    proof: dict[str, str] = {}
    customer = [m for m in deal.messages if m.sender == "customer"]
    staff = [m for m in deal.messages if m.sender == "staff"]
    if customer:
        proof["enquiry"] = customer[0].msg_id
    if customer and staff and len(customer) >= 2:
        proof["engaged"] = customer[1].msg_id
    quote = next((m for m in staff if "/day" in m.text or "price" in m.text.lower()), None)  # a person's price quote
    if "engaged" in proof and (quote or deal.wanted_date):
        proof["qualified"] = quote.msg_id if quote else "wanted_date"
    if contract and contract.kind == "booking":
        proof["booked"] = contract.contract_id
    if contract and contract.kind == "hire":
        proof["booked"] = proof.get("booked", contract.contract_id)
        proof["rented"] = contract.contract_id
    level = max(proof, key=LEVELS.index) if proof else "enquiry"
    return level, proof


def settle(deal: Deal, contracts: list[Contract], outcomes_fresh_until: date) -> Settlement:
    """Outcome from contracts only. Lost needs fresh outcome data past the window; otherwise pending."""
    mine = sorted((c for c in contracts if c.customer_id == deal.customer_id and in_window(deal, c)), key=lambda c: c.start)
    contract = mine[0] if mine else None
    customer_wrote = any(m.sender == "customer" for m in deal.messages)

    if contract:
        outcome = "won"
    elif not customer_wrote:
        outcome = "not_a_lead"                       # we wrote, they never answered
    elif outcomes_fresh_until >= deal.opened + WIN_AFTER:
        outcome = "lost"
    else:
        outcome = "pending"                          # the outcome data has not caught up: unknown, not lost

    level, level_proof = lead_levels(deal, contract)
    record_says = "won" if contract else ("lost" if outcome == "lost" else None)
    evidence = [(c.source, c.says, record_says is not None and c.says == record_says) for c in deal.claims]
    s = Settlement(deal.deal_id, outcome, contract.contract_id if contract else None, level, level_proof, evidence)
    s.flags = verification_flags(deal, s)
    return s


def verification_flags(deal: Deal, s: Settlement) -> list[str]:
    """Contradictions a person must look at. The code never decides who is wrong."""
    flags = []
    if s.outcome != "won" and any(c.says == "won" for c in deal.claims):
        flags.append("claim_won_without_contract")
    if s.outcome == "won" and any(c.says == "lost" for c in deal.claims):
        flags.append("contract_but_claim_lost")
    if s.outcome == "won" and "engaged" not in s.level_proof:
        flags.append("won_on_a_weak_link")
    return flags


@dataclass(frozen=True)
class Metric:
    """A number that carries its proof."""
    value: float
    source: str
    as_of: date
    coverage: float          # share of deals the number could be computed for
    sample_ids: tuple[str, ...]


def win_rate(settlements: list[Settlement], as_of: date, sample: int = 3) -> Metric:
    decided = [s for s in settlements if s.outcome in ("won", "lost")]
    won = [s for s in decided if s.outcome == "won"]
    leads = [s for s in settlements if s.outcome != "not_a_lead"]
    value = len(won) / len(decided) if decided else 0.0
    coverage = len(decided) / len(leads) if leads else 0.0
    return Metric(round(value, 4), "closed-deal records (won) / fresh outcome windows (lost)", as_of, round(coverage, 4),
                  tuple(s.deal_id for s in won[:sample]))
