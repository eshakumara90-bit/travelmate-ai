"""End-to-end API tests covering all core TravelMate AI modules."""
from datetime import date, timedelta


def _demo_headers(client):
    token = client.post("/api/auth/login", json={"email": "demo@travelmate.ai", "password": "Demo@123"}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_and_spa(client):
    assert client.get("/api/health").status_code == 200
    assert client.get("/").status_code == 200


def test_ml_destination_recommendations_and_comparison(client):
    res = client.post("/api/destinations/recommend", json={
        "budget_inr": 8000, "days": 3, "preferred_category": "nature", "algorithm": "hybrid", "top_k": 3
    })
    assert res.status_code == 200
    assert len(res.json()["recommendations"]) == 3

    cmp_res = client.get("/api/destinations/compare?dest_a=Coorg&dest_b=Chikmagalur")
    assert cmp_res.status_code == 200
    assert cmp_res.json()["destination_a"]["name"] == "Coorg"


def test_trip_planner_regeneration_and_route_optimize(client):
    headers = _demo_headers(client)
    start = (date.today() + timedelta(days=10)).isoformat()
    end = (date.today() + timedelta(days=12)).isoformat()
    plan_res = client.post("/api/trips/plan", headers=headers, json={
        "origin_city": "Bengaluru",
        "destination_name": "Coorg",
        "start_date": start,
        "end_date": end,
        "num_travelers": 1,
        "total_budget_inr": 8000,
        "transport_mode": "bus",
        "accommodation_type": "homestay",
        "save_to_db": True,
    })
    assert plan_res.status_code == 200
    trip_id = plan_res.json()["trip_id"]
    assert trip_id is not None

    regen = client.post(f"/api/trips/{trip_id}/regenerate", headers=headers, json={"new_budget_inr": 6500})
    assert regen.status_code == 200
    assert regen.json()["plan"]["total_budget_inr"] == 6500

    route = client.get("/api/trips/route-optimize/1")
    assert route.status_code == 200
    assert "ordered_stops" in route.json()


def test_autonomous_agent_and_chatbot(client):
    headers = _demo_headers(client)
    agent = client.post("/api/ai/agent/plan", headers=headers, json={
        "prompt": "Plan a 3-day trip from Bengaluru to Coorg within ₹8,000",
        "language": "en",
        "approve_and_save": False,
    })
    assert agent.status_code == 200
    assert agent.json()["requires_approval"] is True
    assert agent.json()["plan"]["destination"] == "Coorg"
    assert len(agent.json()["all_hotel_room_options"]) >= 3
    assert "bus" in agent.json()["all_transport_options"]

    agent_group = client.post("/api/ai/agent/plan", headers=headers, json={
        "prompt": "Plan a 3-day trip from Bengaluru to Udupi for 4 members within ₹18,000",
        "language": "en",
        "approve_and_save": False,
    })
    assert agent_group.status_code == 200
    ps = agent_group.json()["party_summary"]
    assert ps["origin"] == "Bengaluru"
    assert ps["destination"] == "Udupi"
    assert ps["num_members"] == 4
    assert ps["rooms_needed"] == 2

    chat = client.post("/api/ai/chat", headers=headers, json={
        "message": "Compare Coorg and Chikmagalur",
        "language": "en",
    })
    assert chat.status_code == 200
    assert "Coorg" in chat.json()["reply"]


def test_expenses_ocr_analytics_groups_weather_safety(client):
    headers = _demo_headers(client)
    trips = client.get("/api/trips", headers=headers).json()["trips"]
    trip_id = trips[0]["id"]

    exp = client.post("/api/budget/expenses", headers=headers, json={
        "trip_id": trip_id,
        "title": "Auto rickshaw to Abbey Falls",
        "amount_inr": 250.0,
    })
    assert exp.status_code == 200
    assert exp.json()["expense"]["category"] == "local_transport"

    analytics = client.get("/api/analytics/dashboard", headers=headers)
    assert analytics.status_code == 200
    assert analytics.json()["kpis"]["total_trips"] >= 1

    group = client.post("/api/groups", headers=headers, json={
        "name": "College Coorg Trip",
        "shared_budget_inr": 16000,
        "proposed_destinations": ["Coorg", "Hampi"],
    })
    assert group.status_code == 200
    gid = group.json()["id"]
    vote = client.post(f"/api/groups/{gid}/vote", headers=headers, json={"destination_name": "Coorg"})
    assert vote.status_code == 200

    assert client.get("/api/intelligence/weather/1").status_code == 200
    assert client.get("/api/intelligence/safety/1").status_code == 200
    assert client.get("/api/notifications", headers=headers).status_code == 200


def test_karnataka_india_world_and_route_expense_model(client):
    assert client.get("/api/destinations?region=Karnataka").json()["total"] >= 15
    assert client.get("/api/destinations?region=India").json()["total"] >= 20
    assert client.get("/api/destinations?region=World").json()["total"] >= 15

    # Domestic Karnataka-to-Karnataka route (Bus, Train, Flight all available)
    dom = client.get("/api/travel-options/route-estimate?origin=Bengaluru&destination=Mysuru&travelers=2&days=3")
    assert dom.status_code == 200
    d_json = dom.json()
    assert d_json["transport_models"]["bus"]["available"] is True
    assert d_json["transport_models"]["train"]["available"] is True
    assert d_json["transport_models"]["flight"]["available"] is True
    assert "accommodation" in d_json["rough_expenses_needed_inr"]

    # International Bengaluru-to-Paris route (Flight + Visa/Insurance)
    intl = client.get("/api/travel-options/route-estimate?origin=Bengaluru&destination=Paris&travelers=1&days=5")
    assert intl.status_code == 200
    i_json = intl.json()
    assert i_json["is_international"] is True
    assert i_json["transport_models"]["bus"]["available"] is False
    assert i_json["transport_models"]["flight"]["available"] is True
    assert i_json["rough_expenses_needed_inr"]["visa_and_insurance"] > 0
