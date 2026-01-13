from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.mysql import ENUM as MySQLEnum
from enum import Enum as PyEnum
from uuid import uuid4

Base = declarative_base()

class FlightStatus(str, PyEnum):
    scheduled = "scheduled"
    delayed = "delayed"
    cancelled = "cancelled"
    landed = "landed"

class Flight(Base):
    __tablename__ = "flights"
    flightnumber = Column(String(10), primary_key=True)
    airline = Column(String(50), nullable=False)
    source = Column(String(50), nullable=False)
    destination = Column(String(50), nullable=False)
    departuretime = Column(String(30), nullable=False)
    status = Column(MySQLEnum(*FlightStatus), default="scheduled")
    capacity = Column(Integer, default=180)

class Passenger(Base):
    __tablename__ = "passengers"
    passengerid = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name = Column(String(100), nullable=False)
    passportnumber = Column(String(20), nullable=False)
    flightnumber = Column(String(10), ForeignKey("flights.flightnumber"), nullable=False)
