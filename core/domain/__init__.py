"""
Warstwa domeny - __init__.py
"""

from .entities import Part, Vehicle, SubstitutePart
from .exceptions import (
    AutoCrossException,
    PartNotFoundError,
    IncompatiblePartError,
    VehicleNotFoundError,
    InvalidVINError,
)
from .ports import (
    PartRepositoryProtocol,
    VehicleRepositoryProtocol,
    VINDecoderProtocol,
    CompatibilityServiceProtocol,
)
from .services import CompatibilityEngine, SubstitutionAnalyzer

__all__ = [
    "Part",
    "Vehicle",
    "SubstitutePart",
    "AutoCrossException",
    "PartNotFoundError",
    "IncompatiblePartError",
    "VehicleNotFoundError",
    "InvalidVINError",
    "PartRepositoryProtocol",
    "VehicleRepositoryProtocol",
    "VINDecoderProtocol",
    "CompatibilityServiceProtocol",
    "CompatibilityEngine",
    "SubstitutionAnalyzer",
]

