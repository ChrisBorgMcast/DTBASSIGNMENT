from fastapi import FastAPI, HTTPException, UploadFile, File
import os
from dotenv import load_dotenv
import motor.motor_asyncio
from pydantic import BaseModel
from typing import Optional, List
from bson import ObjectId
from datetime import datetime
import io
from fastapi.responses import StreamingResponse

load_dotenv()

app = FastAPI()

MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise RuntimeError("MONGO_URI not found. Check your .env file.")

client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
db = client.event_management_db


class Event(BaseModel):
    name: str
    description: str
    date: str
    venue_id: str
    max_attendees: int


class Venue(BaseModel):
    name: str
    address: str
    capacity: int


class Attendee(BaseModel):
    name: str
    email: str
    phone: str


class Booking(BaseModel):
    event_id: str
    attendee_id: str
    ticket_type: str
    quantity: int


def fix_id(doc):
    """Convert MongoDB ObjectId to string"""
    if doc:
        doc["_id"] = str(doc["_id"])
    return doc


@app.get("/")
def root():
    return {"status": "ok"}


@app.get("/db-test")
async def db_test():
    collections = await db.list_collection_names()
    return {
        "connected": True,
        "collections": collections
    }


@app.post("/events")
async def create_event(event: Event):
    result = await db.events.insert_one(event.dict())
    return {"message": "Event created", "id": str(result.inserted_id)}


@app.get("/events")
async def get_events():
    events = await db.events.find().to_list(100)
    return [fix_id(e) for e in events]


@app.get("/events/{event_id}")
async def get_event(event_id: str):
    try:
        event = await db.events.find_one({"_id": ObjectId(event_id)})
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        return fix_id(event)
    except:
        raise HTTPException(status_code=400, detail="Invalid event ID")


@app.put("/events/{event_id}")
async def update_event(event_id: str, event: Event):
    try:
        result = await db.events.update_one({"_id": ObjectId(event_id)}, {"$set": event.dict()})
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Event not found")
        return {"message": "Event updated"}
    except:
        raise HTTPException(status_code=400, detail="Invalid event ID")


@app.delete("/events/{event_id}")
async def delete_event(event_id: str):
    try:
        result = await db.events.delete_one({"_id": ObjectId(event_id)})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Event not found")
        return {"message": "Event deleted"}
    except:
        raise HTTPException(status_code=400, detail="Invalid event ID")


# ========== VENUES ==========

@app.post("/venues")
async def create_venue(venue: Venue):
    result = await db.venues.insert_one(venue.dict())
    return {"message": "Venue created", "id": str(result.inserted_id)}


@app.get("/venues")
async def get_venues():
    venues = await db.venues.find().to_list(100)
    return [fix_id(v) for v in venues]


@app.get("/venues/{venue_id}")
async def get_venue(venue_id: str):
    try:
        venue = await db.venues.find_one({"_id": ObjectId(venue_id)})
        if not venue:
            raise HTTPException(status_code=404, detail="Venue not found")
        return fix_id(venue)
    except:
        raise HTTPException(status_code=400, detail="Invalid venue ID")


@app.put("/venues/{venue_id}")
async def update_venue(venue_id: str, venue: Venue):
    try:
        result = await db.venues.update_one({"_id": ObjectId(venue_id)}, {"$set": venue.dict()})
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Venue not found")
        return {"message": "Venue updated"}
    except:
        raise HTTPException(status_code=400, detail="Invalid venue ID")


@app.delete("/venues/{venue_id}")
async def delete_venue(venue_id: str):
    try:
        result = await db.venues.delete_one({"_id": ObjectId(venue_id)})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Venue not found")
        return {"message": "Venue deleted"}
    except:
        raise HTTPException(status_code=400, detail="Invalid venue ID")


# ========== ATTENDEES ==========

@app.post("/attendees")
async def create_attendee(attendee: Attendee):
    result = await db.attendees.insert_one(attendee.dict())
    return {"message": "Attendee created", "id": str(result.inserted_id)}


@app.get("/attendees")
async def get_attendees():
    attendees = await db.attendees.find().to_list(100)
    return [fix_id(a) for a in attendees]


@app.get("/attendees/{attendee_id}")
async def get_attendee(attendee_id: str):
    try:
        attendee = await db.attendees.find_one({"_id": ObjectId(attendee_id)})
        if not attendee:
            raise HTTPException(status_code=404, detail="Attendee not found")
        return fix_id(attendee)
    except:
        raise HTTPException(status_code=400, detail="Invalid attendee ID")


@app.put("/attendees/{attendee_id}")
async def update_attendee(attendee_id: str, attendee: Attendee):
    try:
        result = await db.attendees.update_one({"_id": ObjectId(attendee_id)}, {"$set": attendee.dict()})
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Attendee not found")
        return {"message": "Attendee updated"}
    except:
        raise HTTPException(status_code=400, detail="Invalid attendee ID")


@app.delete("/attendees/{attendee_id}")
async def delete_attendee(attendee_id: str):
    try:
        result = await db.attendees.delete_one({"_id": ObjectId(attendee_id)})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Attendee not found")
        return {"message": "Attendee deleted"}
    except:
        raise HTTPException(status_code=400, detail="Invalid attendee ID")


# ========== BOOKINGS ==========

@app.post("/bookings")
async def create_booking(booking: Booking):
    result = await db.bookings.insert_one(booking.dict())
    return {"message": "Booking created", "id": str(result.inserted_id)}


@app.get("/bookings")
async def get_bookings():
    bookings = await db.bookings.find().to_list(100)
    return [fix_id(b) for b in bookings]


@app.get("/bookings/{booking_id}")
async def get_booking(booking_id: str):
    try:
        booking = await db.bookings.find_one({"_id": ObjectId(booking_id)})
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        return fix_id(booking)
    except:
        raise HTTPException(status_code=400, detail="Invalid booking ID")


@app.put("/bookings/{booking_id}")
async def update_booking(booking_id: str, booking: Booking):
    try:
        result = await db.bookings.update_one({"_id": ObjectId(booking_id)}, {"$set": booking.dict()})
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Booking not found")
        return {"message": "Booking updated"}
    except:
        raise HTTPException(status_code=400, detail="Invalid booking ID")


@app.delete("/bookings/{booking_id}")
async def delete_booking(booking_id: str):
    try:
        result = await db.bookings.delete_one({"_id": ObjectId(booking_id)})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Booking not found")
        return {"message": "Booking deleted"}
    except:
        raise HTTPException(status_code=400, detail="Invalid booking ID")


# ========== MEDIA - EVENT POSTERS ==========

@app.post("/events/{event_id}/poster")
async def upload_event_poster(event_id: str, file: UploadFile = File(...)):
    content = await file.read()
    
    doc = {
        "event_id": event_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "content": content,
        "uploaded_at": datetime.utcnow()
    }
    
    result = await db.event_posters.insert_one(doc)
    return {"message": "Poster uploaded", "id": str(result.inserted_id)}


@app.get("/events/{event_id}/poster")
async def get_event_poster(event_id: str):
    poster = await db.event_posters.find_one({"event_id": event_id})
    if not poster:
        raise HTTPException(status_code=404, detail="Poster not found")
    
    return StreamingResponse(
        io.BytesIO(poster["content"]),
        media_type=poster["content_type"]
    )


# ========== MEDIA - PROMO VIDEOS ==========

@app.post("/events/{event_id}/video")
async def upload_promo_video(event_id: str, file: UploadFile = File(...)):
    content = await file.read()
    
    doc = {
        "event_id": event_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "content": content,
        "uploaded_at": datetime.utcnow()
    }
    
    result = await db.promo_videos.insert_one(doc)
    return {"message": "Promo video uploaded", "id": str(result.inserted_id)}


@app.get("/events/{event_id}/video")
async def get_promo_video(event_id: str):
    video = await db.promo_videos.find_one({"event_id": event_id})
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    return StreamingResponse(
        io.BytesIO(video["content"]),
        media_type=video["content_type"]
    )


# ========== MEDIA - VENUE PHOTOS ==========

@app.post("/venues/{venue_id}/photo")
async def upload_venue_photo(venue_id: str, file: UploadFile = File(...)):
    content = await file.read()
    
    doc = {
        "venue_id": venue_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "content": content,
        "uploaded_at": datetime.utcnow()
    }
    
    result = await db.venue_photos.insert_one(doc)
    return {"message": "Venue photo uploaded", "id": str(result.inserted_id)}


@app.get("/venues/{venue_id}/photo")
async def get_venue_photo(venue_id: str):
    photo = await db.venue_photos.find_one({"venue_id": venue_id})
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found")
    
    return StreamingResponse(
        io.BytesIO(photo["content"]),
        media_type=photo["content_type"]
    )
