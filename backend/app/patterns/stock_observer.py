"""Low-Stock Alert Observer.

DESIGN PATTERN: Observer (Behavioral)
Problem Solved: Decouples stock deduction during sales from downstream reactions such as
generating low-stock alerts, logging, or triggering restock notifications.
"""

from abc import ABC, abstractmethod
from typing import List, Optional


# DESIGN PATTERN: Observer (Behavioral) - Observer interface
class StockObserver(ABC):
    """Abstract Observer notified when a medicine's stock level changes."""

    @abstractmethod
    def on_stock_updated(
        self, medicine_name: str, remaining_qty: int, threshold: int
    ) -> Optional[str]:
        """Handle stock update and optionally return an alert message."""


# DESIGN PATTERN: Observer (Behavioral) - Concrete Observer
class LowStockAlertObserver(StockObserver):
    """Concrete Observer that emits an alert when stock falls at or below threshold."""

    def on_stock_updated(
        self, medicine_name: str, remaining_qty: int, threshold: int
    ) -> Optional[str]:
        if remaining_qty <= threshold:
            return (
                f"LOW STOCK ALERT: '{medicine_name}' has {remaining_qty} units left "
                f"(threshold: {threshold}). Consider restocking."
            )
        return None


# DESIGN PATTERN: Observer (Behavioral) - Subject
class StockSubject:
    """Subject that maintains observers and notifies them on stock changes."""

    def __init__(self) -> None:
        self._observers: List[StockObserver] = []

    def attach(self, observer: StockObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: StockObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(
        self, medicine_name: str, remaining_qty: int, threshold: int
    ) -> List[str]:
        alerts: List[str] = []
        for observer in self._observers:
            msg = observer.on_stock_updated(medicine_name, remaining_qty, threshold)
            if msg:
                alerts.append(msg)
        return alerts

