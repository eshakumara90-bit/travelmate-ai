"""Trips, AI itinerary generation, budget/date regeneration, route optimization, and export router."""
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Accommodation, Activity, Attraction, Destination, Itinerary, TransportOption, Trip, User
from ..schemas import TripPlanRequest, TripRegenerateRequest
from ..security import get_current_user
from ..services.external_apis import optimize_attraction_route
from ..services.itinerary_engine import generate_smart_itinerary

router = APIRouter(prefix="/api/trips", tags=["Trips & Itinerary Planner"])


def _persist_itinerary_days(db: Session, trip_id: int, days_data: list) -> None:
    db.query(Itinerary).filter(Itinerary.trip_id == trip_id).delete()
    db.flush()
    for day_obj in days_data:
        itin = Itinerary(
            trip_id=trip_id,
            day_number=day_obj["day_number"],
            plan_date=date.fromisoformat(day_obj["plan_date"]),
            theme=day_obj["theme"],
            estimated_day_cost_inr=day_obj["estimated_day_cost_inr"],
            weather_summary=day_obj["weather_summary"],
        )
        db.add(itin)
        db.flush()
        for seq, act in enumerate(day_obj["activities"], start=1):
            db.add(Activity(
                itinerary_id=itin.id,
                time_slot=act["time_slot"],
                title=act["title"],
                description=act["description"],
                category=act["category"],
                estimated_cost_inr=act["estimated_cost_inr"],
                latitude=act.get("latitude"),
                longitude=act.get("longitude"),
                is_indoor=act.get("is_indoor", False),
                sequence_order=seq,
            ))


@router.post("/plan")
def create_and_plan_trip(
    payload: TripPlanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=400, detail="End date must be on or after start date")

    dest = db.query(Destination).filter(Destination.name.ilike(f"%{payload.destination_name}%")).first()
    if not dest:
        raise HTTPException(status_code=404, detail=f"Destination '{payload.destination_name}' not found")

    attractions = db.query(Attraction).filter(Attraction.destination_id == dest.id).all()
    transport = (
        db.query(TransportOption)
        .filter(TransportOption.destination_name == dest.name, TransportOption.mode == payload.transport_mode)
        .first()
    )
    accom = (
        db.query(Accommodation)
        .filter(Accommodation.destination_id == dest.id, Accommodation.accommodation_type == payload.accommodation_type)
        .first()
    )

    plan = generate_smart_itinerary(
        origin_city=payload.origin_city,
        destination=dest,
        attractions=attractions,
        start_date=payload.start_date,
        end_date=payload.end_date,
        num_travelers=payload.num_travelers,
        total_budget_inr=payload.total_budget_inr,
        transport_option=transport,
        accommodation=accom,
        food_preference=payload.food_preference,
    )

    trip_id = None
    if payload.save_to_db:
        trip = Trip(
            user_id=current_user.id,
            destination_id=dest.id,
            title=f"{plan['num_days']}-Day Trip to {dest.name}",
            origin_city=payload.origin_city,
            destination_name=dest.name,
            start_date=payload.start_date,
            end_date=payload.end_date,
            num_travelers=payload.num_travelers,
            total_budget_inr=payload.total_budget_inr,
            estimated_cost_inr=plan["estimated_total_inr"],
            travel_style=payload.travel_style,
            transport_mode=payload.transport_mode,
            accommodation_type=payload.accommodation_type,
            food_preference=payload.food_preference,
            status="planned",
        )
        db.add(trip)
        db.flush()
        _persist_itinerary_days(db, trip.id, plan["days"])
        db.commit()
        trip_id = trip.id

    return {"trip_id": trip_id, "plan": plan}


@router.get("")
def list_user_trips(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    trips = db.query(Trip).filter(Trip.user_id == current_user.id).order_by(Trip.created_at.desc()).all()
    return {
        "trips": [
            {
                "id": t.id,
                "title": t.title,
                "origin_city": t.origin_city,
                "destination_name": t.destination_name,
                "start_date": t.start_date.isoformat(),
                "end_date": t.end_date.isoformat(),
                "num_travelers": t.num_travelers,
                "total_budget_inr": t.total_budget_inr,
                "estimated_cost_inr": t.estimated_cost_inr,
                "transport_mode": t.transport_mode,
                "accommodation_type": t.accommodation_type,
                "status": t.status,
            }
            for t in trips
        ]
    }


@router.get("/{trip_id}")
def get_trip_detail(trip_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    itins = db.query(Itinerary).filter(Itinerary.trip_id == trip.id).order_by(Itinerary.day_number.asc()).all()
    days = []
    for it in itins:
        acts = db.query(Activity).filter(Activity.itinerary_id == it.id).order_by(Activity.sequence_order.asc()).all()
        days.append({
            "day_number": it.day_number,
            "plan_date": it.plan_date.isoformat() if it.plan_date else None,
            "theme": it.theme,
            "estimated_day_cost_inr": it.estimated_day_cost_inr,
            "weather_summary": it.weather_summary,
            "activities": [
                {
                    "time_slot": a.time_slot,
                    "title": a.title,
                    "description": a.description,
                    "category": a.category,
                    "estimated_cost_inr": a.estimated_cost_inr,
                    "latitude": a.latitude,
                    "longitude": a.longitude,
                    "is_indoor": a.is_indoor,
                }
                for a in acts
            ],
        })
    return {"trip": {"id": trip.id, "title": trip.title, "destination_name": trip.destination_name, "origin_city": trip.origin_city, "total_budget_inr": trip.total_budget_inr, "estimated_cost_inr": trip.estimated_cost_inr, "start_date": trip.start_date.isoformat(), "end_date": trip.end_date.isoformat()}, "days": days}


@router.post("/{trip_id}/regenerate")
def regenerate_trip_itinerary(
    trip_id: int,
    payload: TripRegenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Regenerate itinerary when budget or dates change while preserving all other user preferences."""
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    if payload.new_budget_inr:
        trip.total_budget_inr = payload.new_budget_inr
    if payload.new_start_date:
        trip.start_date = payload.new_start_date
    if payload.new_end_date:
        trip.end_date = payload.new_end_date

    dest = db.query(Destination).filter(Destination.name == trip.destination_name).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")

    attractions = db.query(Attraction).filter(Attraction.destination_id == dest.id).all()
    transport = db.query(TransportOption).filter(TransportOption.destination_name == dest.name, TransportOption.mode == trip.transport_mode).first()
    accom = db.query(Accommodation).filter(Accommodation.destination_id == dest.id, Accommodation.accommodation_type == trip.accommodation_type).first()

    plan = generate_smart_itinerary(
        origin_city=trip.origin_city,
        destination=dest,
        attractions=attractions,
        start_date=trip.start_date,
        end_date=trip.end_date,
        num_travelers=trip.num_travelers,
        total_budget_inr=trip.total_budget_inr,
        transport_option=transport,
        accommodation=accom,
        food_preference=trip.food_preference,
    )
    trip.estimated_cost_inr = plan["estimated_total_inr"]
    _persist_itinerary_days(db, trip.id, plan["days"])
    db.commit()
    return {"message": "Itinerary regenerated with updated constraints", "plan": plan}


@router.get("/route-optimize/{destination_id}")
def optimize_destination_route(destination_id: int, db: Session = Depends(get_db)):
    dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    attrs = db.query(Attraction).filter(Attraction.destination_id == dest.id).all()
    stops = [{"id": a.id, "name": a.name, "latitude": a.latitude, "longitude": a.longitude, "category": a.category} for a in attrs]
    return {"destination": dest.name, **optimize_attraction_route(stops)}


@router.get("/{trip_id}/export", response_class=HTMLResponse)
def export_printable_itinerary(trip_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    detail = get_trip_detail(trip_id, current_user, db)
    t = detail["trip"]
    days_html = ""
    for d in detail["days"]:
        acts_html = "".join(
            f"<li><strong>{a['time_slot']}</strong> — {a['title']} (₹{int(a['estimated_cost_inr'])})<br/><small>{a['description'] or ''}</small></li>"
            for a in d["activities"]
        )
        days_html += f"<h3>Day {d['day_number']}: {d['theme']} ({d['plan_date']})</h3><p><em>{d['weather_summary'] or ''}</em></p><ul>{acts_html}</ul>"
    return f"""<!DOCTYPE html><html><head><title>{t['title']}</title>
    <style>body{{font-family:Arial,sans-serif;max-width:800px;margin:24px auto;line-height:1.5}}h1{{color:#0f766e}}</style>
    </head><body><h1>{t['title']}</h1>
    <p><strong>Route:</strong> {t['origin_city']} → {t['destination_name']} | <strong>Dates:</strong> {t['start_date']} to {t['end_date']} | <strong>Budget:</strong> ₹{int(t['total_budget_inr'])} (Est: ₹{int(t['estimated_cost_inr'])})</p>
    {days_html}</body></html>"""
