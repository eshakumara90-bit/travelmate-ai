"""Curated, realistic seed dataset for TravelMate AI (destinations, attractions, hotels, transport, reviews, demo users)."""
from datetime import date, timedelta
from sqlalchemy.orm import Session

from .models import (
    Accommodation,
    Attraction,
    Destination,
    Expense,
    Notification,
    Review,
    TransportOption,
    Trip,
    User,
    UserPreference,
)
from .security import hash_password


DESTINATIONS_DATA = [
    {
        "name": "Coorg",
        "state_or_country": "Karnataka, India",
        "region": "South India",
        "description": "Misty coffee plantations, lush Western Ghats hills, waterfalls, and Kodava culture.",
        "category": "nature",
        "best_season": "October to March",
        "avg_daily_cost_inr": 2200.0,
        "safety_score": 4.7,
        "popularity_score": 4.8,
        "ideal_days": 3,
        "climate": "cool",
        "family_friendly": True,
        "solo_friendly": True,
        "latitude": 12.4244,
        "longitude": 75.7382,
        "local_safety_notes": "Hill roads can be foggy at night; carry rain gear during monsoon.",
        "image_url": "https://images.unsplash.com/photo-1593693397690-362cb9666fc2?w=800",
        "attractions": [
            ("Abbey Falls", "waterfall", "Scenic waterfall surrounded by coffee and spice estates.", 50, 1.5, False, 4.5, 12.4584, 75.7166, "morning"),
            ("Raja's Seat", "viewpoint", "Panoramic valley sunset viewpoint with landscaped gardens.", 20, 1.5, False, 4.6, 12.4143, 75.7365, "evening"),
            ("Dubare Elephant Camp", "nature", "Riverbank elephant interaction and nature camp.", 150, 2.5, False, 4.4, 12.3711, 75.9022, "morning"),
            ("Madikeri Fort & Museum", "museum", "19th-century historic fort and indoor heritage museum.", 25, 1.5, True, 4.2, 12.4210, 75.7396, "afternoon"),
            ("Coffee Estate & Spice Tour", "indoor", "Guided tasting and indoor roasting workshop.", 200, 2.0, True, 4.7, 12.4300, 75.7500, "afternoon"),
        ],
    },
    {
        "name": "Chikmagalur",
        "state_or_country": "Karnataka, India",
        "region": "South India",
        "description": "Birthplace of Indian coffee, Mullayanagiri peak treks, and serene homestays.",
        "category": "hill_station",
        "best_season": "September to March",
        "avg_daily_cost_inr": 2100.0,
        "safety_score": 4.6,
        "popularity_score": 4.6,
        "ideal_days": 3,
        "climate": "cool",
        "family_friendly": True,
        "solo_friendly": True,
        "latitude": 13.3161,
        "longitude": 75.7720,
        "local_safety_notes": "Hire local jeeps for steep Mullayanagiri & Baba Budangiri stretches.",
        "image_url": "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=800",
        "attractions": [
            ("Mullayanagiri Peak", "trek", "Highest peak in Karnataka with misty ridge trails.", 0, 3.0, False, 4.8, 13.3909, 75.7213, "morning"),
            ("Hebbe Falls", "waterfall", "Two-tiered forest waterfall accessible via estate jeep.", 100, 2.5, False, 4.6, 13.5418, 75.7243, "morning"),
            ("Coffee Museum", "museum", "Indoor museum showcasing coffee cultivation and brewing history.", 50, 1.5, True, 4.3, 13.3292, 75.7755, "afternoon"),
            ("Hirekolale Lake", "viewpoint", "Tranquil mountain-framed lake ideal for golden hour.", 0, 1.5, False, 4.5, 13.3422, 75.7204, "evening"),
        ],
    },
    {
        "name": "Munnar",
        "state_or_country": "Kerala, India",
        "region": "South India",
        "description": "Rolling emerald tea gardens, Eravikulam National Park, and cool mountain air.",
        "category": "hill_station",
        "best_season": "September to May",
        "avg_daily_cost_inr": 2600.0,
        "safety_score": 4.8,
        "popularity_score": 4.8,
        "ideal_days": 3,
        "climate": "cool",
        "family_friendly": True,
        "solo_friendly": True,
        "latitude": 10.0889,
        "longitude": 77.0595,
        "local_safety_notes": "Carry warm layers; evenings drop below 15°C.",
        "image_url": "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=800",
        "attractions": [
            ("Eravikulam National Park", "nature", "Home to the endangered Nilgiri Tahr and rolling shola grasslands.", 200, 3.0, False, 4.7, 10.1973, 77.0586, "morning"),
            ("Tata Tea Museum", "museum", "Indoor tea-processing heritage tour and tasting.", 150, 1.5, True, 4.4, 10.0970, 77.0650, "afternoon"),
            ("Mattupetty Dam & Lake", "viewpoint", "Scenic reservoir surrounded by tea slopes.", 30, 1.5, False, 4.4, 10.1065, 77.1238, "afternoon"),
            ("Top Station", "viewpoint", "High-altitude panoramic border viewpoint.", 0, 2.0, False, 4.6, 10.1257, 77.2454, "morning"),
        ],
    },
    {
        "name": "Goa",
        "state_or_country": "Goa, India",
        "region": "West India",
        "description": "Sun-kissed beaches, Portuguese heritage quarters, vibrant shacks, and water sports.",
        "category": "beach",
        "best_season": "November to February",
        "avg_daily_cost_inr": 3200.0,
        "safety_score": 4.4,
        "popularity_score": 4.9,
        "ideal_days": 4,
        "climate": "tropical",
        "family_friendly": True,
        "solo_friendly": True,
        "latitude": 15.2993,
        "longitude": 74.1240,
        "local_safety_notes": "Use licensed taxis/scooters with helmets; avoid swimming during red-flag tides.",
        "image_url": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=800",
        "attractions": [
            ("Baga & Calangute Beach", "beach", "Lively North Goa coastline with water sports.", 0, 3.0, False, 4.4, 15.5553, 73.7517, "evening"),
            ("Basilica of Bom Jesus", "heritage", "UNESCO World Heritage baroque church in Old Goa.", 0, 1.5, True, 4.7, 15.5009, 73.9116, "morning"),
            ("Fort Aguada", "heritage", "17th-century coastal Portuguese fort overlooking the Arabian Sea.", 50, 2.0, False, 4.5, 15.4920, 73.7737, "evening"),
            ("Fontainhas Latin Quarter", "heritage", "Colorful Portuguese-era lanes and cafes.", 0, 2.0, False, 4.6, 15.4972, 73.8300, "morning"),
        ],
    },
    {
        "name": "Jaipur",
        "state_or_country": "Rajasthan, India",
        "region": "North India",
        "description": "The Pink City of royal forts, Hawa Mahal, vibrant bazaars, and Rajasthani cuisine.",
        "category": "heritage",
        "best_season": "October to March",
        "avg_daily_cost_inr": 2500.0,
        "safety_score": 4.4,
        "popularity_score": 4.8,
        "ideal_days": 3,
        "climate": "warm",
        "family_friendly": True,
        "solo_friendly": True,
        "latitude": 26.9124,
        "longitude": 75.7873,
        "local_safety_notes": "Stay hydrated and use official ticket counters at monuments.",
        "image_url": "https://images.unsplash.com/photo-1477587458883-47145ed94245?w=800",
        "attractions": [
            ("Amber Fort", "heritage", "Grand hilltop sandstone and marble palace complex.", 100, 3.0, False, 4.8, 26.9855, 75.8513, "morning"),
            ("City Palace Museum", "museum", "Royal courtyards, textile galleries, and indoor museum.", 200, 2.0, True, 4.6, 26.9258, 75.8237, "afternoon"),
            ("Hawa Mahal", "heritage", "Iconic five-story honeycomb facade in the old city.", 50, 1.0, False, 4.6, 26.9239, 75.8267, "morning"),
            ("Jantar Mantar", "heritage", "UNESCO astronomical observatory with giant sundials.", 50, 1.5, False, 4.5, 26.9248, 75.8246, "afternoon"),
        ],
    },
    {
        "name": "Manali",
        "state_or_country": "Himachal Pradesh, India",
        "region": "North India",
        "description": "Himalayan valley of snow peaks, Solang adventure sports, and pine forests.",
        "category": "adventure",
        "best_season": "October to June",
        "avg_daily_cost_inr": 2800.0,
        "safety_score": 4.5,
        "popularity_score": 4.7,
        "ideal_days": 4,
        "climate": "cold",
        "family_friendly": True,
        "solo_friendly": True,
        "latitude": 32.2432,
        "longitude": 77.1892,
        "local_safety_notes": "Check Rohtang/Atal Tunnel road advisories before departure.",
        "image_url": "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=800",
        "attractions": [
            ("Solang Valley", "trek", "Paragliding, cable car, and snow activities.", 300, 3.5, False, 4.7, 32.3161, 77.1572, "morning"),
            ("Hadimba Devi Temple", "temple", "Ancient cedar-forest pagoda temple.", 0, 1.5, False, 4.6, 32.2484, 77.1806, "morning"),
            ("Museum of Himachal Culture", "museum", "Indoor folk art and Himalayan heritage exhibits.", 50, 1.5, True, 4.2, 32.2500, 77.1810, "afternoon"),
            ("Old Manali Cafes & Market", "market", "Riverside walks, artisan shops, and mountain cafes.", 0, 2.0, False, 4.5, 32.2562, 77.1835, "evening"),
        ],
    },
    {
        "name": "Hampi",
        "state_or_country": "Karnataka, India",
        "region": "South India",
        "description": "UNESCO World Heritage boulder-strewn Vijayanagara ruins and temple architecture.",
        "category": "heritage",
        "best_season": "October to February",
        "avg_daily_cost_inr": 1800.0,
        "safety_score": 4.6,
        "popularity_score": 4.7,
        "ideal_days": 3,
        "climate": "warm",
        "family_friendly": True,
        "solo_friendly": True,
        "latitude": 15.3350,
        "longitude": 76.4600,
        "local_safety_notes": "Wear sun protection and sturdy walking shoes for stone ruins.",
        "image_url": "https://images.unsplash.com/photo-1600100397608-f010f423b971?w=800",
        "attractions": [
            ("Virupaksha Temple", "temple", "Living 7th-century temple complex on the Tungabhadra.", 50, 2.0, False, 4.8, 15.3350, 76.4600, "morning"),
            ("Vittala Temple & Stone Chariot", "heritage", "Iconic musical pillars and carved stone chariot.", 40, 2.5, False, 4.9, 15.3422, 76.4754, "morning"),
            ("Archaeological Museum Kamalapura", "museum", "Indoor gallery of Vijayanagara sculptures and coins.", 20, 1.5, True, 4.3, 15.3080, 76.4660, "afternoon"),
            ("Matanga Hill Sunset", "viewpoint", "360-degree panoramic sunset over Hampi ruins.", 0, 1.5, False, 4.8, 15.3340, 76.4650, "evening"),
        ],
    },
    {
        "name": "Pondicherry",
        "state_or_country": "Puducherry, India",
        "region": "South India",
        "description": "French colonial White Town, seaside promenade, Auroville, and serene cafes.",
        "category": "beach",
        "best_season": "October to March",
        "avg_daily_cost_inr": 2300.0,
        "safety_score": 4.7,
        "popularity_score": 4.5,
        "ideal_days": 2,
        "climate": "pleasant",
        "family_friendly": True,
        "solo_friendly": True,
        "latitude": 11.9416,
        "longitude": 79.8083,
        "local_safety_notes": "Rent bicycles or scooters for White Town lanes.",
        "image_url": "https://images.unsplash.com/photo-1582510003544-4d00b7f74220?w=800",
        "attractions": [
            ("Promenade Beach", "beach", "Pedestrianized seafront boulevard.", 0, 1.5, False, 4.6, 11.9338, 79.8358, "evening"),
            ("Pondicherry Museum", "museum", "Indoor Franco-Tamil artifacts and Chola bronzes.", 20, 1.5, True, 4.3, 11.9345, 79.8342, "afternoon"),
            ("Auroville Matrimandir View", "heritage", "Experimental township and peaceful meditation gardens.", 0, 2.5, False, 4.6, 12.0069, 79.8106, "morning"),
        ],
    },
    {
        "name": "Rishikesh",
        "state_or_country": "Uttarakhand, India",
        "region": "North India",
        "description": "Yoga capital of the world, Ganga Aarti, suspension bridges, and river rafting.",
        "category": "adventure",
        "best_season": "September to April",
        "avg_daily_cost_inr": 2000.0,
        "safety_score": 4.6,
        "popularity_score": 4.7,
        "ideal_days": 3,
        "climate": "pleasant",
        "family_friendly": True,
        "solo_friendly": True,
        "latitude": 30.0869,
        "longitude": 78.2676,
        "local_safety_notes": "Choose certified rafting operators with life jackets.",
        "image_url": "https://images.unsplash.com/photo-1591018653367-9c01498b3320?w=800",
        "attractions": [
            ("Triveni Ghat Ganga Aarti", "temple", "Evening riverside lamp ceremony.", 0, 1.5, False, 4.8, 30.1033, 78.2948, "evening"),
            ("Ganga River Rafting", "trek", "Grade II–III white-water rafting stretch.", 600, 3.0, False, 4.8, 30.1250, 78.3200, "morning"),
            ("Beatles Ashram (Chaurasi Kutia)", "heritage", "Forest meditation domes and street-art murals.", 150, 2.0, False, 4.5, 30.1200, 78.3160, "afternoon"),
            ("Parmarth Niketan Yoga Hall", "indoor", "Indoor yoga and meditation session.", 100, 1.5, True, 4.6, 30.1206, 78.3112, "morning"),
        ],
    },
    {
        "name": "Udaipur",
        "state_or_country": "Rajasthan, India",
        "region": "North India",
        "description": "City of Lakes with marble palaces, Lake Pichola boat rides, and Aravalli hills.",
        "category": "heritage",
        "best_season": "October to March",
        "avg_daily_cost_inr": 2900.0,
        "safety_score": 4.7,
        "popularity_score": 4.8,
        "ideal_days": 3,
        "climate": "pleasant",
        "family_friendly": True,
        "solo_friendly": True,
        "latitude": 24.5854,
        "longitude": 73.7125,
        "local_safety_notes": "Book Lake Pichola sunset boats in advance.",
        "image_url": "https://images.unsplash.com/photo-1599661046289-e31897846e41?w=800",
        "attractions": [
            ("City Palace Udaipur", "museum", "Ornate lakeside palace museum with mirror work.", 300, 2.5, True, 4.8, 24.5764, 73.6835, "morning"),
            ("Lake Pichola Boat Ride", "viewpoint", "Scenic boat cruise past Jag Mandir.", 400, 1.5, False, 4.8, 24.5720, 73.6790, "evening"),
            ("Saheliyon-ki-Bari", "nature", "Historic courtyard garden with fountains.", 30, 1.0, False, 4.4, 24.6030, 73.6860, "afternoon"),
        ],
    },
    {
        "name": "Ooty",
        "state_or_country": "Tamil Nadu, India",
        "region": "South India",
        "description": "Nilgiri Blue Mountains, heritage toy train, botanical gardens, and misty lakes.",
        "category": "hill_station",
        "best_season": "October to June",
        "avg_daily_cost_inr": 2300.0,
        "safety_score": 4.7,
        "popularity_score": 4.6,
        "ideal_days": 3,
        "climate": "cool",
        "family_friendly": True,
        "solo_friendly": True,
        "latitude": 11.4102,
        "longitude": 76.6950,
        "local_safety_notes": "Reserve Nilgiri Mountain Railway seats early.",
        "image_url": "https://images.unsplash.com/photo-1590050752117-238cb0fb12b1?w=800",
        "attractions": [
            ("Government Botanical Garden", "nature", "55-acre terraced Nilgiri flora garden.", 50, 2.0, False, 4.5, 11.4184, 76.7114, "morning"),
            ("Doddabetta Peak", "viewpoint", "Highest peak in the Nilgiris with telescope house.", 20, 1.5, False, 4.4, 11.4008, 76.7358, "morning"),
            ("Tea Factory & Chocolate Museum", "indoor", "Indoor Nilgiri tea and handmade chocolate tour.", 50, 1.5, True, 4.3, 11.4060, 76.7220, "afternoon"),
        ],
    },
    {
        "name": "Leh-Ladakh",
        "state_or_country": "Ladakh, India",
        "region": "North India",
        "description": "High-altitude Himalayan desert, Pangong Lake, monasteries, and dramatic passes.",
        "category": "adventure",
        "best_season": "May to September",
        "avg_daily_cost_inr": 3800.0,
        "safety_score": 4.4,
        "popularity_score": 4.9,
        "ideal_days": 5,
        "climate": "cold",
        "family_friendly": False,
        "solo_friendly": True,
        "latitude": 34.1526,
        "longitude": 77.5771,
        "local_safety_notes": "Acclimatize 24–48 hours in Leh to prevent altitude sickness (AMS).",
        "image_url": "https://images.unsplash.com/photo-1581793745862-99fde7fa73d2?w=800",
        "attractions": [
            ("Pangong Tso Lake", "nature", "Iconic color-changing high-altitude alpine lake.", 0, 4.0, False, 4.9, 33.7595, 78.6674, "morning"),
            ("Shanti Stupa", "temple", "White-domed hilltop peace pagoda overlooking Leh.", 0, 1.5, False, 4.7, 34.1750, 77.5740, "evening"),
            ("Hall of Fame Museum", "museum", "Indoor museum chronicling Himalayan history and culture.", 100, 1.5, True, 4.7, 34.1422, 77.5515, "afternoon"),
        ],
    },
]


def seed_database(db: Session) -> None:
    """Populate initial destinations, attractions, hotels, transport, reviews, and demo accounts if empty."""
    # Demo users
    demo_user = db.query(User).filter(User.email == "demo@travelmate.ai").first()
    if not demo_user:
        demo_user = User(
            email="demo@travelmate.ai",
            full_name="Aarav Sharma",
            hashed_password=hash_password("Demo@123"),
            role="user",
            preferred_language="en",
            home_city="Bengaluru",
        )
        db.add(demo_user)
        db.flush()
        db.add(UserPreference(
            user_id=demo_user.id,
            preferred_climate="cool",
            travel_style="nature",
            budget_tier="moderate",
            transport_preference="bus",
            accommodation_preference="homestay",
            food_preference="vegetarian",
        ))

    admin_user = db.query(User).filter(User.email == "admin@travelmate.ai").first()
    if not admin_user:
        admin_user = User(
            email="admin@travelmate.ai",
            full_name="TravelMate Admin",
            hashed_password=hash_password("Admin@123"),
            role="admin",
            preferred_language="en",
            home_city="Bengaluru",
        )
        db.add(admin_user)
        db.flush()

    if db.query(Destination).count() == 0:
        for d in DESTINATIONS_DATA:
            dest = Destination(
                name=d["name"],
                state_or_country=d["state_or_country"],
                region=d["region"],
                description=d["description"],
                category=d["category"],
                best_season=d["best_season"],
                avg_daily_cost_inr=d["avg_daily_cost_inr"],
                safety_score=d["safety_score"],
                popularity_score=d["popularity_score"],
                ideal_days=d["ideal_days"],
                climate=d["climate"],
                family_friendly=d["family_friendly"],
                solo_friendly=d["solo_friendly"],
                latitude=d["latitude"],
                longitude=d["longitude"],
                local_safety_notes=d["local_safety_notes"],
                image_url=d["image_url"],
            )
            db.add(dest)
            db.flush()

            for attr in d["attractions"]:
                db.add(Attraction(
                    destination_id=dest.id,
                    name=attr[0],
                    category=attr[1],
                    description=attr[2],
                    entry_fee_inr=attr[3],
                    avg_visit_hours=attr[4],
                    is_indoor=attr[5],
                    rating=attr[6],
                    latitude=attr[7],
                    longitude=attr[8],
                    best_time_of_day=attr[9],
                ))

            # Seed 3 accommodations per destination (budget homestay/hostel, mid hotel, resort)
            base_cost = d["avg_daily_cost_inr"]
            accommodations = [
                (f"{d['name']} Backpacker Hostel", "hostel", round(base_cost * 0.35, -1), 4.2, 1.2, "WiFi,Lockers,Common Kitchen", 0.78),
                (f"{d['name']} Heritage Homestay", "homestay", round(base_cost * 0.55, -1), 4.6, 2.0, "WiFi,Breakfast,Parking,Local Guide", 0.90),
                (f"{d['name']} Grand Valley Resort", "resort", round(base_cost * 1.15, -1), 4.7, 4.5, "WiFi,Breakfast,Pool,Spa,Parking", 0.88),
            ]
            for h in accommodations:
                db.add(Accommodation(
                    destination_id=dest.id,
                    name=h[0],
                    accommodation_type=h[1],
                    price_per_night_inr=h[2],
                    rating=h[3],
                    distance_to_center_km=h[4],
                    facilities=h[5],
                    sentiment_score=h[6],
                    data_source="sample_dataset",
                    latitude=d["latitude"] + 0.01,
                    longitude=d["longitude"] + 0.01,
                ))

            # Seed 3 sample reviews per destination
            reviews = [
                ("Priya N.", 4.8, f"Loved {d['name']}! Peaceful atmosphere, great local food, and super clean stays.", "positive", 0.94),
                ("Rohan K.", 4.2, f"Good value trip to {d['name']}. Traffic near main viewpoints can get busy on weekends.", "positive", 0.79),
                ("Meera S.", 3.5, f"Nice scenery in {d['name']}, though unexpected rain delayed our outdoor trek.", "neutral", 0.65),
            ]
            for r in reviews:
                db.add(Review(
                    destination_id=dest.id,
                    author_name=r[0],
                    rating=r[1],
                    comment=r[2],
                    sentiment_label=r[3],
                    sentiment_confidence=r[4],
                    is_approved=True,
                ))

            # Seed TransportOptions from Bengaluru & Delhi
            dist_blr = round(((d["latitude"] - 12.9716) ** 2 + (d["longitude"] - 77.5946) ** 2) ** 0.5 * 111.0, 0)
            dist_blr = max(dist_blr, 140.0)
            db.add(TransportOption(
                origin_city="Bengaluru",
                destination_name=d["name"],
                mode="bus",
                operator_name="KSRTC / RedBus Express",
                distance_km=dist_blr,
                duration_hours=round(dist_blr / 48.0, 1),
                estimated_cost_inr=round(max(450.0, dist_blr * 1.9), -1),
                convenience_score=4.1,
                departure_window="22:00 Overnight / 06:30 Morning",
                data_source="sample_dataset",
            ))
            db.add(TransportOption(
                origin_city="Bengaluru",
                destination_name=d["name"],
                mode="train",
                operator_name="Indian Railways Express",
                distance_km=dist_blr,
                duration_hours=round(dist_blr / 58.0, 1),
                estimated_cost_inr=round(max(320.0, dist_blr * 1.3), -1),
                convenience_score=4.4,
                departure_window="07:15 Morning / 21:00 Night",
                data_source="sample_dataset",
            ))
            db.add(TransportOption(
                origin_city="Bengaluru",
                destination_name=d["name"],
                mode="flight",
                operator_name="Domestic Air Shuttle (Nearest Hub)",
                distance_km=dist_blr,
                duration_hours=round(max(1.2, dist_blr / 550.0 + 1.0), 1),
                estimated_cost_inr=round(max(2800.0, dist_blr * 3.8), -1),
                convenience_score=4.7,
                departure_window="08:00 / 14:30 / 19:15",
                data_source="sample_dataset",
            ))

    # Seed one sample trip and expenses for demo_user if none exist
    if db.query(Trip).filter(Trip.user_id == demo_user.id).count() == 0:
        coorg = db.query(Destination).filter(Destination.name == "Coorg").first()
        sample_trip = Trip(
            user_id=demo_user.id,
            destination_id=coorg.id if coorg else None,
            title="Weekend Coffee Escape to Coorg",
            origin_city="Bengaluru",
            destination_name="Coorg",
            start_date=date.today() + timedelta(days=7),
            end_date=date.today() + timedelta(days=9),
            num_travelers=1,
            total_budget_inr=8000.0,
            estimated_cost_inr=7150.0,
            travel_style="nature",
            transport_mode="bus",
            accommodation_type="homestay",
            food_preference="vegetarian",
            status="planned",
        )
        db.add(sample_trip)
        db.flush()

        db.add_all([
            Expense(trip_id=sample_trip.id, user_id=demo_user.id, title="KSRTC Volvo Bus Ticket", category="transportation", amount_inr=950.0, notes="Bengaluru to Madikeri"),
            Expense(trip_id=sample_trip.id, user_id=demo_user.id, title="Coffee Estate Homestay (2 nights)", category="accommodation", amount_inr=2400.0, notes="Includes breakfast"),
            Expense(trip_id=sample_trip.id, user_id=demo_user.id, title="Kodava Vegetarian Thali", category="food", amount_inr=420.0, notes="Lunch near Abbey Falls"),
        ])

        db.add(Notification(
            user_id=demo_user.id,
            alert_type="itinerary",
            title="Upcoming Trip: Coorg in 7 Days",
            message="Your 3-day Coorg itinerary is ready. Check live weather and pack a light rain jacket.",
            severity="info",
        ))

    db.commit()
