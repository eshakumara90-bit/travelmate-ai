"""ML Budget Prediction, Expense Management, Receipt OCR, Anomaly Detection, and CSV Export router."""
import csv
import io
from datetime import date
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..ml.predictor import ml_service
from ..models import Destination, Expense, Trip, User
from ..schemas import BudgetPredictRequest, ExpenseCreateRequest
from ..security import get_current_user
from ..services.external_apis import haversine_km
from ..services.receipt_ocr import parse_receipt_text

router = APIRouter(prefix="/api/budget", tags=["Budget & Expense Manager"])


@router.post("/predict")
def predict_trip_budget(payload: BudgetPredictRequest, db: Session = Depends(get_db)):
    dest = db.query(Destination).filter(Destination.name.ilike(f"%{payload.destination_name}%")).first()
    dist_km = payload.distance_km
    if dist_km is None:
        if dest:
            dist_km = haversine_km(12.9716, 77.5946, dest.latitude, dest.longitude)
        else:
            dist_km = 320.0

    prediction = ml_service.predict_budget(
        days=payload.days,
        num_travelers=payload.num_travelers,
        distance_km=max(100.0, dist_km),
        travel_style=payload.travel_style,
        transport_mode=payload.transport_mode,
        accommodation_type=payload.accommodation_type,
    )
    prediction["algorithm_comparison"] = ml_service.metrics.get("budget_prediction", {}).get("comparison", {})
    return prediction


@router.post("/expenses")
def add_expense(
    payload: ExpenseCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = db.query(Trip).filter(Trip.id == payload.trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    category = payload.category or ml_service.categorize_expense(payload.title)
    anomaly = ml_service.detect_expense_anomaly(payload.amount_inr, trip.total_budget_inr)

    expense = Expense(
        trip_id=trip.id,
        user_id=current_user.id,
        title=payload.title,
        category=category,
        amount_inr=payload.amount_inr,
        expense_date=payload.expense_date or date.today(),
        notes=payload.notes,
        is_anomaly=anomaly["is_anomaly"],
        anomaly_reason=anomaly["reason"],
        paid_by_user_id=current_user.id,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)

    total_spent = sum(e.amount_inr for e in db.query(Expense).filter(Expense.trip_id == trip.id).all())
    return {
        "expense": {
            "id": expense.id,
            "title": expense.title,
            "category": expense.category,
            "amount_inr": expense.amount_inr,
            "expense_date": expense.expense_date.isoformat(),
            "is_anomaly": expense.is_anomaly,
            "anomaly_reason": expense.anomaly_reason,
        },
        "trip_budget_status": {
            "total_budget_inr": trip.total_budget_inr,
            "total_spent_inr": round(total_spent, 2),
            "remaining_inr": round(trip.total_budget_inr - total_spent, 2),
            "overrun": total_spent > trip.total_budget_inr,
        },
    }


@router.get("/expenses/{trip_id}")
def list_trip_expenses(trip_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    expenses = db.query(Expense).filter(Expense.trip_id == trip.id).order_by(Expense.expense_date.desc()).all()
    return {
        "trip_id": trip.id,
        "total_budget_inr": trip.total_budget_inr,
        "total_spent_inr": round(sum(e.amount_inr for e in expenses), 2),
        "expenses": [
            {
                "id": e.id,
                "title": e.title,
                "category": e.category,
                "amount_inr": e.amount_inr,
                "expense_date": e.expense_date.isoformat(),
                "is_anomaly": e.is_anomaly,
                "anomaly_reason": e.anomaly_reason,
            }
            for e in expenses
        ],
    }


@router.post("/expenses/ocr-parse")
async def parse_receipt_ocr(file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
    raw = await file.read()
    text = raw.decode("utf-8", errors="ignore")
    return parse_receipt_text(text)


@router.get("/expenses/{trip_id}/export-csv")
def export_expenses_csv(trip_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    expenses = db.query(Expense).filter(Expense.trip_id == trip.id).all()

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Date", "Title", "Category", "Amount (INR)", "Anomaly Flag", "Notes"])
    for e in expenses:
        writer.writerow([e.id, e.expense_date.isoformat(), e.title, e.category, e.amount_inr, e.is_anomaly, e.notes or ""])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=trip_{trip_id}_expenses.csv"},
    )
