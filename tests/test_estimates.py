import unittest
from decimal import Decimal

from published import daily_minutes, estimates


class PublishedExamples(unittest.TestCase):
    def test_clock_time_and_weekly_hours_are_distinct(self):
        self.assertEqual(daily_minutes("1:30", "h:mm/day"), 90)
        self.assertEqual(daily_minutes("1.30", "h/day"), 78)
        self.assertEqual(daily_minutes("10.50", "h/week"), 90)

    def test_direction_units_and_universe(self):
        rows = {(r["source"], r["activity"]): r for r in estimates()}
        expected = [
            ("in98", "Sleep", "-7.2", "population"),
            ("in24", "Domestic work", "212", "population"),
            ("in24", "Employment", "-216", "population"),
            ("in24", "Unpaid caregiving", "34", "population"),
            ("bd21", "Religious practice", "24.9", "population"),
            ("pk07", "Socializing", "8", "participants"),
            ("us24", "Sleep", "9", "population"),
            ("uk14", "Socializing", "11", "population"),
        ]
        for source, activity, gap, denominator in expected:
            with self.subTest(source=source, activity=activity):
                row = rows[source, activity]
                self.assertAlmostEqual(row["gap_min"], Decimal(gap))
                self.assertEqual(row["denominator"], denominator)
