"""
Testy - Konfiguracja pytest
Globalne fixture'y i konfiguracja testów
"""

import pytest

from autocross_engine.core.domain import Part, PartNotFoundError


class FakePartRepository:
    """
    Fake implementacja PartRepositoryProtocol
    Przechowuje dane w pamięci RAM - idealna do testów jednostkowych
    """
    
    def __init__(self):
        """Inicjalizuje fake repozytorium z przykładowymi danymi"""
        self._parts: dict[str, Part] = {}
        self._substitutes: dict[str, list[str]] = {}
        self._seed_data()
    
    def _seed_data(self):
        """Dodaje przykładowe dane do fake repozytorium"""
        # Oryginalna część
        part1 = Part(
            part_number="P001",
            name="Filtr oleju",
            category="silnik",
            manufacturer="BOSCH",
            price=45.99,
            stock_quantity=100,
            compatible_models=["BMW 320i (2020)", "BMW 330i (2020)"],
        )
        self._parts["P001"] = part1
        
        # Zamiennik 1
        part2 = Part(
            part_number="P002",
            name="Filtr oleju (generyczny)",
            category="silnik",
            manufacturer="MANN",
            price=35.50,
            stock_quantity=150,
            compatible_models=["BMW 320i (2020)", "BMW 330i (2020)"],
        )
        self._parts["P002"] = part2
        
        # Zamiennik 2
        part3 = Part(
            part_number="P003",
            name="Filtr oleju premium",
            category="silnik",
            manufacturer="MAHLE",
            price=55.99,
            stock_quantity=50,
            compatible_models=["BMW 320i (2020)", "BMW 330i (2020)"],
        )
        self._parts["P003"] = part3
        
        # Relacje zamiany
        self._substitutes["P001"] = ["P002", "P003"]
        
        # Inne części
        part4 = Part(
            part_number="P004",
            name="Świeca zapłonowa",
            category="silnik",
            manufacturer="NGK",
            price=15.99,
            stock_quantity=200,
            compatible_models=["BMW 320i (2020)"],
        )
        self._parts["P004"] = part4
        
        part5 = Part(
            part_number="P005",
            name="Filtr powietrza",
            category="silnik",
            manufacturer="BOSCH",
            price=25.00,
            stock_quantity=120,
            compatible_models=["BMW 320i (2020)", "BMW 330i (2020)"],
        )
        self._parts["P005"] = part5
    
    async def get_by_number(self, part_number: str) -> Part:
        """Pobiera część po numerze"""
        if part_number not in self._parts:
            raise PartNotFoundError(part_number)
        return self._parts[part_number]
    
    async def get_substitutes(self, part_number: str) -> list[Part]:
        """Pobiera listę zamienników"""
        if part_number not in self._substitutes:
            return []
        
        substitute_numbers = self._substitutes[part_number]
        return [self._parts[num] for num in substitute_numbers if num in self._parts]
    
    async def search_by_category(self, category: str) -> list[Part]:
        """Wyszukuje części po kategorii"""
        return [
            part for part in self._parts.values()
            if part.category == category
        ]
    
    async def save(self, part: Part) -> Part:
        """Zapisuje część w fake repozytorium"""
        self._parts[part.part_number] = part
        return part


@pytest.fixture
def fake_part_repository() -> FakePartRepository:
    """
    Fixture - dostarcza fake repozytorium dla testów
    
    Returns:
        FakePartRepository z przykładowymi danymi
    """
    return FakePartRepository()

