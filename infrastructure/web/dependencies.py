from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.application import (
    FindSubstitutesUseCase,
    SearchPartsByCategoryUseCase,
    GetPartDetailsUseCase,
)
from ...core.domain import CompatibilityEngine, VINDecoderProtocol
from ..database import get_db_session, SQLAlchemyPartRepository
from ..external import VINDecoderAdapter


class MockCompatibilityService:
    async def check_compatibility(self, part, vehicle) -> int:
        return 85


def get_vin_decoder() -> VINDecoderProtocol:
    return VINDecoderAdapter()


async def get_find_substitutes_use_case(
    session: AsyncSession = Depends(get_db_session),
) -> FindSubstitutesUseCase:
    repository = SQLAlchemyPartRepository(session)
    compatibility_service = MockCompatibilityService()
    compatibility_engine = CompatibilityEngine(compatibility_service)
    
    return FindSubstitutesUseCase(
        part_repository=repository,
        compatibility_engine=compatibility_engine,
    )


async def get_search_parts_use_case(
    session: AsyncSession = Depends(get_db_session),
) -> SearchPartsByCategoryUseCase:
    repository = SQLAlchemyPartRepository(session)
    
    return SearchPartsByCategoryUseCase(part_repository=repository)


async def get_part_details_use_case(
    session: AsyncSession = Depends(get_db_session),
) -> GetPartDetailsUseCase:
    repository = SQLAlchemyPartRepository(session)
    
    return GetPartDetailsUseCase(part_repository=repository)

