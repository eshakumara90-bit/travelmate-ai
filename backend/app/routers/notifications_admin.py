"""Smart Notifications & Admin Management Dashboard router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..ml.predictor import ml_service
from ..models import Destination, Document, Expense, Notification, Review, Trip, User
from ..schemas import DestinationCreateRequest
from ..security import get_current_user, require_admin
from ..services.notifications import generate_smart_alerts_for_user

router = APIRouter(tags=["Notifications & Admin"])


@router.get("/api/notifications")
def list_notifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    generate_smart_alerts_for_user(db, current_user.id)
    notes = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .all()
    )
    return {
        "notifications": [
            {
                "id": n.id,
                "alert_type": n.alert_type,
                "title": n.title,
                "message": n.message,
                "severity": n.severity,
                "is_read": n.is_read,
                "created_at": n.created_at.isoformat(),
            }
            for n in notes
        ]
    }


@router.post("/api/notifications/{notif_id}/read")
def mark_notification_read(notif_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    n = db.query(Notification).filter(Notification.id == notif_id, Notification.user_id == current_user.id).first()
    if not n:
        raise HTTPException(status_code=404, detail="Notification not found")
    n.is_read = True
    db.commit()
    return {"message": "Marked as read"}


@router.get("/api/admin/overview")
def admin_overview(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    ml_service.ensure_loaded()
    return {
        "system_stats": {
            "total_users": db.query(User).count(),
            "total_destinations": db.query(Destination).count(),
            "total_trips": db.query(Trip).count(),
            "total_expenses": db.query(Expense).count(),
            "total_documents": db.query(Document).count(),
            "total_reviews": db.query(Review).count(),
        },
        "ml_model_metrics": ml_service.metrics,
        "recent_users": [
            {"id": u.id, "email": u.email, "full_name": u.full_name, "role": u.role, "is_active": u.is_active}
            for u in db.query(User).order_by(User.created_at.desc()).limit(10).all()
        ],
        "reviews_for_moderation": [
            {
                "id": r.id,
                "destination_id": r.destination_id,
                "author_name": r.author_name,
                "rating": r.rating,
                "comment": r.comment,
                "sentiment_label": r.sentiment_label,
                "is_approved": r.is_approved,
            }
            for r in db.query(Review).order_by(Review.created_at.desc()).limit(15).all()
        ],
    }


@router.post("/api/admin/destinations")
def admin_add_destination(
    payload: DestinationCreateRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if db.query(Destination).filter(Destination.name == payload.name).first():
        raise HTTPException(status_code=409, detail="Destination already exists")
    dest = Destination(**payload.model_dump())
    db.add(dest)
    db.commit()
    db.refresh(dest)
    return {"id": dest.id, "name": dest.name}


@router.patch("/api/admin/reviews/{review_id}/toggle")
def admin_toggle_review(review_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rev = db.query(Review).filter(Review.id == review_id).first()
    if not rev:
        raise HTTPException(status_code=404, detail="Review not found")
    rev.is_approved = not rev.is_approved
    db.commit()
    return {"id": rev.id, "is_approved": rev.is_approved}
