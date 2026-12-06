"""Budget-aware, distance-optimized, weather-adaptive multi-day itinerary generator."""
from datetime import date, timedelta
from typing import Any, Dict, List

from .external_apis import get_weather_forecast, optimize_attraction_route


def generate_smart_itinerary(
    origin_city: str,
    destination: Any,
    attractions: List[Any],
    start_date: date,
    end_date: date,
    num_travelers: int,
    total_budget_inr: float,
    transport_option: Any,
    accommodation: Any,
    food_preference: str = "vegetarian",
) -> Dict[str, Any]:
    """Generate a structured multi-day itinerary with route optimization and budget compliance."""
    num_days = max(1, (end_date - start_date).days + 1)

    weather = get_weather_forecast(destination.name, destination.latitude, destination.longitude)
    heavy_rain = weather.get("heavy_rain_warning", False)

    # Sort attractions: prioritize indoor ones if heavy rain is forecasted
    attr_dicts = [
        {
            "id": a.id,
            "name": a.name,
            "category": a.category,
            "description": a.description,
            "entry_fee_inr": a.entry_fee_inr,
            "avg_visit_hours": a.avg_visit_hours,
            "is_indoor": a.is_indoor,
            "latitude": a.latitude,
            "longitude": a.longitude,
            "best_time_of_day": a.best_time_of_day,
        }
        for a in attractions
    ]
    if heavy_rain:
        attr_dicts.sort(key=lambda x: (not x["is_indoor"], -x["entry_fee_inr"]))

    route_info = optimize_attraction_route(attr_dicts)
    ordered_stops = route_info["ordered_stops"]

    # Costs
    transport_cost = (transport_option.estimated_cost_inr * 2 * num_travelers) if transport_option else (1200.0 * num_travelers)
    stay_nights = max(1, num_days - 1)
    rooms = max(1, (num_travelers + 1) // 2)
    nightly_rate = accommodation.price_per_night_inr if accommodation else destination.avg_daily_cost_inr * 0.5
    stay_cost = nightly_rate * stay_nights * rooms
    food_per_day = 480.0 * num_travelers
    local_commute_per_day = 320.0 * num_travelers

    # Scale down paid activities if budget is tight
    remaining_for_activities = max(0.0, total_budget_inr - (transport_cost + stay_cost + food_per_day * num_days + local_commute_per_day * num_days))

    days_plan = []
    total_activity_cost = 0.0
    stop_idx = 0

    for day_num in range(1, num_days + 1):
        plan_date = start_date + timedelta(days=day_num - 1)
        day_activities = []

        if day_num == 1:
            day_activities.append({
                "time_slot": "07:00 - 11:30",
                "title": f"Travel from {origin_city} to {destination.name}",
                "description": f"Via {transport_option.mode.title() if transport_option else 'Bus/Train'} ({transport_option.operator_name if transport_option else 'Regional Express'}).",
                "category": "transportation",
                "estimated_cost_inr": round(transport_cost / 2, 2),
                "is_indoor": False,
                "latitude": destination.latitude,
                "longitude": destination.longitude,
            })

        # Assign 2 attractions per day
        slots = [("12:30 - 15:00", "afternoon"), ("16:00 - 18:30", "evening")] if day_num == 1 else [("09:00 - 12:00", "morning"), ("14:30 - 17:30", "afternoon")]
        day_attr_cost = 0.0
        for slot_label, _ in slots:
            if stop_idx < len(ordered_stops):
                stop = ordered_stops[stop_idx]
                stop_idx += 1
                fee = stop["entry_fee_inr"] * num_travelers
                if total_activity_cost + fee > remaining_for_activities and fee > 100:
                    # Budget-aware swap to free scenic walk
                    day_activities.append({
                        "time_slot": slot_label,
                        "title": f"Self-Guided Heritage & Nature Walk ({destination.name})",
                        "description": f"Budget-friendly alternative near {stop['name']} to keep within ₹{int(total_budget_inr)} budget.",
                        "category": "sightseeing",
                        "estimated_cost_inr": 0.0,
                        "is_indoor": False,
                        "latitude": stop["latitude"],
                        "longitude": stop["longitude"],
                    })
                else:
                    total_activity_cost += fee
                    day_attr_cost += fee
                    day_activities.append({
                        "time_slot": slot_label,
                        "title": stop["name"],
                        "description": stop["description"],
                        "category": stop["category"],
                        "estimated_cost_inr": round(fee, 2),
                        "is_indoor": stop["is_indoor"],
                        "latitude": stop["latitude"],
                        "longitude": stop["longitude"],
                    })

        day_activities.append({
            "time_slot": "19:30 - 21:00",
            "title": f"Local {food_preference.title()} Dinner & Rest",
            "description": f"Authentic regional {food_preference} cuisine in {destination.name}.",
            "category": "food",
            "estimated_cost_inr": round(food_per_day, 2),
            "is_indoor": True,
            "latitude": destination.latitude,
            "longitude": destination.longitude,
        })

        if day_num == num_days:
            day_activities.append({
                "time_slot": "17:00 - 21:30",
                "title": f"Return Journey to {origin_city}",
                "description": "Depart with souvenirs and trip memories.",
                "category": "transportation",
                "estimated_cost_inr": round(transport_cost / 2, 2),
                "is_indoor": False,
                "latitude": destination.latitude,
                "longitude": destination.longitude,
            })

        day_cost = day_attr_cost + food_per_day + local_commute_per_day + (nightly_rate * rooms if day_num < num_days else 0.0)
        if day_num == 1 or day_num == num_days:
            day_cost += transport_cost / 2

        days_plan.append({
            "day_number": day_num,
            "plan_date": plan_date.isoformat(),
            "theme": f"Day {day_num}: {'Arrival & ' if day_num == 1 else ''}{'Departure & ' if day_num == num_days else ''}{destination.category.replace('_', ' ').title()} Exploration",
            "estimated_day_cost_inr": round(day_cost, 2),
            "weather_summary": f"{weather['temperature_c']}°C, {weather['rain_probability']}% rain chance ({weather['data_source']})",
            "activities": day_activities,
        })

    estimated_total = round(transport_cost + stay_cost + (food_per_day + local_commute_per_day) * num_days + total_activity_cost, 2)
    return {
        "destination": destination.name,
        "origin_city": origin_city,
        "num_days": num_days,
        "num_travelers": num_travelers,
        "total_budget_inr": total_budget_inr,
        "estimated_total_inr": estimated_total,
        "within_budget": estimated_total <= total_budget_inr,
        "budget_delta_inr": round(total_budget_inr - estimated_total, 2),
        "weather": weather,
        "route_optimization": {
            "total_attraction_distance_km": route_info["total_distance_km"],
            "estimated_local_travel_minutes": route_info["estimated_travel_minutes"],
        },
        "cost_summary": {
            "transportation_inr": round(transport_cost, 2),
            "accommodation_inr": round(stay_cost, 2),
            "food_inr": round(food_per_day * num_days, 2),
            "local_commute_inr": round(local_commute_per_day * num_days, 2),
            "activities_inr": round(total_activity_cost, 2),
        },
        "days": days_plan,
    }
