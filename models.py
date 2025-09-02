
from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey
from sqlalchemy.orm import relationship
from .db import Base

class Vehicle(Base):
    __tablename__ = "vehicles"
    id = Column(Integer, primary_key=True, index=True)
    vin = Column(String(20), unique=True, index=True, nullable=False)
    lot_number = Column(String(32))
    auction_house = Column(String(32))
    make = Column(String(64))
    model = Column(String(64))
    model_year = Column(Integer)
    fuel = Column(String(64))
    engine = Column(String(128))
    damage_primary = Column(String(128))
    damage_secondary = Column(String(128))
    external_links = Column(Text)

    fx_usd_lyd = Column(Float)          # FX snapshot per vehicle
    purchase_date = Column(String(10))  # YYYY-MM-DD
    sold_date = Column(String(10))
    ask_price = Column(Float)
    ask_currency = Column(String(3))
    sold_price = Column(Float)
    sold_currency = Column(String(3))

    costs = relationship("Cost", back_populates="vehicle", cascade="all, delete-orphan")

class Cost(Base):
    __tablename__ = "costs"
    id = Column(Integer, primary_key=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), index=True, nullable=False)
    type = Column(String(64))
    amount = Column(Float)
    currency = Column(String(3))  # USD or LYD
    note = Column(Text)

    vehicle = relationship("Vehicle", back_populates="costs")
