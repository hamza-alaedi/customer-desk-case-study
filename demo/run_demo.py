"""Settle six synthetic deals and print outcomes, proof, evidence, the verification queue and a metric with proof."""
from desk_demo.synthetic import CONTRACTS, DEALS, OUTCOMES_FRESH_UNTIL
from desk_demo.truth import settle, win_rate

settled = [settle(d, CONTRACTS, OUTCOMES_FRESH_UNTIL) for d in DEALS]

print(f"{'deal':<8} {'outcome':<11} {'proof':<7} {'level':<10} evidence")
for s in settled:
    ev = ", ".join(f"{src} says {says} ({'agrees' if ok else 'disagrees'})" for src, says, ok in s.evidence) or "-"
    print(f"{s.deal_id:<8} {s.outcome:<11} {s.proof or '-':<7} {s.level:<10} {ev}")

print("\nVerification queue")
for s in settled:
    for f in s.flags:
        print(f"  {s.deal_id}: {f}")

m = win_rate(settled, as_of=OUTCOMES_FRESH_UNTIL)
print(f"\nWin rate {m.value:.0%}  (source: {m.source}; as of {m.as_of}; coverage {m.coverage:.0%}; e.g. {', '.join(m.sample_ids)})")
