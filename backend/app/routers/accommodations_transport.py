"""Smart Accommodations (with NLP Review Sentiment) & Transportation Intelligence router."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..ml.predictor import ml_service
from ..models import Accommodation, Destination, Review, TransportOption, User
from ..schemas import ReviewCreateRequest
from ..security import get_current_user
from ..services.external_apis import haversine_km

router = APIRouter(prefix="/api/travel-options", tags=["Hotels, Reviews & Transport"])


@router.get("/hotels/{destination_id}")
def recommend_hotels(
    destination_id: int,
    max_price_inr: Optional[float] = None,
    accommodation_type: Optional[str] = None,
    db: Session = Depends(get_db),
):
    dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")

    q = db.query(Accommodation).filter(Accommodation.destination_id == destination_id)
    if max_price_inr is not None:
        q = q.filter(Accommodation.price_per_night_inr <= max_price_inr)
    if accommodation_type:
        q = q.filter(Accommodation.accommodation_type == accommodation_type)

    hotels = q.all()
    ranked = []
    for h in hotels:
        # Content-based composite score combining rating, sentiment, proximity, and price value
        price_score = max(0.2, 1.0 - (h.price_per_night_inr / 10000.0))
        dist_score = max(0.2, 1.0 - (h.distance_to_center_km / 15.0))
        composite = round((0.35 * (h.rating / 5.0) + 0.25 * h.sentiment_score + 0.20 * price_score + 0.20 * dist_score) * 100, 1)
        ranked.append({
            "id": h.id,
            "name": h.name,
            "accommodation_type": h.accommodation_type,
            "price_per_night_inr": h.price_per_night_inr,
            "rating": h.rating,
            "distance_to_center_km": h.distance_to_center_km,
            "facilities": h.facilities.split(","),
            "sentiment_score": h.sentiment_score,
            "composite_rank_score": composite,
            "data_source": h.data_source,
        })
    ranked.sort(key=lambda x: x["composite_rank_score"], reverse=True)
    return {"destination": dest.name, "hotels": ranked}


@router.get("/transport")
def compare_transport(
    destination_name: str,
    origin_city: str = Query("Bengaluru"),
    priority: str = Query("balanced"),  # cost | time | balanced
    db: Session = Depends(get_db),
):
    options = db.query(TransportOption).filter(TransportOption.destination_name.ilike(f"%{destination_name}%")).all()
    if not options:
        raise HTTPException(status_code=404, detail="No transport options found for this destination")

    results = []
    for o in options:
        if priority == "cost":
            score = round(10000.0 / max(100.0, o.estimated_cost_inr), 2)
        elif priority == "time":
            score = round(100.0 / max(0.5, o.duration_hours), 2)
        else:
            score = round(o.convenience_score * 20 - (o.estimated_cost_inr / 500.0) - o.duration_hours, 2)
        results.append({
            "id": o.id,
            "origin_city": origin_city,
            "destination_name": o.destination_name,
            "mode": o.mode,
            "operator_name": o.operator_name,
            "distance_km": o.distance_km,
            "duration_hours": o.duration_hours,
            "estimated_cost_inr": o.estimated_cost_inr,
            "convenience_score": o.convenience_score,
            "departure_window": o.departure_window,
            "recommendation_score": score,
            "data_source": o.data_source,
        })
    results.sort(key=lambda x: x["recommendation_score"], reverse=True)
    return {"origin_city": origin_city, "destination": destination_name, "priority": priority, "options": results}


@router.post("/reviews")
def submit_review(
    payload: ReviewCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    dest = db.query(Destination).filter(Destination.id == payload.destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")

    sentiment = ml_service.analyze_sentiment(payload.comment)
    rev = Review(
        destination_id=dest.id,
        user_id=current_user.id,
        author_name=current_user.full_name,
        rating=payload.rating,
        comment=payload.comment,
        sentiment_label=sentiment["label"],
        sentiment_confidence=sentiment["confidence"],
        is_approved=True,
    )
    db.add(rev)
    db.commit()
    db.refresh(rev)
    return {
        "review_id": rev.id,
        "sentiment": sentiment,
        "comment": rev.comment,
        "rating": rev.rating,
    }


@router.get("/reviews/{destination_id}")
def list_reviews(destination_id: int, db: Session = Depends(get_db)):
    reviews = (
        db.query(Review)
        .filter(Review.destination_id == destination_id, Review.is_approved.is_(True))
        .order_by(Review.created_at.desc())
        .all()
    )
    return {
        "reviews": [
            {
                "id": r.id,
                "author_name": r.author_name,
                "rating": r.rating,
                "comment": r.comment,
                "sentiment_label": r.sentiment_label,
                "sentiment_confidence": r.sentiment_confidence,
            }
            for r in reviews
        ]
    }


@router.get("/route-estimate")
def estimate_location_to_location_expenses(
    origin: str = Query(..., min_length=2),
    destination: str = Query(..., min_length=2),
    travelers: int = Query(1, ge=1, le=20),
    days: int = Query(3, ge=1, le=30),
    accommodation_type: str = Query("hotel"),
    db: Session = Depends(get_db),
):
    """Universal location-to-location model for Train, Bus, Flight & complete rough trip expenses."""
    orig_dest = db.query(Destination).filter(Destination.name.ilike(f"%{origin}%")).first()
    tgt_dest = db.query(Destination).filter(Destination.name.ilike(f"%{destination}%")).first()

    if not orig_dest or not tgt_dest:
        raise HTTPException(status_code=404, detail="Origin or destination not found in location catalog")

    distance_km = max(15.0, haversine_km(orig_dest.latitude, orig_dest.longitude, tgt_dest.latitude, tgt_dest.longitude))
    is_international = (orig_dest.region == "World") or (tgt_dest.region == "World") or (orig_dest.region != tgt_dest.region and "World" in (orig_dest.region, tgt_dest.region))
    overland_feasible = (not is_international) and distance_km <= 3000.0

    # 1. Rough Transport Models (realistic ₹50-₹200 local, ₹300-₹600 regional, ₹1000+ long-haul)
    bus_one_way = round(max(60.0, distance_km * 1.6), -1) if overland_feasible else None
    train_one_way = round(max(50.0, distance_km * 1.1), -1) if overland_feasible else None
    flight_rate = 6.2 if is_international else 4.0
    flight_one_way = round(max(2200.0, distance_km * flight_rate), -2)

    transport_models = {
        "bus": {
            "available": overland_feasible,
            "one_way_per_person_inr": bus_one_way,
            "round_trip_total_inr": round(bus_one_way * 2 * travelers, 2) if bus_one_way else None,
            "duration_hours": round(distance_km / 48.0, 1) if overland_feasible else None,
            "fare_range_note": f"₹{int(bus_one_way * 0.75)} (Ordinary) – ₹{int(bus_one_way * 1.35)} (AC Sleeper)" if bus_one_way else "N/A",
            "note": "Overland KSRTC / Intercity Bus estimate" if overland_feasible else "Not available for international/overseas route",
        },
        "train": {
            "available": overland_feasible,
            "one_way_per_person_inr": train_one_way,
            "round_trip_total_inr": round(train_one_way * 2 * travelers, 2) if train_one_way else None,
            "duration_hours": round(distance_km / 58.0, 1) if overland_feasible else None,
            "fare_range_note": f"₹{int(train_one_way * 0.55)} (Sleeper/2S) – ₹{int(train_one_way * 1.6)} (3AC)" if train_one_way else "N/A",
            "note": "Indian Railways Sleeper / 3AC estimate" if overland_feasible else "Not available for international/overseas route",
        },
        "flight": {
            "available": True,
            "one_way_per_person_inr": flight_one_way,
            "round_trip_total_inr": round(flight_one_way * 2 * travelers, 2),
            "duration_hours": round(max(1.0, distance_km / 720.0 + (2.5 if is_international else 1.2)), 1),
            "fare_range_note": f"₹{int(flight_one_way * 0.85)} – ₹{int(flight_one_way * 1.3)} (Economy)",
            "note": "International Airfare estimate" if is_international else "Domestic Economy Airfare estimate",
        },
    }

    # 2. Complete Rough Expenses Needed at Destination
    stay_mult = {"hostel": 0.35, "homestay": 0.55, "hotel": 0.85, "resort": 1.30}.get(accommodation_type, 0.85)
    rooms = max(1, (travelers + 1) // 2)
    nights = max(1, days - 1)
    nightly_rate = round(tgt_dest.avg_daily_cost_inr * stay_mult, -1)
    accommodation_inr = round(nightly_rate * nights * rooms, 2)
    food_inr = round(tgt_dest.avg_daily_cost_inr * 0.28 * days * travelers, 2)
    local_transport_inr = round(tgt_dest.avg_daily_cost_inr * 0.12 * days * travelers, 2)
    activities_inr = round(tgt_dest.avg_daily_cost_inr * 0.16 * days * travelers, 2)
    visa_insurance_inr = round(4500.0 * travelers, 2) if is_international else 0.0
    emergency_buffer_inr = round((accommodation_inr + food_inr + local_transport_inr + activities_inr) * 0.10, 2)

    non_transport_total = accommodation_inr + food_inr + local_transport_inr + activities_inr + visa_insurance_inr + emergency_buffer_inr

    # 3. Practical Expenditure Tiers (Budget ₹200-₹600/₹1000+ guide per person per day)
    budget_daily_pp = round(max(450.0, tgt_dest.avg_daily_cost_inr * 0.55), -1)
    standard_daily_pp = round(tgt_dest.avg_daily_cost_inr, -1)
    comfort_daily_pp = round(tgt_dest.avg_daily_cost_inr * 1.65, -1)
    expenditure_tiers = {
        "budget_tier": {
            "label": "Budget / Backpacker",
            "per_day_per_person_inr": budget_daily_pp,
            "breakdown_tip": "Hostel/dorm + local street food/thali (₹200-₹400/day) + local bus/auto (₹150-₹250/day)",
        },
        "standard_tier": {
            "label": "Standard / Moderate",
            "per_day_per_person_inr": standard_daily_pp,
            "breakdown_tip": "Homestay/3-star hotel + restaurant meals (₹500-₹800/day) + cab/scooter + paid attractions",
        },
        "comfort_tier": {
            "label": "Comfort / Premium",
            "per_day_per_person_inr": comfort_daily_pp,
            "breakdown_tip": "Resort/4-star stay + fine dining (₹1000+/day) + private cab/tours",
        },
    }

    # Totals by chosen transport mode
    total_by_mode = {
        mode: (round(non_transport_total + info["round_trip_total_inr"], 2) if info["available"] else None)
        for mode, info in transport_models.items()
    }

    ml_pred = ml_service.predict_budget(
        days=days,
        num_travelers=travelers,
        distance_km=min(distance_km, 2200.0),
        travel_style=tgt_dest.category,
        transport_mode="train" if overland_feasible else "flight",
        accommodation_type=accommodation_type if accommodation_type in ("hostel", "homestay", "hotel", "resort") else "hotel",
    )

    hotels = (
        db.query(Accommodation)
        .filter(Accommodation.destination_id == tgt_dest.id)
        .order_by(Accommodation.price_per_night_inr.asc())
        .all()
    )
    all_hotel_room_options = [
        {
            "id": h.id,
            "name": h.name,
            "type": h.accommodation_type,
            "rating": h.rating,
            "price_per_room_night_inr": h.price_per_night_inr,
            "rooms_needed": rooms,
            "nights": nights,
            "total_stay_cost_inr": round(h.price_per_night_inr * rooms * nights, 2),
            "per_person_stay_inr": round((h.price_per_night_inr * rooms * nights) / travelers, 2),
            "facilities": h.facilities.split(","),
        }
        for h in hotels
    ]

    return {
        "origin": {"name": orig_dest.name, "region": orig_dest.region, "state_or_country": orig_dest.state_or_country},
        "destination": {"name": tgt_dest.name, "region": tgt_dest.region, "state_or_country": tgt_dest.state_or_country},
        "distance_km": distance_km,
        "is_international": is_international,
        "days": days,
        "nights": nights,
        "travelers": travelers,
        "rooms_needed": rooms,
        "all_hotel_room_options": all_hotel_room_options,
        "transport_models": transport_models,
        "rough_expenses_needed_inr": {
            "accommodation": accommodation_inr,
            "food_and_dining": food_inr,
            "local_transport": local_transport_inr,
            "activities_and_entry": activities_inr,
            "visa_and_insurance": visa_insurance_inr,
            "emergency_buffer_10pct": emergency_buffer_inr,
            "subtotal_excluding_travel": round(non_transport_total, 2),
        },
        "total_estimated_trip_cost_by_mode_inr": total_by_mode,
        "expenditure_tiers": expenditure_tiers,
        "ml_budget_prediction": ml_pred,
        "data_source": "distance_cost_model + ml_prediction",
    }
