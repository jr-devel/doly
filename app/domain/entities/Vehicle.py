from dataclasses import dataclass
from typing import Optional

@dataclass
class Vehicle:
    id_vehicle: Optional[int] = None
    vin: Optional[str] = None
    circulation_card: Optional[str] = None
    brand: Optional[str] = None
    plate: Optional[str] = None
    model: Optional[str] = None
    color: Optional[str] = None
    vehicle_type_id: Optional[int] = None
    insurer: Optional[str] = None
    subbrand: Optional[str] = None
    engine_serial: Optional[str] = None
    mileage: Optional[int] = None
    spare_tire: Optional[bool] = None
    fuel_type_id: Optional[int] = None
    transmission_type_id: Optional[int] = None
    trim_level_id: Optional[int] = None
    doors: Optional[int] = None
    drivetrain: Optional[str] = None