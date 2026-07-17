from typing import Optional

from ...core.domain import Vehicle, InvalidVINError


class VINDecoderAdapter:
    BASE_URL = "https://api.example.com/vin"
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
    
    async def decode(self, vin: str) -> Vehicle:
        if not self._validate_vin_format(vin):
            raise InvalidVINError(vin)

        vehicle = await self._fetch_vehicle_data(vin)
        
        return vehicle
    
    @staticmethod
    def _validate_vin_format(vin: str) -> bool:
        if len(vin) != 17:
            return False
        
        if not vin.isalnum():
            return False

        if any(char in vin for char in ["I", "O", "Q"]):
            return False
        
        return True
    
    async def _fetch_vehicle_data(self, vin: str) -> Vehicle:
        return Vehicle(
            vin=vin,
            make="BMW",
            model="320i",
            year=2020,
            engine_type="benzyna",
        )


class SimpleVINDecoder:
    async def decode(self, vin: str) -> Vehicle:
        if len(vin) != 17 or not vin.isalnum():
            raise InvalidVINError(vin)
        
        return Vehicle(
            vin=vin,
            make="BMW",
            model="320i",
            year=2020,
            engine_type="benzyna",
        )

