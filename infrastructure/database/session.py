import json
from typing import AsyncGenerator

from sqlalchemy import select

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
)
from sqlalchemy.orm import declarative_base

DATABASE_URL = "sqlite+aiosqlite:///./autocross.db"

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    future=True,
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

Base = declarative_base()


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    from .models import PartModel, SubstituteRelationshipModel

    async with async_session_maker() as session:
        result = await session.execute(select(PartModel.id).limit(1))
        if result.scalar_one_or_none() is not None:
            return

        part1 = PartModel(
            part_number="P001",
            name="Filtr oleju",
            category="silnik",
            manufacturer="BOSCH",
            price=45.99,
            stock_quantity=100,
            compatible_models=json.dumps(["BMW 320i (2020)", "BMW 330i (2020)"]),
        )
        part2 = PartModel(
            part_number="P002",
            name="Filtr oleju (generyczny)",
            category="silnik",
            manufacturer="MANN",
            price=35.50,
            stock_quantity=150,
            compatible_models=json.dumps(["BMW 320i (2020)", "BMW 330i (2020)"]),
        )
        part3 = PartModel(
            part_number="P003",
            name="Filtr oleju premium",
            category="silnik",
            manufacturer="MAHLE",
            price=55.99,
            stock_quantity=50,
            compatible_models=json.dumps(["BMW 320i (2020)", "BMW 330i (2020)"]),
        )
        part4 = PartModel(
            part_number="P004",
            name="Świeca zapłonowa",
            category="silnik",
            manufacturer="NGK",
            price=15.99,
            stock_quantity=200,
            compatible_models=json.dumps(["BMW 320i (2020)"]),
        )
        part5 = PartModel(
            part_number="P005",
            name="Filtr powietrza",
            category="silnik",
            manufacturer="BOSCH",
            price=25.00,
            stock_quantity=120,
            compatible_models=json.dumps(["BMW 320i (2020)", "BMW 330i (2020)"]),
        )

        session.add_all([part1, part2, part3, part4, part5])
        await session.flush()

        session.add_all(
            [
                SubstituteRelationshipModel(
                    original_part_id=part1.id,
                    substitute_part_id=part2.id,
                    compatibility_score=90,
                    notes="Dobra zamiana",
                ),
                SubstituteRelationshipModel(
                    original_part_id=part1.id,
                    substitute_part_id=part3.id,
                    compatibility_score=95,
                    notes="Premium zamiana",
                ),
            ]
        )
        await session.commit()


async def close_db():
    await engine.dispose()

