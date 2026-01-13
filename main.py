from fastapi import FastAPI, HTTPException, Depends
from typing import List
from models import Flight, Passenger, FlightCreate, PassengerCreate, FlightUpdate
from crud import (get_all_flights, get_flight_by_number, create_flight, 
                  update_flight, delete_flight, get_all_passengers, create_passenger)
from database import get_db

# YOUR AIRPORT OPENS!
app = FastAPI(title=" Airport System - MySQL", version="1.0")

@app.get("/")
async def root():
    return {"message": "🛫  Airport API running! Visit /docs"}

@app.get("/flights", response_model=List[Flight])
async def list_flights(db=Depends(get_db)):
    """Airport display board - show all flights"""
    return await get_all_flights(db)

@app.post("/flights", status_code=201, response_model=Flight)
async def add_flight(flight: FlightCreate, db=Depends(get_db)):
    """Add new flight """
    if await get_flight_by_number(db, flight.flightnumber):
        raise HTTPException(400, detail=f"Flight {flight.flightnumber} already exists!")
    try:
        return await create_flight(db, flight)
    except ValueError as e:
        raise HTTPException(400, detail=str(e))

@app.get("/flights/{flightnumber}", response_model=Flight)
async def get_single_flight(flightnumber: str, db=Depends(get_db)):
    """Check specific flight status"""
    flight = await get_flight_by_number(db, flightnumber)
    if not flight:
        raise HTTPException(404, detail=f"Flight {flightnumber} not found!")
    return flight

@app.put("/flights/{flightnumber}", response_model=Flight)
async def update_flight_endpoint(flightnumber: str, update: FlightUpdate, db=Depends(get_db)):
    """Update flight - change status to delayed"""
    result = await update_flight(db, flightnumber, update)
    if not result:
        raise HTTPException(404, detail=f"Flight {flightnumber} not found!")
    return result

@app.delete("/flights/{flightnumber}")
async def delete_flight_safe(flightnumber: str, db=Depends(get_db)):
    """Delete empty flight only"""
    if not await delete_flight(db, flightnumber):
        raise HTTPException(400, detail=f"Cannot delete {flightnumber}! Has passengers or not found.")
    return {"message": f"Flight {flightnumber} deleted successfully!"}

@app.get("/passengers", response_model=List[Passenger])
async def list_passengers(db=Depends(get_db)):
    """Show all booked passengers"""
    return await get_all_passengers(db)

@app.post("/passengers", status_code=201, response_model=Passenger)
async def add_passenger(passenger: PassengerCreate, db=Depends(get_db)):
    """Book passenger ticket"""
    if not passenger.passportnumber or not passenger.passportnumber.strip():
        raise HTTPException(400, detail="Passport number cannot be empty!")
    try:
        return await create_passenger(db, passenger)
    except ValueError as e:
        raise HTTPException(400, detail=str(e))

@app.get("/test-db")
async def test_db_connection(db=Depends(get_db)):
    """TEST: Check MySQL connection works!"""
    try:
        result = await db.execute("SELECT 1")
        return {"status": "✅ MySQL Connected!", "connection": "WORKING"}
    except Exception as e:
        return {"status": "❌ Connection Failed", "error": str(e)}
