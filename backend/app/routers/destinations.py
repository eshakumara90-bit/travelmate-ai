"""Destinations discovery, ML recommendations, similarity, comparison, and saved places router."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..ml.predictor import ml_service
from ..models import Attraction, Destination, Recommendation, SavedPlace, User
from ..schemas import DestinationRecommendationRequest
from ..security import get_current_user, get_optional_user

router = APIRouter(prefix="/api/destinations", tags=["Destinations & ML Recommendations"])


def _dest_dict(d: Destination) -> dict:
    return {
        "id": d.id,
        "name": d.name,
        "state_or_country": d.state_or_country,
        "region": d.region,
        "description": d.description,
        "category": d.category,
        "best_season": d.best_season,
        "avg_daily_cost_inr": d.avg_daily_cost_inr,
        "safety_score": d.safety_score,
        "popularity_score": d.popularity_score,
        "ideal_days": d.ideal_days,
        "climate": d.climate,
        "family_friendly": d.family_friendly,
        "solo_friendly": d.solo_friendly,
        "latitude": d.latitude,
        "longitude": d.longitude,
        "image_url": d.image_url,
    }


@router.get("")
def list_destinations(
    search: Optional[str] = None,
    region: Optional[str] = None,
    category: Optional[str] = None,
    climate: Optional[str] = None,
    max_daily_cost: Optional[float] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
):
    q = db.query(Destination)
    if search:
        q = q.filter(Destination.name.ilike(f"%{search}%") | Destination.description.ilike(f"%{search}%") | Destination.state_or_country.ilike(f"%{search}%"))
    if region:
        q = q.filter(Destination.region.ilike(region))
    if category:
        q = q.filter(Destination.category == category)
    if climate:
        q = q.filter(Destination.climate == climate)
    if max_daily_cost is not None:
        q = q.filter(Destination.avg_daily_cost_inr <= max_daily_cost)

    total = q.count()
    items = q.order_by(Destination.popularity_score.desc()).offset((page - 1) * limit).limit(limit).all()
    return {"total": total, "page": page, "limit": limit, "items": [_dest_dict(d) for d in items]}


@router.get("/compare")
def compare_destinations(dest_a: str, dest_b: str, db: Session = Depends(get_db)):
    a = db.query(Destination).filter(Destination.name.ilike(f"%{dest_a}%")).first()
    b = db.query(Destination).filter(Destination.name.ilike(f"%{dest_b}%")).first()
    if not a or not b:
        raise HTTPException(status_code=404, detail="One or both destinations not found")
    return {"destination_a": _dest_dict(a), "destination_b": _dest_dict(b)}


@router.post("/recommend")
def recommend_destinations(
    payload: DestinationRecommendationRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    all_dests = db.query(Destination).all()
    recs = ml_service.recommend_destinations(
        destinations=all_dests,
        budget_inr=payload.budget_inr,
        days=payload.days,
        preferred_category=payload.preferred_category,
        preferred_climate=payload.preferred_climate,
        travel_party=payload.travel_party,
        algorithm=payload.algorithm,
        top_k=payload.top_k,
    )

    if current_user:
        for r in recs[:3]:
            db.add(Recommendation(
                user_id=current_user.id,
                destination_id=r["destination"].id,
                algorithm=r["algorithm"],
                match_score=r["match_score"],
                reason=r["reason"],
            ))
        db.commit()

    return {
        "algorithm": payload.algorithm,
        "recommendations": [
            {
                **_dest_dict(r["destination"]),
                "match_score": r["match_score"],
                "cluster_id": r["cluster_id"],
                "estimated_trip_cost_inr": r["estimated_trip_cost_inr"],
                "within_budget": r["within_budget"],
                "reason": r["reason"],
            }
            for r in recs
        ],
    }


@router.get("/{destination_id}")
def get_destination_detail(destination_id: int, db: Session = Depends(get_db)):
    dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    all_dests = db.query(Destination).all()
    attractions = db.query(Attraction).filter(Attraction.destination_id == dest.id).all()
    similar = ml_service.similar_destinations(dest, all_dests, top_k=3)
    return {
        "destination": _dest_dict(dest),
        "attractions": [
            {
                "id": a.id,
                "name": a.name,
                "category": a.category,
                "description": a.description,
                "entry_fee_inr": a.entry_fee_inr,
                "avg_visit_hours": a.avg_visit_hours,
                "is_indoor": a.is_indoor,
                "rating": a.rating,
                "latitude": a.latitude,
                "longitude": a.longitude,
            }
            for a in attractions
        ],
        "similar_destinations": similar,
    }


@router.post("/{destination_id}/save")
def save_place(destination_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    existing = db.query(SavedPlace).filter(
        SavedPlace.user_id == current_user.id, SavedPlace.destination_id == destination_id
    ).first()
    if not existing:
        db.add(SavedPlace(user_id=current_user.id, destination_id=destination_id))
        db.commit()
    return {"message": f"{dest.name} saved to favourites"}


@router.get("/saved/list")
def list_saved_places(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    saved = db.query(SavedPlace).filter(SavedPlace.user_id == current_user.id).all()
    dest_ids = [s.destination_id for s in saved]
    dests = db.query(Destination).filter(Destination.id.in_(dest_ids)).all() if dest_ids else []
    return {"saved": [_dest_dict(d) for d in dests]}
