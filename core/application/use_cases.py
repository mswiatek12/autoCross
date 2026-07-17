from dataclasses import dataclass

from ..domain import (
    Part,
    Vehicle,
    SubstitutePart,
    CompatibilityEngine,
    SubstitutionAnalyzer,
    PartRepositoryProtocol,
    PartNotFoundError,
)


@dataclass
class FindSubstitutesUseCase:
    part_repository: PartRepositoryProtocol
    compatibility_engine: CompatibilityEngine
    
    async def execute(
        self,
        part_number: str,
        vehicle: Vehicle,
        sort_by: str = "compatibility",
    ) -> list[SubstitutePart]:
        original_part = await self.part_repository.get_by_number(part_number)
        candidate_parts = await self.part_repository.get_substitutes(part_number)
        substitutes = await self.compatibility_engine.find_substitutes(
            original_part=original_part,
            vehicle=vehicle,
            candidate_parts=candidate_parts,
        )
        analyzer = SubstitutionAnalyzer()
        ranked_substitutes = analyzer.rank_substitutes(
            substitutes,
            sort_by=sort_by,
        )
        
        return ranked_substitutes


@dataclass
class SearchPartsByCategoryUseCase:
    part_repository: PartRepositoryProtocol
    
    async def execute(self, category: str) -> list[Part]:
        return await self.part_repository.search_by_category(category)


@dataclass
class GetPartDetailsUseCase:
    part_repository: PartRepositoryProtocol
    
    async def execute(self, part_number: str) -> Part:
        return await self.part_repository.get_by_number(part_number)

