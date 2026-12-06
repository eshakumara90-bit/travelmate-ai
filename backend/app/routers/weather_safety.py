"""Real-Time Weather Intelligence, Visit Suitability, Crowd Advisory & Travel Safety Assistant router."""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Attraction, Destination
from ..services.external_apis import get_weather_forecast

router = APIRouter(prefix="/api/intelligence", tags=["Weather & Travel Safety"])

_MONTH_NUM = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
}


def _is_month_in_season(best_season: str, month: int) -> bool:
    s = best_season.lower()
    if "year-round" in s:
        return True
    parts = [p.strip() for p in s.split("to")]
    if len(parts) == 2:
        start_m = next((v for k, v in _MONTH_NUM.items() if k in parts[0]), None)
        end_m = next((v for k, v in _MONTH_NUM.items() if k in parts[1]), None)
        if start_m and end_m:
            if start_m <= end_m:
                return start_m <= month <= end_m
            return month >= start_m or month <= end_m
    return True


def _build_visit_advisory(dest: Destination, weather: dict) -> dict:
    now = datetime.now()
    in_season = _is_month_in_season(dest.best_season, now.month)
    is_weekend = now.weekday() >= 5  # Saturday=5, Sunday=6
    rain_prob = weather.get("rain_probability", 0)
    temp = weather.get("temperature_c", 24)

    weekend_hotspots = {"Nandi Hills", "Coorg", "Chikmagalur", "Mysuru", "Goa", "Ooty", "Munnar", "Lonavala", "Manali", "Jaipur", "Udupi", "Gokarna"}
    if dest.name == "Nandi Hills":
        crowd_advisory = "Fully crowded on Saturday & Sunday (especially 5:00 AM–10:00 AM). Visit Tuesday–Thursday or reach the gate before 5:30 AM."
    elif dest.name == "Coorg":
        crowd_advisory = "Best time to visit Coorg is November and December (peak misty coffee season). Expect heavy weekend crowds on Saturday & Sunday."
    elif dest.name in weekend_hotspots:
        crowd_advisory = "High weekend crowd on Saturday & Sunday; weekdays (Tue–Thu) offer calmer sightseeing and lower hotel rates."
    else:
        crowd_advisory = "Moderate crowd expected; mornings (7:00 AM–10:00 AM) are best for photography."

    if not in_season:
        verdict = "Off-Season (Not Ideal)"
        is_best = False
        reason = f"Current month is outside peak season ({dest.best_season})."
    elif rain_prob >= 65:
        verdict = "Caution (Heavy Rain Forecast)"
        is_best = False
        reason = f"High rain probability ({rain_prob}%). Prefer indoor attractions or reschedule."
    elif is_weekend and dest.name in weekend_hotspots:
        verdict = "Good Weather, Heavy Weekend Crowd"
        is_best = True
        reason = f"In peak season ({dest.best_season}) with {temp}°C, but expect Saturday/Sunday rush."
    else:
        verdict = "Best Time to Visit Now"
        is_best = True
        reason = f"Peak season ({dest.best_season}), comfortable {temp}°C weather, and {rain_prob}% rain chance."

    return {
        "best_time_to_visit": dest.best_season,
        "is_best_time_right_now": is_best,
        "visit_verdict": verdict,
        "current_condition": f"{temp}°C, {rain_prob}% rain chance • {reason}",
        "crowd_advisory": crowd_advisory,
        "is_weekend_today": is_weekend,
    }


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
    weather["visit_advisory"] = _build_visit_advisory(dest, weather)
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
