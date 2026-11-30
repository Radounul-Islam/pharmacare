"""Billing Calculation Decorators.

DESIGN PATTERN: Decorator (Structural)
Problem Solved: Allows dynamic, composable addition of pricing rules (such as discounts
and taxes) onto a base medicine bill without modifying the base billing class or creating
an explosion of subclasses (e.g., DiscountedTaxedBill, TaxExemptDiscountedBill).
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class BillBreakdown:
    subtotal: float
    discount_amount: float
    tax_amount: float
    total_amount: float


# DESIGN PATTERN: Decorator (Structural) - Component interface
class BillCalculator(ABC):
    """Abstract Component defining the billing calculation interface."""

    @abstractmethod
    def calculate(self) -> BillBreakdown:
        """Compute and return the bill breakdown."""


# DESIGN PATTERN: Decorator (Structural) - Concrete Component
class BaseBillCalculator(BillCalculator):
    """Concrete Component computing the raw subtotal from line items."""

    def __init__(self, subtotal: float) -> None:
        if subtotal < 0:
            raise ValueError("Subtotal cannot be negative")
        self._subtotal = round(subtotal, 2)

    def calculate(self) -> BillBreakdown:
        return BillBreakdown(
            subtotal=self._subtotal,
            discount_amount=0.0,
            tax_amount=0.0,
            total_amount=self._subtotal,
        )


# DESIGN PATTERN: Decorator (Structural) - Base Decorator
class BillDecorator(BillCalculator):
    """Base Decorator wrapping a BillCalculator component."""

    def __init__(self, wrapped: BillCalculator) -> None:
        self._wrapped = wrapped

    def calculate(self) -> BillBreakdown:
        return self._wrapped.calculate()


# DESIGN PATTERN: Decorator (Structural) - Concrete Decorator A
class DiscountDecorator(BillDecorator):
    """Applies a percentage discount to the current total."""

    def __init__(self, wrapped: BillCalculator, discount_percent: float) -> None:
        super().__init__(wrapped)
        if not 0 <= discount_percent <= 100:
            raise ValueError("Discount percent must be between 0 and 100")
        self._discount_percent = discount_percent

    def calculate(self) -> BillBreakdown:
        base = super().calculate()
        discount = round(base.total_amount * (self._discount_percent / 100.0), 2)
        new_total = round(max(0.0, base.total_amount - discount), 2)
        return BillBreakdown(
            subtotal=base.subtotal,
            discount_amount=round(base.discount_amount + discount, 2),
            tax_amount=base.tax_amount,
            total_amount=new_total,
        )


# DESIGN PATTERN: Decorator (Structural) - Concrete Decorator B
class TaxDecorator(BillDecorator):
    """Applies a percentage tax to the current total."""

    def __init__(self, wrapped: BillCalculator, tax_percent: float) -> None:
        super().__init__(wrapped)
        if not 0 <= tax_percent <= 100:
            raise ValueError("Tax percent must be between 0 and 100")
        self._tax_percent = tax_percent

    def calculate(self) -> BillBreakdown:
        base = super().calculate()
        tax = round(base.total_amount * (self._tax_percent / 100.0), 2)
        new_total = round(base.total_amount + tax, 2)
        return BillBreakdown(
            subtotal=base.subtotal,
            discount_amount=base.discount_amount,
            tax_amount=round(base.tax_amount + tax, 2),
            total_amount=new_total,
        )

