
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from ..db import SessionLocal, init_db
from .. import models, schemas
from ..services import vpic, metrics as metrics_service
import json

router = APIRouter(prefix="/vehicles", tags=["vehicles"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.on_event("startup")
def startup():
    init_db()

def build_links(vin: str, lot: str | None):
    return {"bid_cars_search": f"https://bid.cars/search?q={vin}"}

@router.post("/intake", response_model=schemas.VehicleOut)
async def intake(v: schemas.VehicleIn, db: Session = Depends(get_db)):
    # vPIC decode
    specs = await vpic.decode_vin(v.vin)
    vehicle = models.Vehicle(
        vin=v.vin, lot_number=v.lot_number, auction_house=v.auction_house,
        make=specs.get("make"), model=specs.get("model"), model_year=specs.get("model_year"),
        fuel=specs.get("fuel"), engine=specs.get("engine"),
        external_links=json.dumps(build_links(v.vin, v.lot_number)),
        fx_usd_lyd=v.fx_usd_lyd, purchase_date=v.purchase_date
    )
    db.add(vehicle)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(400, "VIN may already exist or DB error")
    db.refresh(vehicle)
    # convert external_links back to dict in response
    out = schemas.VehicleOut.from_orm(vehicle)
    out.external_links = json.loads(vehicle.external_links) if vehicle.external_links else {}
    return out

@router.post("/{vid}/costs")
def add_costs(vid: int, costs: list[schemas.CostLine], db: Session = Depends(get_db)):
    v = db.get(models.Vehicle, vid)
    if not v: raise HTTPException(404, "Vehicle not found")
    for c in costs:
        db.add(models.Cost(vehicle_id=vid, type=c.type, amount=c.amount, currency=c.currency, note=c.note))
    db.commit()
    return {"status":"ok", "count": len(costs)}

@router.put("/{vid}/fx")
def update_fx(vid: int, payload: schemas.FXUpdate, db: Session = Depends(get_db)):
    v = db.get(models.Vehicle, vid)
    if not v: raise HTTPException(404, "Vehicle not found")
    v.fx_usd_lyd = payload.fx_usd_lyd
    db.commit()
    return {"status":"ok","fx_usd_lyd": v.fx_usd_lyd}

@router.post("/{vid}/ask")
def set_ask(vid: int, p: schemas.SalePayload, db: Session = Depends(get_db)):
    v = db.get(models.Vehicle, vid)
    if not v: raise HTTPException(404, "Vehicle not found")
    v.ask_price, v.ask_currency = p.price, p.currency
    db.commit()
    return {"status":"ok"}

@router.post("/{vid}/sold")
def set_sold(vid: int, p: schemas.SalePayload, db: Session = Depends(get_db)):
    v = db.get(models.Vehicle, vid)
    if not v: raise HTTPException(404, "Vehicle not found")
    v.sold_price, v.sold_currency, v.sold_date = p.price, p.currency, p.date
    db.commit()
    return {"status":"ok"}

@router.get("/{vid}/metrics")
def get_metrics(vid: int, target_margin: float = 0.2, db: Session = Depends(get_db)):
    v = db.get(models.Vehicle, vid)
    if not v: raise HTTPException(404, "Vehicle not found")
    costs = db.query(models.Cost).filter_by(vehicle_id=vid).all()
    return metrics_service.compute_metrics(v, costs, target_margin)

@router.get("")
def list_vehicles(db: Session = Depends(get_db)):
    items = db.query(models.Vehicle).order_by(models.Vehicle.id.desc()).all()
    out = []
    import json
    for v in items:
        d = {
            "id": v.id, "vin": v.vin, "lot_number": v.lot_number, "auction_house": v.auction_house,
            "make": v.make, "model": v.model, "model_year": v.model_year,
            "external_links": json.loads(v.external_links) if v.external_links else {}
        }
        out.append(d)
    return out
