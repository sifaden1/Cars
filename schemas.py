
from pydantic import BaseModel, Field
from typing import Optional, List, Dict

class CostLine(BaseModel):
    type: str
    amount: float
    currency: str = "USD"
    note: Optional[str] = None

class VehicleIn(BaseModel):
    vin: str = Field(..., min_length=11, max_length=20)
    lot_number: Optional[str] = None
    auction_house: Optional[str] = None
    fx_usd_lyd: Optional[float] = None
    purchase_date: Optional[str] = None

class FXUpdate(BaseModel):
    fx_usd_lyd: float

class SalePayload(BaseModel):
    price: float
    currency: str = "USD"
    date: Optional[str] = None

class VehicleOut(BaseModel):
    id: int
    vin: str
    lot_number: Optional[str]
    auction_house: Optional[str]
    make: Optional[str]
    model: Optional[str]
    model_year: Optional[int]
    fuel: Optional[str]
    engine: Optional[str]
    damage_primary: Optional[str]
    damage_secondary: Optional[str]
    external_links: Dict[str, str] | None = None
    class Config:
        from_attributes = True
