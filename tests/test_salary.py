from decimal import Decimal
import pytest

from app.models.salary_calculator import SalaryCalculator


@pytest.mark.parametrize("gross,grade", [
    (149999.99, "A"), (150000, "A+"), (100000, "A"),
    (99999.99, "B"), (75000, "B"), (74999.99, "C"),
    (45000, "C"), (44999.99, "D"), (25000, "D"),
    (24999.99, "E"), (0, "E"),
])
def test_salary_grade_boundaries(gross, grade):
    assert SalaryCalculator.grade_for(gross) == grade


def test_salary_calculation_uses_decimal_arithmetic():
    result = SalaryCalculator.calculate(50000, 10000, 5000, 2500, 3000)
    assert result["gross"] == Decimal("67500.00")
    assert result["net"] == Decimal("64500.00")
    assert result["grade"] == "C"


def test_increment_calculation():
    amount, percentage = SalaryCalculator.increment(50000, 55000)
    assert amount == Decimal("5000.00")
    assert percentage == Decimal("10.00")
