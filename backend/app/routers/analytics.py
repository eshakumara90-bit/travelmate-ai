"""Real-data Travel Analytics Dashboard router."""
from collections import defaultdict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Destination, Expense, Trip, User
from ..security import get_current_user

router = APIRouter(prefix="/api/analytics", tags=["Travel Analytics"])


@router.get("/dashboard")
def get_user_analytics(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    trips = db.query(Trip).filter(Trip.user_id == current_user.id).all()
    expenses = db.query(Expense).filter(Expense.user_id == current_user.id).all()

    total_trips = len(trips)
    total_budget = sum(t.total_budget_inr for t in trips)
    total_estimated = sum(t.estimated_cost_inr for t in trips)
    total_actual_expenses = sum(e.amount_inr for e in expenses)
    avg_trip_cost = round(total_estimated / total_trips, 2) if total_trips else 0.0

    category_totals = defaultdict(float)
    monthly_totals = defaultdict(float)
    for e in expenses:
        category_totals[e.category] += e.amount_inr
        month_key = e.expense_date.strftime("%Y-%m")
        monthly_totals[month_key] += e.amount_inr

    dest_counts = defaultdict(int)
    for t in trips:
        dest_counts[t.destination_name] += 1

    popular_dests = (
        db.query(Destination).order_by(Destination.popularity_score.desc()).limit(5).all()
    )

    trip_expenses_map = defaultdict(float)
    for e in expenses:
        trip_expenses_map[e.trip_id] += e.amount_inr

    trip_history_comparison = []
    for t in trips:
        actual = round(trip_expenses_map.get(t.id, 0.0), 2)
        baseline = t.total_budget_inr
        current_cost = actual if actual > 0 else t.estimated_cost_inr
        delta = round(current_cost - baseline, 2)
        status = "Increased" if delta > 0 else ("Decreased" if delta < 0 else "On Budget")
        trip_history_comparison.append({
            "trip_id": t.id,
            "title": t.title,
            "route": f"{t.origin_city} → {t.destination_name}",
            "dates": f"{t.start_date.isoformat()} to {t.end_date.isoformat()}",
            "planned_budget_inr": round(baseline, 2),
            "estimated_cost_inr": round(t.estimated_cost_inr, 2),
            "actual_spent_inr": actual,
            "budget_delta_inr": delta,
            "budget_status": status,
        })

    return {
        "kpis": {
            "total_trips": total_trips,
            "total_budget_inr": round(total_budget, 2),
            "total_estimated_cost_inr": round(total_estimated, 2),
            "total_actual_expenses_inr": round(total_actual_expenses, 2),
            "average_trip_cost_inr": avg_trip_cost,
            "anomalous_expenses_count": sum(1 for e in expenses if e.is_anomaly),
        },
        "trip_history_comparison": trip_history_comparison,
        "category_distribution": [{"category": k, "amount_inr": round(v, 2)} for k, v in category_totals.items()],
        "monthly_expenses": [{"month": k, "amount_inr": round(v, 2)} for k, v in sorted(monthly_totals.items())],
        "most_visited_destinations": [{"destination": k, "trips": v} for k, v in dest_counts.items()],
        "platform_popular_destinations": [
            {"name": d.name, "popularity_score": d.popularity_score, "avg_daily_cost_inr": d.avg_daily_cost_inr}
            for d in popular_dests
        ],
    }
