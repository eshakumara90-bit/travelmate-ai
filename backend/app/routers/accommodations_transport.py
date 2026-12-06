"""Smart Accommodations (with NLP Review Sentiment) & Transportation Intelligence router."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..ml.predictor import ml_service
from ..models import Accommodation, Destination, Review, TransportOption, User
from ..schemas import ReviewCreateRequest
from ..security import get_current_user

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
