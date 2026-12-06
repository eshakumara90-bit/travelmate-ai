"""Curated dataset for TravelMate AI: Karnataka, India, and World destinations with coordinates, attractions, hotels, transport, and reviews."""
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


def _make_dest(
    name: str,
    state_or_country: str,
    region: str,
    description: str,
    category: str,
    best_season: str,
    avg_daily_cost_inr: float,
    ideal_days: int,
    climate: str,
    lat: float,
    lon: float,
    safety: float = 4.6,
    popularity: float = 4.6,
    family: bool = True,
    solo: bool = True,
    notes: str = "Carry valid ID and check local weather before travel.",
    attractions: list = None,
) -> dict:
    return {
        "name": name,
        "state_or_country": state_or_country,
        "region": region,  # Karnataka | India | World
        "description": description,
        "category": category,
        "best_season": best_season,
        "avg_daily_cost_inr": avg_daily_cost_inr,
        "safety_score": safety,
        "popularity_score": popularity,
        "ideal_days": ideal_days,
        "climate": climate,
        "family_friendly": family,
        "solo_friendly": solo,
        "latitude": lat,
        "longitude": lon,
        "local_safety_notes": notes,
        "attractions": attractions or [
            (f"{name} Heritage & City Walk", "heritage", f"Explore the iconic landmarks of {name}.", 50, 2.0, False, 4.6, lat + 0.008, lon + 0.008, "morning"),
            (f"{name} Cultural Museum", "museum", f"Indoor museum showcasing local history and art of {name}.", 100, 1.5, True, 4.4, lat - 0.006, lon + 0.005, "afternoon"),
            (f"{name} Sunset Viewpoint", "viewpoint", f"Scenic evening viewpoint in {name}.", 0, 1.5, False, 4.7, lat + 0.012, lon - 0.007, "evening"),
        ],
    }


DESTINATIONS_DATA = [
    # ==================== KARNATAKA PLACES ====================
    _make_dest("Bengaluru", "Karnataka, India", "Karnataka", "Garden City, tech hub, Lalbagh Botanical Garden, Cubbon Park, and vibrant cafes.", "city", "October to February", 2800, 2, "pleasant", 12.9716, 77.5946, 4.6, 4.8, True, True, "Use Metro for fast city commutes.", [
        ("Lalbagh Botanical Garden", "nature", "Historic glasshouse and century-old gardens.", 30, 2.0, False, 4.7, 12.9507, 77.5848, "morning"),
        ("Visvesvaraya Industrial Museum", "museum", "Interactive indoor science and space museum.", 95, 2.0, True, 4.6, 12.9752, 77.5963, "afternoon"),
        ("Bangalore Palace", "heritage", "Tudor-style royal palace and grounds.", 240, 2.0, True, 4.4, 12.9988, 77.5921, "afternoon"),
    ]),
    _make_dest("Mysuru", "Karnataka, India", "Karnataka", "Royal city of Mysuru Palace, Chamundi Hills, Brindavan Gardens, and silk.", "heritage", "October to March", 2200, 2, "pleasant", 12.2958, 76.6394, 4.8, 4.8, True, True, "Palace illumination happens on Sundays and holidays.", [
        ("Mysuru Palace", "heritage", "Opulent Indo-Saracenic royal residence.", 100, 2.5, True, 4.9, 12.3052, 76.6552, "morning"),
        ("Chamundi Hill Temple", "temple", "Hilltop temple with panoramic city views.", 0, 1.5, False, 4.7, 12.2724, 76.6707, "morning"),
        ("Brindavan Gardens", "nature", "Musical fountain terraced gardens.", 50, 2.0, False, 4.4, 12.4217, 76.5728, "evening"),
    ]),
    _make_dest("Coorg", "Karnataka, India", "Karnataka", "Misty coffee plantations, Abbey Falls, Raja's Seat, and Kodava culture.", "nature", "October to March", 2200, 3, "cool", 12.4244, 75.7382, 4.7, 4.8, True, True, "Hill roads can be foggy at night; carry rain gear in monsoon.", [
        ("Abbey Falls", "waterfall", "Scenic waterfall surrounded by coffee and spice estates.", 50, 1.5, False, 4.5, 12.4584, 75.7166, "morning"),
        ("Raja's Seat", "viewpoint", "Panoramic valley sunset viewpoint.", 20, 1.5, False, 4.6, 12.4143, 75.7365, "evening"),
        ("Madikeri Fort & Museum", "museum", "19th-century fort and indoor museum.", 25, 1.5, True, 4.2, 12.4210, 75.7396, "afternoon"),
        ("Coffee Estate & Spice Tour", "indoor", "Guided tasting and roasting workshop.", 200, 2.0, True, 4.7, 12.4300, 75.7500, "afternoon"),
    ]),
    _make_dest("Chikmagalur", "Karnataka, India", "Karnataka", "Birthplace of Indian coffee, Mullayanagiri peak treks, and serene homestays.", "hill_station", "September to March", 2100, 3, "cool", 13.3161, 75.7720, 4.6, 4.7, True, True, "Hire local jeeps for steep Mullayanagiri stretches.", [
        ("Mullayanagiri Peak", "trek", "Highest peak in Karnataka.", 0, 3.0, False, 4.8, 13.3909, 75.7213, "morning"),
        ("Coffee Museum", "museum", "Indoor coffee brewing history museum.", 50, 1.5, True, 4.3, 13.3292, 75.7755, "afternoon"),
        ("Hirekolale Lake", "viewpoint", "Tranquil mountain lake for sunset.", 0, 1.5, False, 4.5, 13.3422, 75.7204, "evening"),
    ]),
    _make_dest("Hampi", "Karnataka, India", "Karnataka", "UNESCO World Heritage boulder ruins, Vittala Temple, and Tungabhadra river.", "heritage", "October to February", 1800, 3, "warm", 15.3350, 76.4600, 4.6, 4.8, True, True, "Wear sun protection and sturdy walking shoes.", [
        ("Virupaksha Temple", "temple", "7th-century living temple complex.", 50, 2.0, False, 4.8, 15.3350, 76.4600, "morning"),
        ("Vittala Temple & Stone Chariot", "heritage", "Iconic musical pillars and stone chariot.", 40, 2.5, False, 4.9, 15.3422, 76.4754, "morning"),
        ("Archaeological Museum Kamalapura", "museum", "Indoor Vijayanagara sculptures gallery.", 20, 1.5, True, 4.3, 15.3080, 76.4660, "afternoon"),
    ]),
    _make_dest("Gokarna", "Karnataka, India", "Karnataka", "Laid-back beaches, Om Beach trek, Mahabaleshwar Temple, and cliff cafes.", "beach", "October to March", 1900, 3, "tropical", 14.5479, 74.3188, 4.5, 4.7, True, True),
    _make_dest("Udupi", "Karnataka, India", "Karnataka", "Sri Krishna Matha temple, Malpe Beach, St. Mary's Island, and Udupi cuisine.", "beach", "October to March", 1800, 2, "tropical", 13.3409, 74.7421, 4.8, 4.6, True, True),
    _make_dest("Mangaluru", "Karnataka, India", "Karnataka", "Coastal port city with Panambur Beach, Kadri Temple, and coastal seafood.", "city", "October to February", 2100, 2, "tropical", 12.9141, 74.8560, 4.6, 4.4, True, True),
    _make_dest("Badami", "Karnataka, India", "Karnataka", "Red sandstone rock-cut cave temples, Agastya Lake, Pattadakal, and Aihole.", "heritage", "October to February", 1600, 2, "warm", 15.9189, 75.6767, 4.6, 4.5, True, True),
    _make_dest("Jog Falls", "Karnataka, India", "Karnataka", "India's second-highest plunge waterfall amidst lush Sharavathi valley.", "nature", "July to December", 1700, 2, "cool", 14.2292, 74.8125, 4.5, 4.7, True, True),
    _make_dest("Dandeli", "Karnataka, India", "Karnataka", "Kali River white-water rafting, wildlife sanctuary, and jungle lodges.", "adventure", "October to May", 2300, 2, "pleasant", 15.2361, 74.6173, 4.5, 4.6, True, True),
    _make_dest("Sakleshpur", "Karnataka, India", "Karnataka", "Western Ghats coffee estates, Manjarabad star fort, and trekking trails.", "hill_station", "October to March", 2000, 2, "cool", 12.9442, 75.7866, 4.6, 4.5, True, True),
    _make_dest("Kabini", "Karnataka, India", "Karnataka", "Premier wildlife safari destination famous for black panthers and elephants.", "nature", "October to May", 3600, 2, "pleasant", 11.9380, 76.3540, 4.8, 4.7, True, True),
    _make_dest("Belur & Halebidu", "Karnataka, India", "Karnataka", "Exquisite Hoysala stone-carved temples showcasing intricate Indian architecture.", "heritage", "October to March", 1700, 1, "pleasant", 13.1623, 75.8655, 4.7, 4.6, True, True),
    _make_dest("Murudeshwar", "Karnataka, India", "Karnataka", "Towering seaside Shiva statue, temple gopuram, and Netrani scuba diving.", "beach", "October to March", 1900, 2, "tropical", 14.0942, 74.4845, 4.7, 4.6, True, True),
    _make_dest("Nandi Hills", "Karnataka, India", "Karnataka", "Sunrise cloud-carpet viewpoint, Tipu's Drop, and cycling near Bengaluru.", "hill_station", "September to February", 1500, 1, "cool", 13.3702, 77.6835, 4.6, 4.6, True, True),
    _make_dest("Bandipur", "Karnataka, India", "Karnataka", "Tiger reserve and deciduous forest safaris along the Nilgiri foothills.", "nature", "October to May", 2900, 2, "pleasant", 11.6716, 76.6345, 4.7, 4.6, True, True),
    _make_dest("Bidar", "Karnataka, India", "Karnataka", "Historic Bahmani fort, Bidriware handicrafts, and Guru Nanak Jhira Sahib.", "heritage", "October to February", 1500, 2, "warm", 17.9104, 77.5199, 4.5, 4.2, True, True),

    # ==================== INDIA PLACES ====================
    _make_dest("Munnar", "Kerala, India", "India", "Rolling emerald tea gardens, Eravikulam National Park, and cool mountain air.", "hill_station", "September to May", 2600, 3, "cool", 10.0889, 77.0595, 4.8, 4.8),
    _make_dest("Kochi", "Kerala, India", "India", "Fort Kochi Chinese fishing nets, spice markets, and Kathakali heritage.", "heritage", "October to March", 2400, 2, "tropical", 9.9312, 76.2673, 4.7, 4.7),
    _make_dest("Alleppey", "Kerala, India", "India", "Serene Kerala backwaters, houseboat cruises, and coconut-fringed canals.", "nature", "October to March", 3100, 2, "tropical", 9.4981, 76.3388, 4.7, 4.8),
    _make_dest("Wayanad", "Kerala, India", "India", "Edakkal Caves, Banasura Sagar Dam, and misty Western Ghats forests.", "nature", "October to May", 2400, 3, "cool", 11.6854, 76.1320, 4.7, 4.7),
    _make_dest("Ooty", "Tamil Nadu, India", "India", "Nilgiri Blue Mountains, heritage toy train, and botanical gardens.", "hill_station", "October to June", 2300, 3, "cool", 11.4102, 76.6950, 4.7, 4.6),
    _make_dest("Kodaikanal", "Tamil Nadu, India", "India", "Princess of Hill Stations with star-shaped lake, pine forests, and Coaker's Walk.", "hill_station", "October to May", 2400, 3, "cool", 10.2381, 77.4892, 4.7, 4.7),
    _make_dest("Pondicherry", "Puducherry, India", "India", "French colonial White Town, seaside promenade, and Auroville.", "beach", "October to March", 2300, 2, "pleasant", 11.9416, 79.8083, 4.7, 4.6),
    _make_dest("Madurai", "Tamil Nadu, India", "India", "Ancient temple city home to the towering Meenakshi Amman Temple.", "heritage", "October to March", 1900, 2, "warm", 9.9252, 78.1198, 4.6, 4.6),
    _make_dest("Goa", "Goa, India", "India", "Sun-kissed beaches, Portuguese quarters, water sports, and coastal cuisine.", "beach", "November to February", 3200, 4, "tropical", 15.2993, 74.1240, 4.4, 4.9),
    _make_dest("Hyderabad", "Telangana, India", "India", "Charminar, Golconda Fort, Ramoji Film City, and world-famous biryani.", "city", "October to March", 2500, 3, "warm", 17.3850, 78.4867, 4.6, 4.7),
    _make_dest("Mumbai", "Maharashtra, India", "India", "Gateway of India, Marine Drive, Elephanta Caves, and Bollywood hub.", "city", "November to February", 3600, 3, "tropical", 19.0760, 72.8777, 4.5, 4.8),
    _make_dest("Lonavala", "Maharashtra, India", "India", "Sahyadri hill getaway with Bhushi Dam, Karla Caves, and monsoon waterfalls.", "hill_station", "July to February", 2400, 2, "cool", 18.7557, 73.4091, 4.6, 4.6),
    _make_dest("Jaipur", "Rajasthan, India", "India", "The Pink City of Amber Fort, Hawa Mahal, City Palace, and royal bazaars.", "heritage", "October to March", 2500, 3, "warm", 26.9124, 75.7873, 4.4, 4.8),
    _make_dest("Udaipur", "Rajasthan, India", "India", "City of Lakes with marble palaces and Lake Pichola boat rides.", "heritage", "October to March", 2900, 3, "pleasant", 24.5854, 73.7125, 4.7, 4.8),
    _make_dest("Jaisalmer", "Rajasthan, India", "India", "Golden Thar Desert sandstone fort, camel safaris, and Sam Sand Dunes.", "adventure", "November to February", 2600, 3, "warm", 26.9157, 70.9083, 4.5, 4.7),
    _make_dest("Agra", "Uttar Pradesh, India", "India", "Home to the Taj Mahal, Agra Fort, and Fatehpur Sikri.", "heritage", "October to March", 2300, 2, "warm", 27.1767, 78.0081, 4.4, 4.9),
    _make_dest("New Delhi", "Delhi, India", "India", "India Gate, Qutub Minar, Humayun's Tomb, Red Fort, and Chandni Chowk.", "city", "October to March", 2900, 3, "pleasant", 28.6139, 77.2090, 4.3, 4.8),
    _make_dest("Varanasi", "Uttar Pradesh, India", "India", "Ancient spiritual capital on the Ganges with Dashashwamedh Ganga Aarti.", "heritage", "October to March", 2000, 3, "pleasant", 25.3176, 82.9739, 4.3, 4.8),
    _make_dest("Rishikesh", "Uttarakhand, India", "India", "Yoga capital, Ganga Aarti, suspension bridges, and white-water rafting.", "adventure", "September to April", 2000, 3, "pleasant", 30.0869, 78.2676, 4.6, 4.7),
    _make_dest("Manali", "Himachal Pradesh, India", "India", "Himalayan valley of snow peaks, Solang adventure sports, and pine forests.", "adventure", "October to June", 2800, 4, "cold", 32.2432, 77.1892, 4.5, 4.7),
    _make_dest("Shimla", "Himachal Pradesh, India", "India", "Queen of Hills with Mall Road, Jakhu Temple, and Kalka-Shimla toy train.", "hill_station", "March to June", 2700, 3, "cold", 31.1048, 77.1734, 4.7, 4.7),
    _make_dest("Leh-Ladakh", "Ladakh, India", "India", "High-altitude Himalayan desert, Pangong Lake, and ancient monasteries.", "adventure", "May to September", 3800, 5, "cold", 34.1526, 77.5771, 4.4, 4.9, False, True, "Acclimatize 24-48 hours in Leh to prevent altitude sickness."),
    _make_dest("Srinagar", "Jammu & Kashmir, India", "India", "Dal Lake shikara rides, Mughal gardens, and snow-capped Gulmarg access.", "nature", "April to October", 3200, 4, "cold", 34.0837, 74.7973, 4.4, 4.8),
    _make_dest("Amritsar", "Punjab, India", "India", "Golden Temple, Jallianwala Bagh, Wagah Border, and Punjabi cuisine.", "heritage", "October to March", 2100, 2, "pleasant", 31.6340, 74.8723, 4.7, 4.8),
    _make_dest("Darjeeling", "West Bengal, India", "India", "Tiger Hill Kanchenjunga sunrise, tea estates, and Himalayan railway.", "hill_station", "March to May", 2400, 3, "cool", 27.0410, 88.2663, 4.7, 4.7),
    _make_dest("Gangtok", "Sikkim, India", "India", "Tsomgo Lake, Rumtek Monastery, and panoramic Eastern Himalaya views.", "hill_station", "March to June", 2700, 4, "cool", 27.3314, 88.6138, 4.8, 4.7),
    _make_dest("Shillong", "Meghalaya, India", "India", "Scotland of the East, living root bridges nearby, and misty waterfalls.", "nature", "September to May", 2500, 3, "cool", 25.5788, 91.8933, 4.7, 4.7),
    _make_dest("Andaman", "Andaman & Nicobar, India", "India", "Radhanagar Beach, Havelock Island scuba diving, and Cellular Jail.", "beach", "November to May", 4200, 5, "tropical", 11.6234, 92.7265, 4.8, 4.9),

    # ==================== WORLD PLACES ====================
    _make_dest("Dubai", "United Arab Emirates", "World", "Burj Khalifa, Desert Safari, Palm Jumeirah, and luxury shopping.", "city", "November to March", 9500, 4, "warm", 25.2048, 55.2708, 4.9, 4.9),
    _make_dest("Singapore", "Singapore", "World", "Gardens by the Bay, Marina Bay Sands, Sentosa Island, and hawker centers.", "city", "Year-round", 10500, 4, "tropical", 1.3521, 103.8198, 4.9, 4.9),
    _make_dest("Bangkok", "Thailand", "World", "Grand Palace, floating markets, Wat Arun, and vibrant street food.", "city", "November to February", 5500, 4, "tropical", 13.7563, 100.5018, 4.5, 4.8),
    _make_dest("Bali", "Indonesia", "World", "Ubud rice terraces, Uluwatu cliff temples, beaches, and wellness retreats.", "beach", "April to October", 6000, 5, "tropical", -8.3405, 115.0920, 4.7, 4.9),
    _make_dest("Kuala Lumpur", "Malaysia", "World", "Petronas Twin Towers, Batu Caves, and multicultural street food.", "city", "May to July", 5800, 3, "tropical", 3.1390, 101.6869, 4.6, 4.7),
    _make_dest("Maldives", "Maldives", "World", "Turquoise coral atolls, overwater villas, and world-class snorkeling.", "beach", "November to April", 15000, 4, "tropical", 4.1755, 73.5093, 4.9, 4.9),
    _make_dest("Colombo", "Sri Lanka", "World", "Coastal capital with Galle Face Green, Gangaramaya Temple, and tea heritage.", "city", "December to March", 4800, 3, "tropical", 6.9271, 79.8612, 4.6, 4.5),
    _make_dest("Kathmandu", "Nepal", "World", "Himalayan gateway with Swayambhunath, Pashupatinath, and Boudhanath.", "heritage", "October to December", 3500, 4, "cool", 27.7172, 85.3240, 4.5, 4.7),
    _make_dest("Tokyo", "Japan", "World", "Shibuya Crossing, Senso-ji Temple, Mount Fuji access, and sushi culture.", "city", "March to May", 12500, 5, "pleasant", 35.6762, 139.6503, 4.9, 4.9),
    _make_dest("Seoul", "South Korea", "World", "Gyeongbokgung Palace, Myeongdong, Namsan Tower, and K-culture.", "city", "April to June", 10500, 4, "pleasant", 37.5665, 126.9780, 4.8, 4.8),
    _make_dest("Paris", "France", "World", "Eiffel Tower, Louvre Museum, Seine cruises, and Montmartre cafes.", "heritage", "April to October", 14500, 5, "pleasant", 48.8566, 2.3522, 4.5, 4.9),
    _make_dest("London", "United Kingdom", "World", "Big Ben, British Museum, Tower Bridge, and West End theatres.", "city", "May to September", 15500, 5, "cool", 51.5074, -0.1278, 4.7, 4.9),
    _make_dest("Rome", "Italy", "World", "Colosseum, Vatican Museums, Trevi Fountain, and authentic Italian cuisine.", "heritage", "April to June", 13000, 4, "pleasant", 41.9028, 12.4964, 4.5, 4.9),
    _make_dest("Zurich", "Switzerland", "World", "Swiss Alps gateway, Lake Zurich, Old Town, and scenic alpine trains.", "nature", "June to September", 18000, 4, "cold", 47.3769, 8.5417, 4.9, 4.8),
    _make_dest("Istanbul", "Turkey", "World", "Hagia Sophia, Blue Mosque, Grand Bazaar, and Bosphorus Strait.", "heritage", "April to May", 8500, 4, "pleasant", 41.0082, 28.9784, 4.5, 4.8),
    _make_dest("New York", "United States", "World", "Times Square, Central Park, Statue of Liberty, and Broadway.", "city", "April to June", 17500, 5, "pleasant", 40.7128, -74.0060, 4.5, 4.9),
    _make_dest("Sydney", "Australia", "World", "Sydney Opera House, Harbour Bridge, and Bondi Beach.", "city", "September to November", 14500, 5, "pleasant", -33.8688, 151.2093, 4.8, 4.8),
    _make_dest("Cairo", "Egypt", "World", "Pyramids of Giza, Great Sphinx, Egyptian Museum, and Nile cruises.", "heritage", "October to April", 6500, 4, "warm", 30.0444, 31.2357, 4.3, 4.8),
]


def seed_database(db: Session) -> None:
    """Populate/upsert destinations, attractions, hotels, transport, reviews, and demo accounts."""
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

    existing_names = {row[0] for row in db.query(Destination.name).all()}

    for d in DESTINATIONS_DATA:
        if d["name"] in existing_names:
            continue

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

        base_cost = d["avg_daily_cost_inr"]
        for name_suffix, atype, mult, rating, dist, fac, sent in [
            ("Backpacker Hostel", "hostel", 0.35, 4.2, 1.2, "WiFi,Lockers,Common Kitchen", 0.78),
            ("Heritage Stay", "homestay", 0.55, 4.6, 2.0, "WiFi,Breakfast,Parking,Local Guide", 0.90),
            ("Grand Resort & Hotel", "resort", 1.15, 4.7, 4.5, "WiFi,Breakfast,Pool,Spa,Parking", 0.88),
        ]:
            db.add(Accommodation(
                destination_id=dest.id,
                name=f"{d['name']} {name_suffix}",
                accommodation_type=atype,
                price_per_night_inr=round(base_cost * mult, -1),
                rating=rating,
                distance_to_center_km=dist,
                facilities=fac,
                sentiment_score=sent,
                data_source="sample_dataset",
                latitude=d["latitude"] + 0.01,
                longitude=d["longitude"] + 0.01,
            ))

        for author, rating, comment, slabel, sconf in [
            ("Priya N.", 4.8, f"Loved {d['name']}! Great atmosphere, local food, and clean stays.", "positive", 0.94),
            ("Rohan K.", 4.2, f"Good value trip to {d['name']}. Popular spots can be busy on weekends.", "positive", 0.79),
            ("Meera S.", 3.6, f"Nice scenery in {d['name']}, though rain delayed our outdoor walk.", "neutral", 0.65),
        ]:
            db.add(Review(
                destination_id=dest.id,
                author_name=author,
                rating=rating,
                comment=comment,
                sentiment_label=slabel,
                sentiment_confidence=sconf,
                is_approved=True,
            ))

        dist_blr = round(((d["latitude"] - 12.9716) ** 2 + (d["longitude"] - 77.5946) ** 2) ** 0.5 * 111.0, 0)
        dist_blr = max(dist_blr, 65.0)
        is_world = d["region"] == "World"

        if not is_world and dist_blr <= 3000:
            db.add(TransportOption(
                origin_city="Bengaluru",
                destination_name=d["name"],
                mode="bus",
                operator_name="KSRTC / Intercity Express",
                distance_km=dist_blr,
                duration_hours=round(dist_blr / 48.0, 1),
                estimated_cost_inr=round(max(250.0, dist_blr * 1.9), -1),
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
                estimated_cost_inr=round(max(180.0, dist_blr * 1.3), -1),
                convenience_score=4.4,
                departure_window="07:15 Morning / 21:00 Night",
                data_source="sample_dataset",
            ))

        db.add(TransportOption(
            origin_city="Bengaluru",
            destination_name=d["name"],
            mode="flight",
            operator_name="International / Domestic Air Shuttle",
            distance_km=dist_blr,
            duration_hours=round(max(1.2, dist_blr / 720.0 + (2.0 if is_world else 1.0)), 1),
            estimated_cost_inr=round(max(2800.0, dist_blr * (6.2 if is_world else 3.8)), -2),
            convenience_score=4.8,
            departure_window="08:00 / 14:30 / 21:15",
            data_source="sample_dataset",
        ))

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
