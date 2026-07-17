"""
Warstwa domeny - Encje biznesowe
Domain entities - core business objects as dataclasses
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Part:
    """
    Encja reprezentująca część samochodową
    
    Attributes:
        part_number: Unikalny numer części
        name: Nazwa części
        category: Kategoria (np. silnik, zawiesie, hamulce)
        manufacturer: Producent
        price: Cena w PLN
        stock_quantity: Dostępna ilość na magazynie
        compatible_models: Lista kompatybilnych modeli pojazdów
        created_at: Data utworzenia rekordu
    """
    part_number: str
    name: str
    category: str
    manufacturer: str
    price: float
    stock_quantity: int
    compatible_models: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    
    def is_available(self) -> bool:
        """Sprawdza, czy część jest dostępna na magazynie"""
        return self.stock_quantity > 0
    
    def is_compatible_with_model(self, model: str) -> bool:
        """Sprawdza kompatybilność z konkretnym modelem pojazdu"""
        return model in self.compatible_models


@dataclass
class Vehicle:
    """
    Encja reprezentująca pojazd
    
    Attributes:
        vin: Vehicle Identification Number (17 znaków)
        make: Marka (np. BMW, Mercedes)
        model: Model (np. 320i, C-Class)
        year: Rok produkcji
        engine_type: Typ silnika (np. benzyna, diesel)
        registered_at: Data rejestracji pojazdu
    """
    vin: str
    make: str
    model: str
    year: int
    engine_type: str
    registered_at: datetime = field(default_factory=datetime.now)
    
    def validate_vin(self) -> bool:
        """Waliduje format VIN (17 znaków)"""
        return len(self.vin) == 17 and self.vin.isalnum()
    
    def get_full_name(self) -> str:
        """Zwraca pełną nazwę pojazdu"""
        return f"{self.make} {self.model} ({self.year})"


@dataclass
class SubstitutePart:
    """
    Encja reprezentująca możliwą zamianę części
    
    Attributes:
        original_part: Oryginalna część
        substitute_part: Część zamienna
        compatibility_score: Wynik zgodności (0-100%)
        notes: Uwagi na temat zamiany
    """
    original_part: Part
    substitute_part: Part
    compatibility_score: int
    notes: Optional[str] = None
    
    def is_high_compatibility(self, threshold: int = 80) -> bool:
        """Sprawdza, czy kompatybilność jest wystarczająco wysoka"""
        return self.compatibility_score >= threshold

