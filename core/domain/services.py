"""
Warstwa domeny - Serwisy biznesowe
Domain business logic - no external dependencies
"""

from typing import Sequence

from .entities import Part, SubstitutePart, Vehicle
from .ports import (
    PartRepositoryProtocol,
    CompatibilityServiceProtocol,
)
from .exceptions import PartNotFoundError, IncompatiblePartError


class CompatibilityEngine:
    """
    Silnik logiki biznesowej do sprawdzania kompatybilności części
    
    WAŻNE: Ta klasa NE IMPORTUJE infrastruktury ani API
    Jest to czysty Python z business logiką
    """
    
    def __init__(self, compatibility_service: CompatibilityServiceProtocol):
        """
        Args:
            compatibility_service: Serwis sprawdzający kompatybilność
        """
        self.compatibility_service = compatibility_service
    
    async def find_substitutes(
        self,
        original_part: Part,
        vehicle: Vehicle,
        candidate_parts: Sequence[Part],
    ) -> list[SubstitutePart]:
        """
        Znajduje możliwe zamienniki dla danej części na konkretny pojazd
        
        Args:
            original_part: Oryginalna część
            vehicle: Pojazd, dla którego szukamy zamiany
            candidate_parts: Lista możliwych zamienników do sprawdzenia
            
        Returns:
            Lista posortowanych zamienników (od najlepszej do gorszej kompatybilności)
        """
        substitutes: list[SubstitutePart] = []
        
        for candidate in candidate_parts:
            # Sprawdza, czy zamieninik jest inny niż oryginał
            if candidate.part_number == original_part.part_number:
                continue
            
            # Sprawdza dostępność
            if not candidate.is_available():
                continue
            
            # Sprawdza kompatybilność z pojazdem
            compatibility_score = await self.compatibility_service.check_compatibility(
                candidate, vehicle
            )
            
            # Akceptuje tylko części ze znaczną kompatybilnością
            if compatibility_score >= 70:
                substitute = SubstitutePart(
                    original_part=original_part,
                    substitute_part=candidate,
                    compatibility_score=compatibility_score,
                    notes=None,
                )
                substitutes.append(substitute)
        
        # Sortuje malejąco po wyniku kompatybilności
        substitutes.sort(
            key=lambda x: x.compatibility_score,
            reverse=True,
        )
        
        return substitutes
    
    def validate_part_for_vehicle(
        self,
        part: Part,
        vehicle: Vehicle,
    ) -> bool:
        """
        Waliduje, czy część jest przydatna dla pojazdu
        
        Args:
            part: Część do walidacji
            vehicle: Pojazd docelowy
            
        Returns:
            True jeśli część może być użyta, False w innym wypadku
        """
        # Sprawdza, czy pojazd znajduje się w liście kompatybilnych modeli
        vehicle_identifier = vehicle.get_full_name()
        return part.is_compatible_with_model(vehicle_identifier)


class SubstitutionAnalyzer:
    """
    Analizator możliwych zamian części
    Dostarcza szczegółowe informacje o alternatywach
    """
    
    @staticmethod
    def calculate_cost_benefit(
        original_price: float,
        substitute_price: float,
        compatibility_score: int,
    ) -> dict[str, float]:
        """
        Analizuje stosunkowo kosztu i jakości zamiany
        
        Args:
            original_price: Cena oryginalnej części
            substitute_price: Cena zamieninika
            compatibility_score: Wynik kompatybilności (0-100)
            
        Returns:
            Słownik z metrykami (savings_percent, value_index)
        """
        savings_percent = (
            ((original_price - substitute_price) / original_price * 100)
            if original_price > 0
            else 0
        )
        
        # Value index: koszt * kompatybilność (wyżej = lepiej)
        value_index = (substitute_price * compatibility_score) / 100
        
        return {
            "savings_percent": savings_percent,
            "value_index": value_index,
        }
    
    @staticmethod
    def rank_substitutes(
        substitutes: list[SubstitutePart],
        sort_by: str = "compatibility",
    ) -> list[SubstitutePart]:
        """
        Sortuje zamienniki według wybranego kryterium
        
        Args:
            substitutes: Lista zamienników
            sort_by: Kryterium sortowania:
                - "compatibility" - po wyniku kompatybilności
                - "price" - po cenie (od najtańszych)
                - "value" - po stosunku ceny do kompatybilności
                
        Returns:
            Posortowana lista zamienników
        """
        if sort_by == "price":
            return sorted(
                substitutes,
                key=lambda x: x.substitute_part.price,
            )
        elif sort_by == "value":
            return sorted(
                substitutes,
                key=lambda x: (
                    x.substitute_part.price * x.compatibility_score / 100
                ),
            )
        else:  # compatibility (default)
            return sorted(
                substitutes,
                key=lambda x: x.compatibility_score,
                reverse=True,
            )

