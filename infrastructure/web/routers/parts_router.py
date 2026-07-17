from fastapi import APIRouter, HTTPException, Depends

from ....core.domain import (
    Part,
    Vehicle,
    SubstitutePart,
    PartNotFoundError,
    InvalidVINError,
)
from ....core.application import (
    FindSubstitutesUseCase,
    SearchPartsByCategoryUseCase,
    GetPartDetailsUseCase,
)
from ..dependencies import (
    get_find_substitutes_use_case,
    get_search_parts_use_case,
    get_part_details_use_case,
    get_vin_decoder,
)


router = APIRouter()


class PartResponse:
    part_number: str
    name: str
    category: str
    manufacturer: str
    price: float
    stock_quantity: int
    
    def __init__(self, part: Part):
        self.part_number = part.part_number
        self.name = part.name
        self.category = part.category
        self.manufacturer = part.manufacturer
        self.price = part.price
        self.stock_quantity = part.stock_quantity


class SubstituteResponse:
    original_part_number: str
    substitute_part_number: str
    substitute_name: str
    substitute_price: float
    compatibility_score: int
    
    def __init__(self, substitute: SubstitutePart):
        self.original_part_number = substitute.original_part.part_number
        self.substitute_part_number = substitute.substitute_part.part_number
        self.substitute_name = substitute.substitute_part.name
        self.substitute_price = substitute.substitute_part.price
        self.compatibility_score = substitute.compatibility_score


@router.get("/{part_number}")
async def get_part(
    part_number: str,
    use_case: GetPartDetailsUseCase = Depends(get_part_details_use_case),
):
    try:
        part = await use_case.execute(part_number)
        return {
            "part_number": part.part_number,
            "name": part.name,
            "category": part.category,
            "manufacturer": part.manufacturer,
            "price": part.price,
            "stock_quantity": part.stock_quantity,
            "is_available": part.is_available(),
        }
    except PartNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{part_number}/substitutes")
async def get_substitutes(
    part_number: str,
    vin: str,
    sort_by: str = "compatibility",
    use_case: FindSubstitutesUseCase = Depends(get_find_substitutes_use_case),
    vin_decoder=Depends(get_vin_decoder),
):
    try:
        vehicle = await vin_decoder.decode(vin)
        
        substitutes = await use_case.execute(
            part_number=part_number,
            vehicle=vehicle,
            sort_by=sort_by,
        )
        
        return {
            "original_part_number": part_number,
            "vehicle_vin": vin,
            "substitutes": [
                {
                    "substitute_part_number": sub.substitute_part.part_number,
                    "substitute_name": sub.substitute_part.name,
                    "substitute_price": sub.substitute_part.price,
                    "compatibility_score": sub.compatibility_score,
                    "is_available": sub.substitute_part.is_available(),
                }
                for sub in substitutes
            ],
            "count": len(substitutes),
        }
    except PartNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except InvalidVINError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/category/{category}")
async def search_by_category(
    category: str,
    use_case: SearchPartsByCategoryUseCase = Depends(get_search_parts_use_case),
):
    parts = await use_case.execute(category)
    
    return {
        "category": category,
        "parts": [
            {
                "part_number": part.part_number,
                "name": part.name,
                "manufacturer": part.manufacturer,
                "price": part.price,
                "stock_quantity": part.stock_quantity,
            }
            for part in parts
        ],
        "count": len(parts),
    }

