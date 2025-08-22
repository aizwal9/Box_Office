import asyncio
import uuid

from fastapi import FastAPI, HTTPException

from datetime import datetime, timedelta, timezone
from threading import Lock

from models import EventResponse, EventCreateRequest, EventStatusResponse, HoldResponse, HoldCreateRequest, \
    BookingResponse, BookRequest
from state import events, holds, bookings, event_locks

app = FastAPI()


async def expire_holds():
    """
    Background Job that will be responsible for expiring holds
    """
    while True:
        await asyncio.sleep(10)
        now = datetime.now()

        for hold_id, hold in list(holds.items()):
            if now > hold['expires_at'] and not hold.get('booked', False):
                event_id = hold['event_id']

                with event_locks[event_id]:
                    events[event_id]['available'] += hold['qty']
                    events[event_id]['held'] -= hold['qty']
                    print(f"Hold {hold_id} expired. Released {hold['qty']} seats for event {event_id}")

                del holds[hold_id]


@app.on_event("startup")
async def startup_event():
    asyncio.create_task(expire_holds())


@app.post("/events", response_model=EventResponse)
def create_event(req: EventCreateRequest):
    event_id = uuid.uuid4()
    events[event_id] = {
        'name': req.name,
        'total': req.total_seats,
        'available': req.total_seats,
        'held': 0,
        'booked': 0,
        'created_at': datetime.now(timezone.utc)
    }

    event_locks[event_id] = Lock()

    return {
        'event_id': event_id,
        'total_seats': req.total_seats,
        'created_at': events[event_id]['created_at']
    }


@app.get("/events/{event_id}", response_model=EventStatusResponse)
def get_event(event_id: uuid.UUID):
    event = events.get(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    return {
        'total': event['total'],
        'available': event['available'],
        'held': event['held'],
        'booked': event['booked']
    }


@app.post("/holds", response_model=HoldResponse)
def create_hold(req: HoldCreateRequest):
    event = events.get(req.event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    lock = event_locks[req.event_id]

    with lock:
        if event['available'] < req.qty:
            raise HTTPException(status_code=400, detail="Not enough seats available")

        event['held'] += req.qty
        event['available'] -= req.qty

        hold_id = uuid.uuid4()
        expires_at = datetime.now() + timedelta(minutes=2)
        payment_token = str(uuid.uuid4())

        holds[hold_id] = {
            'event_id': req.event_id,
            'qty': req.qty,
            'expires_at': expires_at,
            'payment_token': payment_token
        }

    return {
        'hold_id': hold_id,
        'expires_at': expires_at,
        'payment_token': payment_token
    }


@app.post("/book", response_model=BookingResponse)
def book_seats(req: BookRequest):
    hold = holds.get(req.hold_id)

    existing_booking = next((booking for booking in bookings.values() if booking['hold_id'] == req.hold_id), None)
    if existing_booking:
        return {
            'booking_id': existing_booking['booking_id'],
        }

    if not hold:
        raise HTTPException(status_code=404, detail="Hold not found")

    if hold.get('booked'):
        raise HTTPException(status_code=400, detail="Hold already booked")

    if hold['expires_at'] < datetime.now():
        raise HTTPException(status_code=400, detail="Hold expired")

    if hold['payment_token'] != req.payment_token:
        raise HTTPException(status_code=400, detail="Invalid payment token")

    event_id = hold['event_id']
    lock = event_locks[event_id]
    with lock:
        event = events[event_id]
        event['held'] -= hold['qty']
        event['booked'] += hold['qty']

        booking_id = uuid.uuid4()
        bookings[booking_id] = {
            'hold_id': req.hold_id,
            'booking_id': booking_id,
            'event_id': event_id,
            'qty': hold['qty']
        }

        hold['booked'] = True

    return {'booking_id': booking_id}
