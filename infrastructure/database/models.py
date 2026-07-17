from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Table, ForeignKey
from sqlalchemy.orm import relationship

from .session import Base


class PartModel(Base):
    __tablename__ = "parts"
    
    id = Column(Integer, primary_key=True, index=True)
    part_number = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False, index=True)
    manufacturer = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)
    stock_quantity = Column(Integer, default=0)
    compatible_models = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self) -> str:
        return f"<PartModel(part_number={self.part_number}, name={self.name})>"


class VehicleModel(Base):
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True, index=True)
    vin = Column(String(17), unique=True, nullable=False, index=True)
    make = Column(String(100), nullable=False)
    model = Column(String(100), nullable=False)
    year = Column(Integer, nullable=False)
    engine_type = Column(String(50), nullable=False)
    registered_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self) -> str:
        return f"<VehicleModel(vin={self.vin}, make={self.make}, model={self.model})>"


class SubstituteRelationshipModel(Base):
    __tablename__ = "substitute_relationships"
    
    id = Column(Integer, primary_key=True, index=True)
    original_part_id = Column(Integer, ForeignKey("parts.id"), nullable=False, index=True)
    substitute_part_id = Column(Integer, ForeignKey("parts.id"), nullable=False, index=True)
    compatibility_score = Column(Integer, default=0)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self) -> str:
        return (
            f"<SubstituteRelationshipModel("
            f"original={self.original_part_id}, "
            f"substitute={self.substitute_part_id}, "
            f"compatibility={self.compatibility_score})>"
        )

