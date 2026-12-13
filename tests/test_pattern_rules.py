import unittest
from datetime import datetime

from BusinessLogic.vwappiercing_options.Logic.pattern_rules import (
    candle_close_time,
    has_closed_at_or_after,
    is_reclaimed,
)
from DataTypes.defines import CLOSE_PRICE, OPEN_PRICE


class CandleCloseTimeTests(unittest.TestCase):
    def test_candle_close_time_accepts_timezone_suffix(self):
        self.assertEqual(
            candle_close_time("2026-11-09 11:10:00+05:30", 5),
            datetime(2026, 11, 9, 11, 15),
        )

    def test_has_closed_at_or_after_accepts_timezone_suffix(self):
        self.assertTrue(
            has_closed_at_or_after(
                "2026-11-09 11:10:00+05:30",
                5,
                "2026-11-09 11:05:00+05:30",
                5,
            )
        )

    def test_has_closed_at_or_after_accepts_mixed_timestamp_formats(self):
        self.assertTrue(
            has_closed_at_or_after(
                "2026-11-09 11:10:00+05:30",
                5,
                "2026-11-09 11:14:00",
                1,
            )
        )


class ReclaimRuleTests(unittest.TestCase):
    def test_reclaim_requires_three_point_gap_from_vwap(self):
        self.assertTrue(is_reclaimed({OPEN_PRICE: 97.0, CLOSE_PRICE: 97.0}, 100.0, "BUY"))
        self.assertFalse(is_reclaimed({OPEN_PRICE: 97.01, CLOSE_PRICE: 97.0}, 100.0, "BUY"))
        self.assertFalse(is_reclaimed({OPEN_PRICE: 97.0, CLOSE_PRICE: 97.01}, 100.0, "BUY"))
        self.assertTrue(is_reclaimed({OPEN_PRICE: 103.0, CLOSE_PRICE: 103.0}, 100.0, "SELL"))
        self.assertFalse(is_reclaimed({OPEN_PRICE: 102.99, CLOSE_PRICE: 103.0}, 100.0, "SELL"))
        self.assertFalse(is_reclaimed({OPEN_PRICE: 103.0, CLOSE_PRICE: 102.99}, 100.0, "SELL"))


if __name__ == "__main__":
    unittest.main()
