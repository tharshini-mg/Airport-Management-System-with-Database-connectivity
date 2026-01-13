from pydantic import BaseModel, Field, model_validator
from enum import Enum
from uuid import uuid4, UUID
from datetime import datetime
from typing import Optional

# Indian Airport Cities (YOUR validation!)
VALID_AIRPORT_CITIES = ["Delhi", "Mumbai", "Bengaluru", "Hyderabad", "Chennai","Kolkata"]

# Real Indian Airlines (YOUR validation!)  
VALID_AIRLINES = ["Air India", "IndiGo", "Vistara", "SpiceJet"]

class FlightStatus(str, Enum):
    scheduled = "scheduled"
    delayed = "delayed"
    cancelled = "cancelled"
    landed = "landed"

# Base flight data
class FlightBase(BaseModel):
    flightnumber: str
    airline: str
    source: str
    destination: str
    departuretime: str
    status: FlightStatus
    capacity: int

# For CREATING new flights (with validation)
class FlightCreate(FlightBase):
    status: FlightStatus = FlightStatus.scheduled
    capacity: int = Field(default=180, ge=50, le=400)
    
    @model_validator(mode='after')
    def validate_all(self) -> 'FlightCreate':
        # Check airline is real
        normalized_airline = self.airline.strip().lower()
        for valid in VALID_AIRLINES:
            if normalized_airline == valid.lower():
                self.airline = valid
                break
        else:
            raise ValueError(f"Invalid airline {self.airline}")
        
        # Source != Destination
        if self.source.strip().lower() == self.destination.strip().lower():
            raise ValueError("Source and destination cannot be same!")
        
        # Flight number format (AI101, 6E202)
        flightnum = self.flightnumber.strip().upper()
        self.flightnumber = flightnum
        
        # Real cities only
        source_city = self.source.strip().title()
        dest_city = self.destination.strip().title()
        if source_city not in VALID_AIRPORT_CITIES:
            raise ValueError(f"Invalid source: {self.source}")
        if dest_city not in VALID_AIRPORT_CITIES:
            raise ValueError(f"Invalid destination: {self.destination}")
        
        # Future departure only
        try:
            dep_dt = datetime.fromisoformat(self.departuretime)
            if dep_dt < datetime.now():
                raise ValueError("Departure cannot be in past!")
        except:
            raise ValueError("Invalid time format!")
        return self

# For UPDATING flights
class FlightUpdate(BaseModel):
    airline: Optional[str] = None
    source: Optional[str] = None
    destination: Optional[str] = None
    departuretime: Optional[str] = None
    status: Optional[FlightStatus] = None
    capacity: Optional[int] = Field(None, ge=50, le=400)

class Flight(FlightBase):
    class Config:
        from_attributes = True

# Passenger models
class PassengerCreate(BaseModel):
    name: str
    passportnumber: str
    flightnumber: str

class Passenger(PassengerCreate):
    passengerid: UUID = Field(default_factory=uuid4)
    class Config:
        from_attributes = True
