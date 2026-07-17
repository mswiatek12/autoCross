"""
Warstwa domeny - Porty (interfejsy)
Ports define contracts between domain and infrastructure
Using typing.Protocol for strict typing
"""

from typing import Protocol

from .entities import Part, Vehicle


class PartRepositoryProtocol(Protocol):
    """
    Port (interfejs) - Repozytorium części
    Definiuje operacje dostępu do danych dla części
    """
    
    async def get_by_number(self, part_number: str) -> Part:
        """
        Pobiera część po numerze
        
        Args:
            part_number: Numer części
            
        Raises:
            PartNotFoundError: Gdy część nie istnieje
        """
        ...
    
    async def get_substitutes(self, part_number: str) -> list[Part]:
        """
        Pobiera listę możliwych zamienników dla danej części
        
        Args:
            part_number: Numer części wyjściowej
            
        Returns:
            Lista kompatybilnych części zamiennych
        """
        ...
    
    async def search_by_category(self, category: str) -> list[Part]:
        """
        Wyszukuje części po kategorii
        
        Args:
            category: Kategoria części
            
        Returns:
            Lista części z danej kategorii
        """
        ...
    
    async def save(self, part: Part) -> Part:
        """
        Zapisuje część w repozytorium
        
        Args:
            part: Część do zapisania
            
        Returns:
            Zapisana część
        """
        ...


class VehicleRepositoryProtocol(Protocol):
    """
    Port (interfejs) - Repozytorium pojazdów
    Definiuje operacje dostępu do danych dla pojazdów
    """
    
    async def get_by_vin(self, vin: str) -> Vehicle:
        """
        Pobiera pojazd po VIN
        
        Args:
            vin: Vehicle Identification Number
            
        Raises:
            VehicleNotFoundError: Gdy pojazd nie istnieje
        """
        ...
    
    async def save(self, vehicle: Vehicle) -> Vehicle:
        """
        Zapisuje pojazd w repozytorium
        
        Args:
            vehicle: Pojazd do zapisania
            
        Returns:
            Zapisany pojazd
        """
        ...


class VINDecoderProtocol(Protocol):
    """
    Port (interfejs) - Dekoder VIN
    Pobiera informacje o pojeździe na podstawie numeru VIN
    """
    
    async def decode(self, vin: str) -> Vehicle:
        """
        Dekoduje VIN i zwraca informacje o pojeździe
        
        Args:
            vin: Vehicle Identification Number
            
        Returns:
            Encja Vehicle z dekodowanymi danymi
            
        Raises:
            InvalidVINError: Gdy VIN jest nieprawidłowy
            VehicleNotFoundError: Gdy pojazd nie znaleziony w zewnętrznej bazie
        """
        ...


class CompatibilityServiceProtocol(Protocol):
    """
    Port (interfejs) - Serwis kompatybilności
    Definiuje operacje sprawdzania kompatybilności części z pojazdem
    """
    
    async def check_compatibility(
        self, 
        part: Part, 
        vehicle: Vehicle
    ) -> int:
        """
        Sprawdza kompatybilność części z pojazdem
        
        Args:
            part: Część do sprawdzenia
            vehicle: Pojazd docelowy
            
        Returns:
            Wynik kompatybilności (0-100%)
        """
        ...

