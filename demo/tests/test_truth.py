import unittest
from dataclasses import replace
from datetime import date

from desk_demo.synthetic import CONTRACTS, DEALS, OUTCOMES_FRESH_UNTIL
from desk_demo.truth import settle, win_rate


def by_id(outcomes_fresh_until=OUTCOMES_FRESH_UNTIL):
    return {d.deal_id: settle(d, CONTRACTS, outcomes_fresh_until) for d in DEALS}


class Outcomes(unittest.TestCase):
    def test_a_contract_in_the_window_proves_a_rental(self):
        s = by_id()["deal-01"]
        self.assertEqual((s.outcome, s.proof, s.level), ("won", "C-1001", "rented"))

    def test_a_claim_is_not_a_rental(self):
        s = by_id()["deal-02"]
        self.assertEqual(s.outcome, "lost")
        self.assertIn("claim_won_without_contract", s.flags)
        self.assertEqual(s.evidence, [("sales_sheet", "won", False)])

    def test_lost_needs_fresh_outcome_data_otherwise_pending(self):
        self.assertEqual(by_id()["deal-03"].outcome, "lost")
        self.assertEqual(by_id(outcomes_fresh_until=date(2026, 11, 10))["deal-03"].outcome, "pending")

    def test_a_contract_far_outside_the_window_does_not_count(self):
        self.assertIsNone(by_id()["deal-03"].proof)

    def test_nobody_answered_is_not_a_lead(self):
        self.assertEqual(by_id()["deal-04"].outcome, "not_a_lead")

    def test_wanted_date_rule(self):
        s = by_id()["deal-05"]
        self.assertEqual((s.outcome, s.level), ("won", "booked"))
        self.assertEqual(s.evidence, [("delivery_log", "won", True)])

    def test_contract_but_claim_lost_is_queued(self):
        self.assertIn("contract_but_claim_lost", by_id()["deal-06"].flags)

    def test_a_win_on_a_weak_link_is_queued(self):
        d = replace(DEALS[0], messages=DEALS[0].messages[:1])  # one customer message, nothing else
        s = settle(d, CONTRACTS, OUTCOMES_FRESH_UNTIL)
        self.assertEqual(s.outcome, "won")
        self.assertIn("won_on_a_weak_link", s.flags)


class LeadLevels(unittest.TestCase):
    def test_every_level_has_its_proof(self):
        s = by_id()["deal-01"]
        self.assertEqual(s.level_proof, {"enquiry": "m1", "engaged": "m3", "qualified": "m2", "booked": "C-1001",
                                         "rented": "C-1001"})


class Metrics(unittest.TestCase):
    def test_win_rate_carries_its_proof(self):
        m = win_rate(list(by_id().values()), as_of=OUTCOMES_FRESH_UNTIL)
        # won: 01, 05, 06 · lost: 02, 03 · not a lead: 04
        self.assertEqual(m.value, 0.6)
        self.assertEqual(m.coverage, 1.0)
        self.assertEqual(m.sample_ids, ("deal-01", "deal-05", "deal-06"))

    def test_pending_lowers_coverage_not_the_rate(self):
        m = win_rate(list(by_id(outcomes_fresh_until=date(2026, 11, 10)).values()), as_of=date(2026, 11, 10))
        self.assertEqual(m.value, 1.0)   # 3 won, 0 lost: the two others are pending, not lost
        self.assertEqual(m.coverage, 0.6)


if __name__ == "__main__":
    unittest.main()
