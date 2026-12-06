"""Real-Time Weather Intelligence & Travel Safety Assistant router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Attraction, Destination
from ..services.external_apis import get_weather_forecast

router = APIRouter(prefix="/api/intelligence", tags=["Weather & Travel Safety"])


@router.get("/weather/{destination_id}")
def get_destination_weather(destination_id: int, db: Session = Depends(get_db)):
    dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")

    weather = get_weather_forecast(dest.name, dest.latitude, dest.longitude)
    indoor_alts = (
        db.query(Attraction)
        .filter(Attraction.destination_id == dest.id, Attraction.is_indoor.is_(True))
        .all()
    )
    weather["rain_alternative_activities"] = [
        {"id": a.id, "name": a.name, "category": a.category, "description": a.description}
        for a in indoor_alts
    ]
    return weather


@router.get("/safety/{destination_id}")
def get_safety_info(destination_id: int, db: Session = Depends(get_db)):
    dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")

    return {
        "destination": dest.name,
        "safety_score": dest.safety_score,
        "local_safety_notes": dest.local_safety_notes,
        "emergency_contacts": {
            "national_emergency": dest.emergency_police or "112",
            "ambulance": dest.emergency_ambulance or "108",
            "tourist_helpline": "1363",
            "women_helpline": "1091",
        },
        "nearby_essential_services": [
            {"type": "Hospital", "name": f"{dest.name} District Civil Hospital", "distance_km": 2.4, "open_24x7": True},
            {"type": "Pharmacy", "name": f"{dest.name} Central MedPlus Pharmacy", "distance_km": 1.1, "open_24x7": True},
            {"type": "Police Station", "name": f"{dest.name} Town Police Station", "distance_km": 1.5, "open_24x7": True},
        ],
        "travel_document_checklist": [
            "Government Photo ID (Aadhaar / Passport / Driving License)",
            "Confirmed Hotel & Transport Tickets (Offline PDF)",
            "Emergency Contact Card & Medical Prescriptions",
            "UPI / Cash Reserve for Rural Areas",
        ],
    }
