from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from models import Flight, Passenger, FlightCreate, PassengerCreate, FlightUpdate, FlightStatus
from db_models import Flight as DBFlight, Passenger as DBPassenger

async def get_all_flights(db: AsyncSession) -> List[Flight]:
    """Show all flights - like airport display board"""
    result = await db.execute(select(DBFlight))
    db_flights = result.scalars().all()
    return [Flight.model_validate(f.__dict__) for f in db_flights]

async def get_flight_by_number(db: AsyncSession, flightnumber: str) -> Flight | None:
    """Find one flight by number - like check specific flight"""
    result = await db.execute(select(DBFlight).where(DBFlight.flightnumber == flightnumber.upper()))
    db_flight = result.scalar_one_or_none()
    return Flight.model_validate(db_flight.__dict__) if db_flight else None

async def create_flight(db: AsyncSession, flight_data: FlightCreate) -> Flight:
    """Add new flight - like airport adds new flight schedule"""
    db_flight = DBFlight(**flight_data.model_dump())
    db.add(db_flight)
    await db.commit()
    await db.refresh(db_flight)
    return Flight.model_validate(db_flight.__dict__)

async def update_flight(db: AsyncSession, flightnumber: str, update_data: FlightUpdate) -> Flight | None:
    """Update flight - like change flight status to delayed"""
    update_dict = update_data.model_dump(exclude_unset=True)
    if not update_dict:
        return await get_flight_by_number(db, flightnumber)
    stmt = update(DBFlight).where(DBFlight.flightnumber == flightnumber.upper()).values(**update_dict)
    result = await db.execute(stmt)
    if result.rowcount == 0:
        return None
    await db.commit()
    return await get_flight_by_number(db, flightnumber)

async def delete_flight(db: AsyncSession, flightnumber: str) -> bool:
    """Delete flight - but check no passengers first!"""
    # SAFETY: Check if passengers booked
    pass_result = await db.execute(select(DBPassenger).where(DBPassenger.flightnumber == flightnumber))
    if pass_result.scalars().first():
        return False  # Cannot delete - has passengers!
    
    result = await db.execute(delete(DBFlight).where(DBFlight.flightnumber == flightnumber))
    await db.commit()
    return result.rowcount > 0

async def get_all_passengers(db: AsyncSession) -> List[Passenger]:
    """Show all passengers - like passenger manifest"""
    result = await db.execute(select(DBPassenger))
    db_passengers = result.scalars().all()
    return [Passenger.model_validate(p.__dict__) for p in db_passengers]

async def create_passenger(db: AsyncSession, passenger_data: PassengerCreate) -> Passenger:
    """Book passenger - check flight exists first!"""
    # SAFETY: Flight must exist and not be cancelled
    flight = await get_flight_by_number(db, passenger_data.flightnumber)
    if not flight or flight.status == FlightStatus.cancelled:
        raise ValueError("Flight does not exist or is cancelled")
    
    db_passenger = DBPassenger(**passenger_data.model_dump())
    db.add(db_passenger)
    await db.commit()
    await db.refresh(db_passenger)
    return Passenger.model_validate(db_passenger.__dict__)
