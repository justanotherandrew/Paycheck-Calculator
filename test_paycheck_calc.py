"""
Tests for Paycheck_Calc.py

NOTE: The module-level input() calls in Paycheck_Calc.py prevent clean importing.
Each test class patches builtins.input before importing the module so the script
section does not block test execution.

RECOMMENDED REFACTOR: Wrap the main script block in Paycheck_Calc.py with:
    if __name__ == "__main__":
        ...
This would allow the module to be imported without triggering user prompts and
would eliminate the need for the import-time mock below.
"""

import pytest
from unittest.mock import patch, call

# Patch input() at import time so the module-level script block does not
# block when pytest collects this file.
with patch("builtins.input", return_value="0"):
    import Paycheck_Calc

BASE_RATE = 41.68
DIFFERENTIAL_RATE = 3.0


# ---------------------------------------------------------------------------
# regular_pay
# ---------------------------------------------------------------------------

class TestRegularPay:
    def test_zero_hours(self):
        assert Paycheck_Calc.regular_pay(0) == 0

    def test_full_week(self):
        assert Paycheck_Calc.regular_pay(40) == pytest.approx(40 * BASE_RATE)

    def test_partial_hours(self):
        assert Paycheck_Calc.regular_pay(7.5) == pytest.approx(7.5 * BASE_RATE)

    def test_single_hour(self):
        assert Paycheck_Calc.regular_pay(1) == pytest.approx(BASE_RATE)

    def test_negative_hours_returns_negative_pay(self):
        """Documents current behavior: no validation on negative input."""
        assert Paycheck_Calc.regular_pay(-8) == pytest.approx(-8 * BASE_RATE)

    def test_uses_correct_base_rate(self):
        assert Paycheck_Calc.regular_pay(1) == pytest.approx(41.68)


# ---------------------------------------------------------------------------
# overtime_pay
# ---------------------------------------------------------------------------

class TestOvertimePay:
    def test_zero_hours(self):
        assert Paycheck_Calc.overtime_pay(0) == 0

    def test_ten_hours(self):
        assert Paycheck_Calc.overtime_pay(10) == pytest.approx(10 * BASE_RATE * 1.5)

    def test_partial_hours(self):
        assert Paycheck_Calc.overtime_pay(2.5) == pytest.approx(2.5 * BASE_RATE * 1.5)

    def test_is_1_5x_regular_pay(self):
        """Overtime must be exactly 1.5× regular pay for the same hours."""
        hours = 10
        assert Paycheck_Calc.overtime_pay(hours) == pytest.approx(
            Paycheck_Calc.regular_pay(hours) * 1.5
        )

    def test_greater_than_regular_pay(self):
        hours = 5
        assert Paycheck_Calc.overtime_pay(hours) > Paycheck_Calc.regular_pay(hours)

    def test_negative_hours_returns_negative_pay(self):
        """Documents current behavior: no validation on negative input."""
        assert Paycheck_Calc.overtime_pay(-5) == pytest.approx(-5 * BASE_RATE * 1.5)


# ---------------------------------------------------------------------------
# doubletime_pay
# ---------------------------------------------------------------------------

class TestDoubletimePay:
    def test_zero_hours(self):
        assert Paycheck_Calc.doubletime_pay(0) == 0

    def test_eight_hours(self):
        assert Paycheck_Calc.doubletime_pay(8) == pytest.approx(8 * BASE_RATE * 2)

    def test_partial_hours(self):
        assert Paycheck_Calc.doubletime_pay(3.5) == pytest.approx(3.5 * BASE_RATE * 2)

    def test_is_2x_regular_pay(self):
        """Double-time must be exactly 2× regular pay for the same hours."""
        hours = 8
        assert Paycheck_Calc.doubletime_pay(hours) == pytest.approx(
            Paycheck_Calc.regular_pay(hours) * 2
        )

    def test_greater_than_overtime_pay(self):
        """Double-time rate must exceed overtime rate for any positive hours."""
        hours = 5
        assert Paycheck_Calc.doubletime_pay(hours) > Paycheck_Calc.overtime_pay(hours)

    def test_negative_hours_returns_negative_pay(self):
        """Documents current behavior: no validation on negative input."""
        assert Paycheck_Calc.doubletime_pay(-4) == pytest.approx(-4 * BASE_RATE * 2)


# ---------------------------------------------------------------------------
# differential_pay
# ---------------------------------------------------------------------------

class TestDifferentialPay:
    def test_zero_hours(self):
        assert Paycheck_Calc.differential_pay(0) == 0

    def test_eight_hours(self):
        assert Paycheck_Calc.differential_pay(8) == pytest.approx(8 * DIFFERENTIAL_RATE)

    def test_partial_hours(self):
        assert Paycheck_Calc.differential_pay(4.5) == pytest.approx(4.5 * DIFFERENTIAL_RATE)

    def test_single_hour_equals_rate(self):
        assert Paycheck_Calc.differential_pay(1) == pytest.approx(DIFFERENTIAL_RATE)

    def test_uses_correct_differential_rate(self):
        assert Paycheck_Calc.differential_pay(1) == pytest.approx(3.0)

    def test_negative_hours_returns_negative_pay(self):
        """Documents current behavior: no validation on negative input."""
        assert Paycheck_Calc.differential_pay(-8) == pytest.approx(-8 * DIFFERENTIAL_RATE)


# ---------------------------------------------------------------------------
# Gross pay integration
# ---------------------------------------------------------------------------

class TestGrossPayCalculation:
    """
    These tests verify that combining the four pay functions produces
    correct totals, mirroring what the main script does.
    """

    def _gross(self, regular=0, overtime=0, doubletime=0, differential=0):
        return (
            Paycheck_Calc.regular_pay(regular)
            + Paycheck_Calc.overtime_pay(overtime)
            + Paycheck_Calc.doubletime_pay(doubletime)
            + Paycheck_Calc.differential_pay(differential)
        )

    def test_all_zero_hours_yields_zero(self):
        assert self._gross() == 0

    def test_regular_hours_only(self):
        assert self._gross(regular=40) == pytest.approx(40 * BASE_RATE)

    def test_typical_week_with_overtime(self):
        gross = self._gross(regular=40, overtime=5)
        expected = (40 * BASE_RATE) + (5 * BASE_RATE * 1.5)
        assert gross == pytest.approx(expected)

    def test_all_pay_types_combined(self):
        gross = self._gross(regular=40, overtime=8, doubletime=4, differential=16)
        expected = (
            (40 * BASE_RATE)
            + (8 * BASE_RATE * 1.5)
            + (4 * BASE_RATE * 2)
            + (16 * DIFFERENTIAL_RATE)
        )
        assert gross == pytest.approx(expected)

    def test_gross_pay_known_value(self):
        """
        Regression test with a manually computed expected value.
        40 regular  → 40 × 41.68 = 1667.20
        10 overtime → 10 × 62.52 = 625.20
        Total = 2292.40
        """
        gross = self._gross(regular=40, overtime=10)
        assert round(gross, 2) == 2292.40

    def test_gross_increases_with_more_hours(self):
        assert self._gross(regular=41) > self._gross(regular=40)

    def test_differential_adds_to_gross(self):
        base = self._gross(regular=40)
        with_diff = self._gross(regular=40, differential=8)
        assert with_diff > base
        assert with_diff - base == pytest.approx(8 * DIFFERENTIAL_RATE)


# ---------------------------------------------------------------------------
# Pay rate constants
# ---------------------------------------------------------------------------

class TestConstants:
    def test_base_rate_value(self):
        assert Paycheck_Calc.base_rate == 41.68

    def test_differential_rate_value(self):
        assert Paycheck_Calc.differential_rate == 3.0
