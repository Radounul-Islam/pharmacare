"""Storage Unit Factory.

DESIGN PATTERN: Factory Method (Creational)
Problem Solved: Encapsulates the creation of different storage units (Rack vs Refrigerator)
along with their temperature ranges and medicine compatibility rules, avoiding scattered
if/else conditionals across services and routers.
"""

from abc import ABC, abstractmethod
from app.models.schemas import StorageUnitType


class StorageUnitSpec(ABC):
    """Abstract Product representing a pharmacy storage unit specification."""

    @property
    @abstractmethod
    def unit_type(self) -> StorageUnitType:
        """Return the storage unit type."""

    @property
    @abstractmethod
    def temperature_range(self) -> str:
        """Return the operating temperature range."""

    @abstractmethod
    def can_store(self, requires_refrigeration: bool) -> bool:
        """Validate whether this storage unit can safely hold the medicine."""


class RackSpec(StorageUnitSpec):
    """Concrete Product: Room-temperature pharmacy rack."""

    @property
    def unit_type(self) -> StorageUnitType:
        return StorageUnitType.RACK

    @property
    def temperature_range(self) -> str:
        return "15°C - 25°C (Room Temp)"

    def can_store(self, requires_refrigeration: bool) -> bool:
        return not requires_refrigeration


class RefrigeratorSpec(StorageUnitSpec):
    """Concrete Product: Cold-chain pharmacy refrigerator."""

    @property
    def unit_type(self) -> StorageUnitType:
        return StorageUnitType.REFRIGERATOR

    @property
    def temperature_range(self) -> str:
        return "2°C - 8°C (Cold Chain)"

    def can_store(self, requires_refrigeration: bool) -> bool:
        # Refrigerators are dedicated to cold-chain medicines, though they safely keep 2-8C.
        return True


# DESIGN PATTERN: Factory Method (Creational) - Creator class
class StorageUnitFactory:
    """Factory that instantiates the appropriate StorageUnitSpec for a given unit type."""

    _registry: dict[StorageUnitType, type[StorageUnitSpec]] = {
        StorageUnitType.RACK: RackSpec,
        StorageUnitType.REFRIGERATOR: RefrigeratorSpec,
    }

    @classmethod
    def create_unit(cls, unit_type: StorageUnitType) -> StorageUnitSpec:
        """Create and return a concrete StorageUnitSpec instance."""
        spec_cls = cls._registry.get(unit_type)
        if spec_cls is None:
            raise ValueError(f"Unsupported storage unit type: {unit_type}")
        return spec_cls()

