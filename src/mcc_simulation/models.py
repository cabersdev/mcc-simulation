from sqlalchemy import Column, DateTime, Float, Integer, String
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

class Telemetry(Base):
    __tablename__ = "telemetry"
    time = Column(DateTime(timezone=True), primary_key=True)
    rocket_id = Column(String, nullable=False)
    frame_id = Column(Integer)
    pressure_bar = Column(Float)
    temperature_c = Column(Float)
    accel_g = Column(Float)
