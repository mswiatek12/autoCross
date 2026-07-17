import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.domain import Part, PartNotFoundError
from .models import PartModel, SubstituteRelationshipModel


class SQLAlchemyPartRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    @staticmethod
    def _model_to_entity(model: PartModel) -> Part:
        compatible_models = json.loads(model.compatible_models) if model.compatible_models else []
        
        return Part(
            part_number=model.part_number,
            name=model.name,
            category=model.category,
            manufacturer=model.manufacturer,
            price=model.price,
            stock_quantity=model.stock_quantity,
            compatible_models=compatible_models,
            created_at=model.created_at,
        )
    
    @staticmethod
    def _entity_to_model(entity: Part) -> PartModel:
        return PartModel(
            part_number=entity.part_number,
            name=entity.name,
            category=entity.category,
            manufacturer=entity.manufacturer,
            price=entity.price,
            stock_quantity=entity.stock_quantity,
            compatible_models=json.dumps(entity.compatible_models),
            created_at=entity.created_at,
        )
    
    async def get_by_number(self, part_number: str) -> Part:
        stmt = select(PartModel).where(PartModel.part_number == part_number)
        result = await self.session.execute(stmt)
        model = result.scalars().first()
        
        if not model:
            raise PartNotFoundError(part_number)
        
        return self._model_to_entity(model)
    
    async def get_substitutes(self, part_number: str) -> list[Part]:
        stmt = select(PartModel).where(PartModel.part_number == part_number)
        result = await self.session.execute(stmt)
        original = result.scalars().first()
        
        if not original:
            return []
        
        stmt = select(SubstituteRelationshipModel).where(
            SubstituteRelationshipModel.original_part_id == original.id
        )
        result = await self.session.execute(stmt)
        relationships = result.scalars().all()
        
        if not relationships:
            return []
        
        substitute_ids = [rel.substitute_part_id for rel in relationships]
        stmt = select(PartModel).where(PartModel.id.in_(substitute_ids))
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        
        return [self._model_to_entity(model) for model in models]
    
    async def search_by_category(self, category: str) -> list[Part]:
        stmt = select(PartModel).where(PartModel.category == category)
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        
        return [self._model_to_entity(model) for model in models]
    
    async def save(self, part: Part) -> Part:
        model = self._entity_to_model(part)
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        
        return self._model_to_entity(model)

