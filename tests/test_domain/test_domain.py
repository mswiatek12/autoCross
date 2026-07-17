"""
Testy - Testy domenowe (Domain Tests)
Szybkie testy jednostkowe logiki biznesowej bez bazy danych
"""

import pytest

from autocross_engine.core.domain import (
    Part,
    Vehicle,
    CompatibilityEngine,
    SubstitutionAnalyzer,
    PartNotFoundError,
)
from autocross_engine.tests.conftest import FakePartRepository


class MockCompatibilityService:
    """Mock serwisu kompatybilności dla testów"""
    
    async def check_compatibility(self, part: Part, vehicle: Vehicle) -> int:
        """
        Mock - zwraca wynik kompatybilności na podstawie kompatybilnych modeli
        """
        if vehicle.get_full_name() in part.compatible_models:
            return 90  # Wysoka kompatybilność
        return 30  # Niska kompatybilność


class TestPart:
    """Testy dla encji Part"""
    
    def test_part_is_available(self):
        """Test: Sprawdzenie dostępności części"""
        part_available = Part(
            part_number="P001",
            name="Test Part",
            category="test",
            manufacturer="Test",
            price=10.0,
            stock_quantity=5,
        )
        part_unavailable = Part(
            part_number="P002",
            name="Test Part 2",
            category="test",
            manufacturer="Test",
            price=10.0,
            stock_quantity=0,
        )
        
        assert part_available.is_available() is True
        assert part_unavailable.is_available() is False
    
    def test_part_compatible_with_model(self):
        """Test: Sprawdzenie kompatybilności z modelem"""
        part = Part(
            part_number="P001",
            name="Test Part",
            category="test",
            manufacturer="Test",
            price=10.0,
            stock_quantity=5,
            compatible_models=["BMW 320i (2020)"],
        )
        
        assert part.is_compatible_with_model("BMW 320i (2020)") is True
        assert part.is_compatible_with_model("Audi A4 (2020)") is False


class TestVehicle:
    """Testy dla encji Vehicle"""
    
    def test_vehicle_validate_vin(self):
        """Test: Walidacja VIN"""
        vehicle_valid = Vehicle(
            vin="WBABC1234567890XY",
            make="BMW",
            model="320i",
            year=2020,
            engine_type="benzyna",
        )
        vehicle_invalid = Vehicle(
            vin="TOO_SHORT",
            make="BMW",
            model="320i",
            year=2020,
            engine_type="benzyna",
        )
        
        assert vehicle_valid.validate_vin() is True
        assert vehicle_invalid.validate_vin() is False
    
    def test_vehicle_full_name(self):
        """Test: Pełna nazwa pojazdu"""
        vehicle = Vehicle(
            vin="WBABC1234567890XY",
            make="BMW",
            model="320i",
            year=2020,
            engine_type="benzyna",
        )
        
        assert vehicle.get_full_name() == "BMW 320i (2020)"


class TestCompatibilityEngine:
    """Testy dla silnika kompatybilności"""
    
    @pytest.mark.asyncio
    async def test_find_substitutes(self, fake_part_repository: FakePartRepository):
        """Test: Znalezienie zamienników"""
        # Setup
        compatibility_service = MockCompatibilityService()
        engine = CompatibilityEngine(compatibility_service)
        
        original_part = await fake_part_repository.get_by_number("P001")
        candidates = await fake_part_repository.get_substitutes("P001")
        
        vehicle = Vehicle(
            vin="WBABC1234567890XY",
            make="BMW",
            model="320i",
            year=2020,
            engine_type="benzyna",
        )
        
        # Execute
        substitutes = await engine.find_substitutes(
            original_part=original_part,
            vehicle=vehicle,
            candidate_parts=candidates,
        )
        
        # Assert
        assert len(substitutes) > 0
        assert all(s.compatibility_score >= 70 for s in substitutes)
        assert substitutes[0].compatibility_score >= substitutes[-1].compatibility_score
    
    @pytest.mark.asyncio
    async def test_find_substitutes_empty(self, fake_part_repository: FakePartRepository):
        """Test: Brak zamienników dla części bez relacji"""
        # Setup
        compatibility_service = MockCompatibilityService()
        engine = CompatibilityEngine(compatibility_service)
        
        original_part = await fake_part_repository.get_by_number("P004")
        candidates = await fake_part_repository.get_substitutes("P004")
        
        vehicle = Vehicle(
            vin="WBABC1234567890XY",
            make="BMW",
            model="320i",
            year=2020,
            engine_type="benzyna",
        )
        
        # Execute
        substitutes = await engine.find_substitutes(
            original_part=original_part,
            vehicle=vehicle,
            candidate_parts=candidates,
        )
        
        # Assert
        assert len(substitutes) == 0


class TestSubstitutionAnalyzer:
    """Testy dla analizatora zamian"""
    
    def test_calculate_cost_benefit(self):
        """Test: Analiza kosztu i jakości"""
        result = SubstitutionAnalyzer.calculate_cost_benefit(
            original_price=100.0,
            substitute_price=80.0,
            compatibility_score=90,
        )
        
        assert result["savings_percent"] == 20.0
        assert result["value_index"] == 72.0  # 80 * 90 / 100
    
    def test_rank_substitutes_by_compatibility(self, fake_part_repository: FakePartRepository):
        """Test: Sortowanie zamienników po kompatybilności"""
        from autocross_engine.core.domain import SubstitutePart
        
        part1 = fake_part_repository._parts["P001"]
        part2 = fake_part_repository._parts["P002"]
        part3 = fake_part_repository._parts["P003"]
        
        subs = [
            SubstitutePart(
                original_part=part1,
                substitute_part=part2,
                compatibility_score=70,
            ),
            SubstitutePart(
                original_part=part1,
                substitute_part=part3,
                compatibility_score=95,
            ),
        ]
        
        ranked = SubstitutionAnalyzer.rank_substitutes(subs, "compatibility")
        
        assert ranked[0].compatibility_score == 95
        assert ranked[1].compatibility_score == 70
    
    def test_rank_substitutes_by_price(self, fake_part_repository: FakePartRepository):
        """Test: Sortowanie zamienników po cenie"""
        from autocross_engine.core.domain import SubstitutePart
        
        part1 = fake_part_repository._parts["P001"]
        part2 = fake_part_repository._parts["P002"]
        part3 = fake_part_repository._parts["P003"]
        
        subs = [
            SubstitutePart(
                original_part=part1,
                substitute_part=part3,  # Droższy
                compatibility_score=90,
            ),
            SubstitutePart(
                original_part=part1,
                substitute_part=part2,  # Tańszy
                compatibility_score=85,
            ),
        ]
        
        ranked = SubstitutionAnalyzer.rank_substitutes(subs, "price")
        
        assert ranked[0].substitute_part.price == 35.50  # P002
        assert ranked[1].substitute_part.price == 55.99  # P003


class TestPartNotFound:
    """Testy dla obsługi błędów"""
    
    @pytest.mark.asyncio
    async def test_part_not_found_error(self, fake_part_repository: FakePartRepository):
        """Test: Wyjątek PartNotFoundError"""
        with pytest.raises(PartNotFoundError) as exc_info:
            await fake_part_repository.get_by_number("NONEXISTENT")
        
        assert exc_info.value.part_number == "NONEXISTENT"

