from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable


class SalaryCalculator:
    CENT = Decimal("0.01")

    @staticmethod
    def money(value: Decimal | float | int | str) -> Decimal:
        return Decimal(str(value)).quantize(SalaryCalculator.CENT, rounding=ROUND_HALF_UP)

    @staticmethod
    def grade_for(gross: Decimal | float | int | str) -> str:
        amount = SalaryCalculator.money(gross)
        if amount >= Decimal("150000"): return "A+"
        if amount >= Decimal("100000"): return "A"
        if amount >= Decimal("75000"): return "B"
        if amount >= Decimal("45000"): return "C"
        if amount >= Decimal("25000"): return "D"
        return "E"

    @classmethod
    def calculate(cls, basic: Decimal | float | int | str,
                  hra: Decimal | float | int | str = 0,
                  allowances: Decimal | float | int | str = 0,
                  incentives: Decimal | float | int | str = 0,
                  deductions: Decimal | float | int | str = 0) -> dict[str, Decimal | str]:
        gross = cls.money(Decimal(str(basic)) + Decimal(str(hra)) + Decimal(str(allowances)) + Decimal(str(incentives)))
        net = cls.money(gross - Decimal(str(deductions)))
        annual_ctc = cls.money(gross * Decimal("12") * Decimal("1.12"))
        return {
            "gross": gross,
            "net": net,
            "annual_ctc": annual_ctc,
            "grade": cls.grade_for(gross),
        }

    @staticmethod
    def increment(current: Decimal | float | int | str,
                  proposed: Decimal | float | int | str) -> tuple[Decimal, Decimal]:
        current_money = SalaryCalculator.money(current)
        proposed_money = SalaryCalculator.money(proposed)
        amount = SalaryCalculator.money(proposed_money - current_money)
        percentage = SalaryCalculator.money(
            amount / current_money * Decimal("100") if current_money else Decimal("0")
        )
        return amount, percentage
