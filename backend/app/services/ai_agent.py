"""Autonomous AI Travel Agent & Multilingual Conversational Assistant with controlled backend tools."""
import re
from datetime import date, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from ..models import (
    Accommodation,
    Activity,
    Attraction,
    ChatHistory,
    Destination,
    Itinerary,
    TransportOption,
    Trip,
)
from .external_apis import get_weather_forecast, haversine_km
from .itinerary_engine import generate_smart_itinerary
from .rag_service import query_user_documents


LANGUAGE_GREETINGS = {
    "en": "Here is your personalized TravelMate AI response:",
    "kn": "ನಿಮ್ಮ TravelMate AI ಪ್ರಯಾಣ ಯೋಜನೆ ಇಲ್ಲಿದೆ (Kannada):",
    "hi": "यहाँ आपका TravelMate AI यात्रा सुझाव है (Hindi):",
    "ta": "உங்கள் TravelMate AI பயணத் திட்டம் இதோ (Tamil):",
    "te": "మీ TravelMate AI ప్రయాణ ప్రణాళిక ఇక్కడ ఉంది (Telugu):",
}


def _parse_trip_prompt(prompt: str, destinations: List[Destination], default_origin: str = "Bengaluru") -> Dict[str, Any]:
    """Extract origin, destination, days, travelers, and budget from natural-language prompt."""
    days_match = re.search(r"(\d+)\s*[- ]?day", prompt, re.IGNORECASE)
    days = int(days_match.group(1)) if days_match else 3

    budget_match = re.search(r"(?:₹|rs\.?|inr|under|within)\s*([\d,]+)", prompt, re.IGNORECASE)
    budget = float(budget_match.group(1).replace(",", "")) if budget_match else 10000.0

    travelers_match = re.search(r"(\d+)\s*(?:members?|people|persons|travelers|travellers|friends|pax)", prompt, re.IGNORECASE)
    if travelers_match:
        travelers = int(travelers_match.group(1))
    elif re.search(r"\b(?:solo|single)\b", prompt, re.IGNORECASE):
        travelers = 1
    else:
        travelers = 1

    from_match = re.search(r"from\s+([A-Za-z]+)", prompt, re.IGNORECASE)
    origin = from_match.group(1).title() if from_match else default_origin

    matched_dest = None
    prompt_lower = prompt.lower()
    # Prefer destination mentioned after "to " or excluding the origin city
    to_match = re.search(r"\bto\s+([A-Za-z\s-]+?)(?:\s+(?:within|under|for|in)\b|$)", prompt, re.IGNORECASE)
    if to_match:
        to_phrase = to_match.group(1).strip().lower()
        for d in destinations:
            if d.name.lower() in to_phrase:
                matched_dest = d
                break

    if not matched_dest:
        for d in destinations:
            if d.name.lower() != origin.lower() and d.name.lower() in prompt_lower:
                matched_dest = d
                break

    # Fallback: pick destination matching budget & days
    if not matched_dest and destinations:
        affordable = [d for d in destinations if d.avg_daily_cost_inr * days <= budget]
        matched_dest = affordable[0] if affordable else destinations[0]

    return {
        "origin_city": origin,
        "destination": matched_dest,
        "days": max(1, min(days, 14)),
        "budget_inr": max(2000.0, budget),
        "num_travelers": max(1, travelers),
    }


def run_autonomous_travel_agent(
    db: Session,
    user_id: int,
    prompt: str,
    language: str = "en",
    approve_and_save: bool = False,
    default_origin: str = "Bengaluru",
) -> Dict[str, Any]:
    """
    Execute a multi-step autonomous planning workflow using controlled backend tools:
    1. Parse intent & constraints
    2. Retrieve destination & attractions from DB
    3. Fetch live/fallback weather
    4. Select best-fit transport & accommodation within budget
    5. Generate route-optimized itinerary
    6. Verify budget compliance & suggest alternatives if over budget
    7. Persist to DB only when user approves (approve_and_save=True)
    """
    tools_trace: List[Dict[str, Any]] = []
    all_dests = db.query(Destination).all()
    parsed = _parse_trip_prompt(prompt, all_dests, default_origin=default_origin)
    dest: Optional[Destination] = parsed["destination"]

    tools_trace.append({
        "tool": "intent_parser",
        "output": {
            "origin": parsed["origin_city"],
            "destination": dest.name if dest else None,
            "days": parsed["days"],
            "budget_inr": parsed["budget_inr"],
            "travelers": parsed["num_travelers"],
        },
    })

    if not dest:
        return {"error": "No destinations available in catalog.", "tools_trace": tools_trace}

    attractions = db.query(Attraction).filter(Attraction.destination_id == dest.id).all()
    tools_trace.append({"tool": "destination_and_attractions_db", "count": len(attractions)})

    weather = get_weather_forecast(dest.name, dest.latitude, dest.longitude)
    tools_trace.append({"tool": "weather_api", "data_source": weather["data_source"], "temp_c": weather["temperature_c"]})

    transports = (
        db.query(TransportOption)
        .filter(TransportOption.destination_name == dest.name)
        .order_by(TransportOption.estimated_cost_inr.asc())
        .all()
    )
    chosen_transport = transports[0] if transports else None
    tools_trace.append({
        "tool": "transport_search",
        "selected": chosen_transport.mode if chosen_transport else "estimated_bus",
        "one_way_inr": chosen_transport.estimated_cost_inr if chosen_transport else 800.0,
    })

    accoms = (
        db.query(Accommodation)
        .filter(Accommodation.destination_id == dest.id)
        .order_by(Accommodation.price_per_night_inr.asc())
        .all()
    )
    chosen_accom = accoms[0] if accoms else None
    tools_trace.append({
        "tool": "accommodation_search",
        "selected": chosen_accom.name if chosen_accom else "Budget Homestay",
        "nightly_inr": chosen_accom.price_per_night_inr if chosen_accom else 1200.0,
    })

    start_dt = date.today() + timedelta(days=5)
    end_dt = start_dt + timedelta(days=parsed["days"] - 1)

    plan = generate_smart_itinerary(
        origin_city=parsed["origin_city"],
        destination=dest,
        attractions=attractions,
        start_date=start_dt,
        end_date=end_dt,
        num_travelers=parsed["num_travelers"],
        total_budget_inr=parsed["budget_inr"],
        transport_option=chosen_transport,
        accommodation=chosen_accom,
    )
    tools_trace.append({
        "tool": "itinerary_and_budget_verifier",
        "estimated_total_inr": plan["estimated_total_inr"],
        "within_budget": plan["within_budget"],
    })

    alternatives = []
    if not plan["within_budget"]:
        cheaper = [d for d in all_dests if d.id != dest.id and d.avg_daily_cost_inr * parsed["days"] <= parsed["budget_inr"]]
        alternatives = [{"name": d.name, "est_cost_inr": d.avg_daily_cost_inr * parsed["days"]} for d in cheaper[:3]]
        tools_trace.append({"tool": "alternative_destination_finder", "alternatives": alternatives})

    saved_trip_id = None
    if approve_and_save:
        trip = Trip(
            user_id=user_id,
            destination_id=dest.id,
            title=f"AI Agent Plan: {parsed['days']}-Day {dest.name}",
            origin_city=parsed["origin_city"],
            destination_name=dest.name,
            start_date=start_dt,
            end_date=end_dt,
            num_travelers=parsed["num_travelers"],
            total_budget_inr=parsed["budget_inr"],
            estimated_cost_inr=plan["estimated_total_inr"],
            travel_style=dest.category,
            transport_mode=chosen_transport.mode if chosen_transport else "bus",
            accommodation_type=chosen_accom.accommodation_type if chosen_accom else "homestay",
            status="planned",
        )
        db.add(trip)
        db.flush()
        for day_obj in plan["days"]:
            itin = Itinerary(
                trip_id=trip.id,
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
        db.commit()
        saved_trip_id = trip.id

    db.add(ChatHistory(
        user_id=user_id,
        session_id="agent",
        role="agent",
        message=f"Planned {parsed['days']}-day trip to {dest.name} (Est: ₹{plan['estimated_total_inr']})",
        language=language,
        tools_used=",".join(t["tool"] for t in tools_trace),
    ))
    db.commit()

    # Compute real-time distance, rooms needed, all hotel/room costs, and all transport costs
    origin_dest = next((d for d in all_dests if d.name.lower() == parsed["origin_city"].lower()), None)
    orig_lat = origin_dest.latitude if origin_dest else 12.9716
    orig_lon = origin_dest.longitude if origin_dest else 77.5946
    distance_km = max(15.0, haversine_km(orig_lat, orig_lon, dest.latitude, dest.longitude))
    is_intl = (origin_dest and origin_dest.region == "World") or (dest.region == "World")
    overland_ok = (not is_intl) and distance_km <= 3000.0
    rooms_needed = max(1, (parsed["num_travelers"] + 1) // 2)
    nights = max(1, parsed["days"] - 1)

    all_hotel_room_options = [
        {
            "id": h.id,
            "name": h.name,
            "type": h.accommodation_type,
            "rating": h.rating,
            "price_per_room_night_inr": h.price_per_night_inr,
            "rooms_needed": rooms_needed,
            "nights": nights,
            "total_stay_cost_inr": round(h.price_per_night_inr * rooms_needed * nights, 2),
            "per_person_stay_inr": round((h.price_per_night_inr * rooms_needed * nights) / parsed["num_travelers"], 2),
            "facilities": h.facilities.split(","),
            "data_source": h.data_source,
        }
        for h in accoms
    ]

    bus_1w = round(max(60.0, distance_km * 1.6), -1) if overland_ok else None
    train_1w = round(max(50.0, distance_km * 1.1), -1) if overland_ok else None
    flight_1w = round(max(2200.0, distance_km * (6.2 if is_intl else 4.0)), -2)
    all_transport_options = {
        "bus": {
            "available": overland_ok,
            "one_way_per_person_inr": bus_1w,
            "round_trip_group_inr": round(bus_1w * 2 * parsed["num_travelers"], 2) if bus_1w else None,
            "duration_hours": round(distance_km / 48.0, 1) if overland_ok else None,
        },
        "train": {
            "available": overland_ok,
            "one_way_per_person_inr": train_1w,
            "round_trip_group_inr": round(train_1w * 2 * parsed["num_travelers"], 2) if train_1w else None,
            "duration_hours": round(distance_km / 58.0, 1) if overland_ok else None,
        },
        "flight": {
            "available": True,
            "one_way_per_person_inr": flight_1w,
            "round_trip_group_inr": round(flight_1w * 2 * parsed["num_travelers"], 2),
            "duration_hours": round(max(1.0, distance_km / 720.0 + (2.5 if is_intl else 1.2)), 1),
        },
    }

    return {
        "greeting": LANGUAGE_GREETINGS.get(language, LANGUAGE_GREETINGS["en"]),
        "language": language,
        "requires_approval": not approve_and_save,
        "saved_trip_id": saved_trip_id,
        "party_summary": {
            "origin": parsed["origin_city"],
            "destination": dest.name,
            "distance_km": distance_km,
            "days": parsed["days"],
            "nights": nights,
            "num_members": parsed["num_travelers"],
            "rooms_needed": rooms_needed,
            "total_group_cost_inr": plan["estimated_total_inr"],
            "per_person_cost_inr": round(plan["estimated_total_inr"] / parsed["num_travelers"], 2),
        },
        "all_hotel_room_options": all_hotel_room_options,
        "all_transport_options": all_transport_options,
        "plan": plan,
        "recommended_hotel": {
            "name": chosen_accom.name,
            "type": chosen_accom.accommodation_type,
            "price_per_night_inr": chosen_accom.price_per_night_inr,
            "data_source": chosen_accom.data_source,
        } if chosen_accom else None,
        "recommended_transport": {
            "mode": chosen_transport.mode,
            "operator": chosen_transport.operator_name,
            "estimated_cost_inr": chosen_transport.estimated_cost_inr,
            "duration_hours": chosen_transport.duration_hours,
        } if chosen_transport else None,
        "alternatives_if_over_budget": alternatives,
        "tools_trace": tools_trace,
    }


def handle_chat_message(
    db: Session,
    user_id: int,
    message: str,
    session_id: str = "default",
    language: str = "en",
) -> Dict[str, Any]:
    """Context-aware multilingual travel chatbot integrating RAG, comparison, weather, and agent tools."""
    db.add(ChatHistory(user_id=user_id, session_id=session_id, role="user", message=message, language=language))
    msg_lower = message.lower()
    tools_used = []

    all_dests = db.query(Destination).all()
    mentioned = [d for d in all_dests if d.name.lower() in msg_lower]

    # 1. Compare two destinations
    if "compare" in msg_lower and len(mentioned) >= 2:
        d1, d2 = mentioned[0], mentioned[1]
        tools_used.append("destination_comparator")
        reply = (
            f"Comparison: **{d1.name}** vs **{d2.name}**\n"
            f"- Daily Cost: ₹{int(d1.avg_daily_cost_inr)} vs ₹{int(d2.avg_daily_cost_inr)}\n"
            f"- Category & Climate: {d1.category} ({d1.climate}) vs {d2.category} ({d2.climate})\n"
            f"- Best Season: {d1.best_season} vs {d2.best_season}\n"
            f"- Safety Score: {d1.safety_score}/5 vs {d2.safety_score}/5"
        )
    # 2. Rain / packing / weather
    elif any(k in msg_lower for k in ("rain", "weather", "pack")):
        target = mentioned[0] if mentioned else (all_dests[0] if all_dests else None)
        tools_used.append("weather_and_packing_tool")
        if target:
            w = get_weather_forecast(target.name, target.latitude, target.longitude)
            indoor = db.query(Attraction).filter(Attraction.destination_id == target.id, Attraction.is_indoor.is_(True)).all()
            indoor_names = ", ".join(a.name for a in indoor) or "Local museums & coffee workshops"
            reply = (
                f"Weather for **{target.name}** ({w['data_source']}): {w['temperature_c']}°C, "
                f"Rain probability {w['rain_probability']}%. "
                f"If it rains, visit indoor spots: {indoor_names}. "
                f"Packing essentials: light rain jacket, comfortable walking shoes, power bank, and valid ID."
            )
        else:
            reply = "Pack breathable layers, rain protection, comfortable footwear, and digital copies of your bookings."
    # 3. Planning / itinerary / budget request -> invoke agent
    elif any(k in msg_lower for k in ("plan", "itinerary", "trip", "under", "within", "weekend")):
        tools_used.append("autonomous_travel_agent")
        agent_res = run_autonomous_travel_agent(db, user_id=user_id, prompt=message, language=language, approve_and_save=False)
        p = agent_res.get("plan", {})
        reply = (
            f"Drafted a {p.get('num_days', 3)}-day trip to **{p.get('destination')}** "
            f"(Estimated Cost: ₹{p.get('estimated_total_inr')} vs Budget: ₹{p.get('total_budget_inr')}). "
            f"Use the AI Agent tab to review the full day-by-day schedule and click 'Approve & Save'."
        )
    # 4. Document / RAG fallback check
    else:
        rag = query_user_documents(db, user_id=user_id, question=message, top_k=2)
        if rag["retrieval_count"] > 0:
            tools_used.append("rag_document_search")
            reply = rag["answer"]
        elif mentioned:
            d = mentioned[0]
            tools_used.append("destination_catalog")
            reply = f"**{d.name}** ({d.state_or_country}): {d.description} Avg daily cost: ₹{int(d.avg_daily_cost_inr)}, Best season: {d.best_season}."
        else:
            tools_used.append("travel_advisor")
            reply = "Ask me to plan a trip (e.g., 'Plan a 3-day trip from Bengaluru to Coorg within ₹8,000'), compare destinations, check weather/rain alternatives, or search your uploaded travel documents!"

    header = LANGUAGE_GREETINGS.get(language, "")
    full_reply = f"{header}\n{reply}" if language != "en" else reply

    db.add(ChatHistory(
        user_id=user_id,
        session_id=session_id,
        role="assistant",
        message=full_reply,
        language=language,
        tools_used=",".join(tools_used),
    ))
    db.commit()

    return {
        "reply": full_reply,
        "language": language,
        "tools_used": tools_used,
        "session_id": session_id,
    }
