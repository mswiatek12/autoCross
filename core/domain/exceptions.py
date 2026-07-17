"""
Warstwa domeny - Wyjątek domenowe
Domain-specific exceptions
"""


class AutoCrossException(Exception):
    """Bazowy wyjątek dla AutoCross Engine"""
    pass


class PartNotFoundError(AutoCrossException):
    """Błąd: część nie została znaleziona"""
    def __init__(self, part_number: str):
        self.part_number = part_number
        super().__init__(f"Część o numerze {part_number} nie znaleziona")


class IncompatiblePartError(AutoCrossException):
    """Błąd: część nie jest kompatybilna"""
    def __init__(self, part_number: str, vehicle_model: str):
        self.part_number = part_number
        self.vehicle_model = vehicle_model
        super().__init__(
            f"Część {part_number} nie jest kompatybilna z modelem {vehicle_model}"
        )


class VehicleNotFoundError(AutoCrossException):
    """Błąd: pojazd nie znaleziony"""
    def __init__(self, vin: str):
        self.vin = vin
        super().__init__(f"Pojazd o VIN {vin} nie znaleziony")


class InvalidVINError(AutoCrossException):
    """Błąd: nieprawidłowy VIN"""
    def __init__(self, vin: str):
        self.vin = vin
        super().__init__(f"VIN {vin} jest nieprawidłowy")

