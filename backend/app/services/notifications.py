"""Smart notifications and alert generation service."""
from datetime import date, timedelta
from sqlalchemy.orm import Session

from ..models import Document, Expense, Notification, Trip


def generate_smart_alerts_for_user(db: Session, user_id: int) -> int:
    """Scan user trips, expenses, and documents to generate actionable smart alerts."""
    created = 0
    trips = db.query(Trip).filter(Trip.user_id == user_id).all()

    for t in trips:
        spent = sum(e.amount_inr for e in db.query(Expense).filter(Expense.trip_id == t.id).all())
        if spent > t.total_budget_inr * 0.85:
            exists = db.query(Notification).filter(
                Notification.user_id == user_id,
                Notification.alert_type == "budget",
                Notification.title.contains(t.destination_name),
            ).first()
            if not exists:
                pct = round((spent / max(1.0, t.total_budget_inr)) * 100, 1)
                db.add(Notification(
                    user_id=user_id,
                    alert_type="budget",
                    title=f"Budget Alert: {t.destination_name} ({pct}% used)",
                    message=f"You have spent ₹{int(spent)} of your ₹{int(t.total_budget_inr)} budget.",
                    severity="warning" if pct < 100 else "critical",
                ))
                created += 1

    # Document expiry alerts
    soon = date.today() + timedelta(days=30)
    docs = db.query(Document).filter(Document.user_id == user_id, Document.expiry_date.isnot(None)).all()
    for d in docs:
        if d.expiry_date <= soon:
            exists = db.query(Notification).filter(
                Notification.user_id == user_id,
                Notification.alert_type == "document_expiry",
                Notification.title.contains(d.filename),
            ).first()
            if not exists:
                db.add(Notification(
                    user_id=user_id,
                    alert_type="document_expiry",
                    title=f"Document Expiry Reminder: {d.filename}",
                    message=f"Document expires on {d.expiry_date.isoformat()}. Please renew or update.",
                    severity="warning",
                ))
                created += 1

    if created:
        db.commit()
    return created
