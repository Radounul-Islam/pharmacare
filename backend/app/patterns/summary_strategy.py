"""Sales Summary Strategies.

DESIGN PATTERN: Strategy (Behavioral)
Problem Solved: Encapsulates the time-window filtering logic for Day, Week, and Month
sales summaries into interchangeable strategy objects so the analytics service can switch
reporting periods cleanly without hardcoded conditional branches.
"""

from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone
from app.models.schemas import SummaryPeriod


# DESIGN PATTERN: Strategy (Behavioral) - Strategy interface
class SalesSummaryStrategy(ABC):
    """Abstract Strategy for computing the start timestamp of a reporting period."""

    @abstractmethod
    def get_start_datetime(self, reference: datetime | None = None) -> datetime:
        """Return the UTC start datetime for filtering Bill.created_at."""

    @abstractmethod
    def period(self) -> SummaryPeriod:
        """Return the corresponding SummaryPeriod enum."""


# DESIGN PATTERN: Strategy (Behavioral) - Concrete Strategy (Day)
class DailySummaryStrategy(SalesSummaryStrategy):
    def get_start_datetime(self, reference: datetime | None = None) -> datetime:
        now = reference or datetime.now(timezone.utc)
        return now.replace(hour=0, minute=0, second=0, microsecond=0)

    def period(self) -> SummaryPeriod:
        return SummaryPeriod.DAY


# DESIGN PATTERN: Strategy (Behavioral) - Concrete Strategy (Week)
class WeeklySummaryStrategy(SalesSummaryStrategy):
    def get_start_datetime(self, reference: datetime | None = None) -> datetime:
        now = reference or datetime.now(timezone.utc)
        return now - timedelta(days=7)

    def period(self) -> SummaryPeriod:
        return SummaryPeriod.WEEK


# DESIGN PATTERN: Strategy (Behavioral) - Concrete Strategy (Month)
class MonthlySummaryStrategy(SalesSummaryStrategy):
    def get_start_datetime(self, reference: datetime | None = None) -> datetime:
        now = reference or datetime.now(timezone.utc)
        return now - timedelta(days=30)

    def period(self) -> SummaryPeriod:
        return SummaryPeriod.MONTH


# DESIGN PATTERN: Strategy (Behavioral) - Context
class SalesSummaryContext:
    """Context that resolves and delegates to the active SalesSummaryStrategy."""

    _strategies: dict[SummaryPeriod, SalesSummaryStrategy] = {
        SummaryPeriod.DAY: DailySummaryStrategy(),
        SummaryPeriod.WEEK: WeeklySummaryStrategy(),
        SummaryPeriod.MONTH: MonthlySummaryStrategy(),
    }

    @classmethod
    def get_strategy(cls, period: SummaryPeriod) -> SalesSummaryStrategy:
        strategy = cls._strategies.get(period)
        if strategy is None:
            raise ValueError(f"Unsupported summary period: {period}")
        return strategy
