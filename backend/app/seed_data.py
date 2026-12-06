"""Curated dataset for TravelMate AI: Karnataka, India, and World destinations with famous tourist places, realistic costs, hotels, transport, and reviews."""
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
            (f"{name} Old Town & Landmark Square", "heritage", f"Famous historic center and landmarks of {name}.", 50, 2.0, False, 4.6, lat + 0.008, lon + 0.008, "morning"),
            (f"{name} City Museum & Gallery", "museum", f"Indoor museum showcasing regional culture of {name}.", 100, 1.5, True, 4.4, lat - 0.006, lon + 0.005, "afternoon"),
            (f"{name} Scenic Viewpoint", "viewpoint", f"Popular sunset and photography spot in {name}.", 0, 1.5, False, 4.7, lat + 0.012, lon - 0.007, "evening"),
        ],
    }


DESTINATIONS_DATA = [
    # ==================== KARNATAKA PLACES ====================
    _make_dest("Bengaluru", "Karnataka, India", "Karnataka", "Garden City, tech hub, Lalbagh Botanical Garden, Cubbon Park, and vibrant cafes.", "city", "October to February", 2200, 2, "pleasant", 12.9716, 77.5946, 4.6, 4.8, True, True, "Use Namma Metro for fast city commutes.", [
        ("Lalbagh Botanical Garden", "nature", "Historic glasshouse and century-old gardens.", 30, 2.0, False, 4.7, 12.9507, 77.5848, "morning"),
        ("Cubbon Park & Vidhana Soudha", "heritage", "300-acre green lung and iconic neo-Dravidian legislature.", 0, 1.5, False, 4.7, 12.9764, 77.5929, "morning"),
        ("Visvesvaraya Industrial Museum", "museum", "Interactive indoor science and space museum.", 95, 2.0, True, 4.6, 12.9752, 77.5963, "afternoon"),
        ("Bangalore Palace", "heritage", "Tudor-style royal palace and grounds.", 240, 2.0, True, 4.4, 12.9988, 77.5921, "afternoon"),
    ]),
    _make_dest("Mysuru", "Karnataka, India", "Karnataka", "Royal city of Mysuru Palace, Chamundi Hills, Brindavan Gardens, and silk.", "heritage", "October to March", 1600, 2, "pleasant", 12.2958, 76.6394, 4.8, 4.8, True, True, "Palace illumination happens on Sundays and holidays.", [
        ("Mysuru Palace", "heritage", "Opulent Indo-Saracenic royal residence.", 100, 2.5, True, 4.9, 12.3052, 76.6552, "morning"),
        ("Chamundi Hill Temple", "temple", "Hilltop temple with panoramic city views.", 0, 1.5, False, 4.7, 12.2724, 76.6707, "morning"),
        ("Mysuru Zoo (Sri Chamarajendra)", "nature", "One of India's oldest and best-maintained zoos.", 100, 2.5, False, 4.7, 12.3022, 76.6639, "afternoon"),
        ("Brindavan Gardens", "nature", "Musical fountain terraced gardens.", 50, 2.0, False, 4.4, 12.4217, 76.5728, "evening"),
    ]),
    _make_dest("Coorg", "Karnataka, India", "Karnataka", "Misty coffee plantations, Abbey Falls, Raja's Seat, and Kodava culture.", "nature", "October to March", 1900, 3, "cool", 12.4244, 75.7382, 4.7, 4.8, True, True, "Hill roads can be foggy at night; carry rain gear in monsoon.", [
        ("Abbey Falls", "waterfall", "Scenic waterfall surrounded by coffee and spice estates.", 50, 1.5, False, 4.5, 12.4584, 75.7166, "morning"),
        ("Raja's Seat", "viewpoint", "Panoramic valley sunset viewpoint.", 20, 1.5, False, 4.6, 12.4143, 75.7365, "evening"),
        ("Dubare Elephant Camp", "nature", "Riverbank elephant camp and Cauvery rafting.", 150, 2.5, False, 4.4, 12.3711, 75.9022, "morning"),
        ("Madikeri Fort & Museum", "museum", "19th-century fort and indoor museum.", 25, 1.5, True, 4.2, 12.4210, 75.7396, "afternoon"),
    ]),
    _make_dest("Chikmagalur", "Karnataka, India", "Karnataka", "Birthplace of Indian coffee, Mullayanagiri peak treks, and serene homestays.", "hill_station", "September to March", 1800, 3, "cool", 13.3161, 75.7720, 4.6, 4.7, True, True, "Hire local jeeps for steep Mullayanagiri stretches.", [
        ("Mullayanagiri Peak", "trek", "Highest peak in Karnataka.", 0, 3.0, False, 4.8, 13.3909, 75.7213, "morning"),
        ("Baba Budangiri", "viewpoint", "Sacred mountain ridge and cave shrine.", 0, 2.0, False, 4.6, 13.4375, 75.7647, "morning"),
        ("Coffee Museum", "museum", "Indoor coffee brewing history museum.", 50, 1.5, True, 4.3, 13.3292, 75.7755, "afternoon"),
        ("Hirekolale Lake", "viewpoint", "Tranquil mountain lake for sunset.", 0, 1.5, False, 4.5, 13.3422, 75.7204, "evening"),
    ]),
    _make_dest("Hampi", "Karnataka, India", "Karnataka", "UNESCO World Heritage boulder ruins, Vittala Temple, and Tungabhadra river.", "heritage", "October to February", 1400, 3, "warm", 15.3350, 76.4600, 4.6, 4.8, True, True, "Wear sun protection and sturdy walking shoes.", [
        ("Virupaksha Temple", "temple", "7th-century living temple complex.", 50, 2.0, False, 4.8, 15.3350, 76.4600, "morning"),
        ("Vittala Temple & Stone Chariot", "heritage", "Iconic musical pillars and stone chariot.", 40, 2.5, False, 4.9, 15.3422, 76.4754, "morning"),
        ("Lotus Mahal & Elephant Stables", "heritage", "Indo-Islamic royal enclosure architecture.", 40, 1.5, False, 4.7, 15.3248, 76.4683, "afternoon"),
        ("Matanga Hill Sunset", "viewpoint", "360-degree panoramic sunset over Hampi ruins.", 0, 1.5, False, 4.8, 15.3340, 76.4650, "evening"),
    ]),
    _make_dest("Udupi", "Karnataka, India", "Karnataka", "Sri Krishna Matha temple, Malpe Beach, St. Mary's Island, and authentic Udupi cuisine.", "beach", "October to March", 1300, 2, "tropical", 13.3409, 74.7421, 4.8, 4.7, True, True, "Take ferry from Malpe harbour before 4 PM for St. Mary's Island.", [
        ("Sri Krishna Matha Temple", "temple", "Famous 13th-century temple and sacred Car Street.", 0, 1.5, True, 4.9, 13.3414, 74.7520, "morning"),
        ("Malpe Beach", "beach", "Golden sandy beach with sea walk and water sports.", 0, 2.0, False, 4.6, 13.3526, 74.7024, "evening"),
        ("St. Mary's Island", "nature", "Unique hexagonal basalt rock formations accessible by boat.", 300, 2.5, False, 4.8, 13.3792, 74.6730, "morning"),
        ("Kaup Beach & Lighthouse", "viewpoint", "Rocky coast with 1901 lighthouse panoramic view.", 20, 1.5, False, 4.7, 13.2225, 74.7376, "evening"),
    ]),
    _make_dest("Mangaluru", "Karnataka, India", "Karnataka", "Coastal port city with Panambur Beach, Kadri Temple, Tannirbhavi, and coastal cuisine.", "city", "October to February", 1500, 2, "tropical", 12.9141, 74.8560, 4.6, 4.6, True, True, "Try local Mangalore buns, neer dosa, and Pabbas ice cream.", [
        ("Panambur Beach", "beach", "Clean coastal beach famous for sunsets and jet skiing.", 0, 2.0, False, 4.6, 12.9416, 74.8007, "evening"),
        ("Kadri Manjunath Temple", "temple", "Ancient hilltop bronze-statue temple.", 0, 1.5, False, 4.7, 12.8891, 74.8562, "morning"),
        ("Tannirbhavi Beach & Tree Park", "beach", "Peaceful shoreline accessible via ferry or road.", 0, 2.0, False, 4.6, 12.8935, 74.8126, "evening"),
        ("St. Aloysius Chapel", "heritage", "Famous 19th-century chapel with hand-painted frescoes.", 0, 1.0, True, 4.8, 12.8726, 74.8453, "afternoon"),
    ]),
    _make_dest("Gokarna", "Karnataka, India", "Karnataka", "Laid-back beaches, Om Beach trek, Mahabaleshwar Temple, and cliff cafes.", "beach", "October to March", 1400, 3, "tropical", 14.5479, 74.3188, 4.5, 4.7, True, True, "Carry flashlights if walking beach trails after sunset.", [
        ("Om Beach", "beach", "Om-shaped natural coastline with water sports and cafes.", 0, 2.5, False, 4.7, 14.5197, 74.3235, "evening"),
        ("Mahabaleshwar Temple", "temple", "Historic granite Shiva temple near main beach.", 0, 1.0, True, 4.8, 14.5425, 74.3164, "morning"),
        ("Kudle Beach", "beach", "Crescent sunset beach popular with backpackers.", 0, 2.0, False, 4.6, 14.5318, 74.3167, "evening"),
        ("Mirjan Fort", "heritage", "16th-century moss-covered laterite fort.", 0, 1.5, False, 4.5, 14.4882, 74.4176, "afternoon"),
    ]),
    _make_dest("Murudeshwar", "Karnataka, India", "Karnataka", "Towering seaside Shiva statue, 20-story Raja Gopuram, and Netrani scuba diving.", "beach", "October to March", 1400, 2, "tropical", 14.0942, 74.4845, 4.7, 4.7, True, True, "Book Netrani Island scuba diving a day in advance.", [
        ("Murudeshwar Temple & Shiva Statue", "temple", "123-ft Shiva statue overlooking the Arabian Sea.", 0, 2.0, False, 4.9, 14.0942, 74.4845, "morning"),
        ("Raja Gopuram Lift View", "viewpoint", "20-story temple tower elevator viewpoint.", 20, 1.0, True, 4.7, 14.0944, 74.4850, "afternoon"),
        ("Murudeshwar Beach", "beach", "Scenic temple-side beach.", 0, 1.5, False, 4.5, 14.0930, 74.4865, "evening"),
    ]),
    _make_dest("Jog Falls", "Karnataka, India", "Karnataka", "India's second-highest plunge waterfall amidst lush Sharavathi valley.", "nature", "July to December", 1200, 1, "cool", 14.2292, 74.8125, 4.5, 4.7, True, True, "Steps down to the base close during heavy monsoon.", [
        ("Jog Falls Main Viewpoint", "waterfall", "Raja, Rani, Roarer, and Rocket cascades.", 20, 2.0, False, 4.8, 14.2292, 74.8125, "morning"),
        ("Linganamakki Dam View", "viewpoint", "Scenic reservoir viewpoint nearby.", 0, 1.0, False, 4.3, 14.1780, 74.8460, "afternoon"),
    ]),
    _make_dest("Badami", "Karnataka, India", "Karnataka", "Red sandstone rock-cut cave temples, Agastya Lake, Pattadakal, and Aihole.", "heritage", "October to February", 1300, 2, "warm", 15.9189, 75.6767, 4.6, 4.6, True, True, "Visit caves early morning to beat the afternoon heat.", [
        ("Badami Cave Temples", "heritage", "6th-century Chalukya rock-cut cliff caves.", 40, 2.5, False, 4.8, 15.9149, 75.6854, "morning"),
        ("Bhootnath Temple & Agastya Lake", "temple", "Sandstone lakeside temple reflection.", 0, 1.0, False, 4.7, 15.9175, 75.6872, "evening"),
        ("Pattadakal UNESCO Monuments", "heritage", "8th-century Chalukya temple complex.", 40, 2.0, False, 4.8, 15.9488, 75.8165, "afternoon"),
    ]),
    _make_dest("Dandeli", "Karnataka, India", "Karnataka", "Kali River white-water rafting, wildlife sanctuary, and jungle lodges.", "adventure", "October to May", 1800, 2, "pleasant", 15.2361, 74.6173, 4.5, 4.6, True, True, "Choose certified rafting operators.", [
        ("Kali River Rafting", "trek", "Grade II-III white-water rafting.", 600, 3.0, False, 4.8, 15.2450, 74.6250, "morning"),
        ("Syntheri Rocks", "nature", "300-ft monolithic limestone gorge.", 20, 1.5, False, 4.5, 15.0250, 74.5500, "afternoon"),
        ("Supa Dam Viewpoint", "viewpoint", "Reservoir and forest valley.", 0, 1.0, False, 4.4, 15.2760, 74.5250, "evening"),
    ]),
    _make_dest("Sakleshpur", "Karnataka, India", "Karnataka", "Western Ghats coffee estates, Manjarabad star fort, and trekking trails.", "hill_station", "October to March", 1600, 2, "cool", 12.9442, 75.7866, 4.6, 4.5, True, True, "Carry leech socks during monsoon treks.", [
        ("Manjarabad Fort", "heritage", "Tipu Sultan's 8-pointed star-shaped hill fort.", 0, 1.5, False, 4.6, 12.9182, 75.7568, "morning"),
        ("Bisle Ghat Viewpoint", "viewpoint", "Misty valley view of three mountain ranges.", 0, 1.5, False, 4.7, 12.7160, 75.6890, "evening"),
    ]),
    _make_dest("Kabini", "Karnataka, India", "Karnataka", "Premier wildlife safari destination famous for black panthers and elephants.", "nature", "October to May", 3200, 2, "pleasant", 11.9380, 76.3540, 4.8, 4.7, True, True, "Book Jungle Lodges safari slots weeks ahead.", [
        ("Nagarhole Kabini Safari", "nature", "Jeep and boat wildlife safari.", 1200, 3.0, False, 4.9, 11.9450, 76.3400, "morning"),
        ("Kabini Backwaters", "viewpoint", "Elephant congregation along riverbanks.", 0, 1.5, False, 4.8, 11.9380, 76.3540, "evening"),
    ]),
    _make_dest("Belur & Halebidu", "Karnataka, India", "Karnataka", "Exquisite Hoysala stone-carved temples showcasing intricate Indian architecture.", "heritage", "October to March", 1300, 1, "pleasant", 13.1623, 75.8655, 4.7, 4.7, True, True, "Hire an ASI guide to appreciate the soapstone carvings.", [
        ("Chennakeshava Temple Belur", "heritage", "12th-century Hoysala masterpiece.", 0, 2.0, False, 4.9, 13.1629, 75.8606, "morning"),
        ("Hoysaleswara Temple Halebidu", "heritage", "Twin-shrine soapstone architectural marvel.", 0, 2.0, False, 4.9, 13.2130, 75.9942, "afternoon"),
    ]),
    _make_dest("Nandi Hills", "Karnataka, India", "Karnataka", "Sunrise cloud-carpet viewpoint, Tipu's Drop, and cycling near Bengaluru.", "hill_station", "September to February", 900, 1, "cool", 13.3702, 77.6835, 4.6, 4.6, True, True, "Reach gate before 5:45 AM on weekends for sunrise.", [
        ("Tipu's Drop & Sunrise Point", "viewpoint", "Cliffside cloud-carpet sunrise.", 20, 2.0, False, 4.7, 13.3702, 77.6835, "morning"),
        ("Bhoga Nandeeshwara Temple", "temple", "Ancient 9th-century temple at the foothills.", 0, 1.0, False, 4.7, 13.3941, 77.7016, "afternoon"),
    ]),
    _make_dest("Bandipur", "Karnataka, India", "Karnataka", "Tiger reserve and deciduous forest safaris along the Nilgiri foothills.", "nature", "October to May", 2400, 2, "pleasant", 11.6716, 76.6345, 4.7, 4.6, True, True, "Highway through forest closes 9 PM to 6 AM.", [
        ("Bandipur Tiger Reserve Safari", "nature", "Morning forest bus/jeep safari.", 500, 2.5, False, 4.7, 11.6716, 76.6345, "morning"),
        ("Himavad Gopalaswamy Betta", "temple", "Misty hilltop temple in the reserve.", 50, 2.0, False, 4.8, 11.7160, 76.6200, "afternoon"),
    ]),
    _make_dest("Bidar", "Karnataka, India", "Karnataka", "Historic Bahmani fort, Bidriware handicrafts, and Guru Nanak Jhira Sahib.", "heritage", "October to February", 1200, 2, "warm", 17.9104, 77.5199, 4.5, 4.3, True, True, "Visit Rangeen Mahal inside Bidar Fort.", [
        ("Bidar Fort", "heritage", "15th-century Bahmani fort with Persian arches.", 25, 2.0, False, 4.6, 17.9212, 77.5305, "morning"),
        ("Guru Nanak Jhira Sahib", "temple", "Sacred Sikh shrine with natural spring.", 0, 1.5, True, 4.8, 17.9165, 77.5082, "afternoon"),
    ]),

    # ==================== INDIA PLACES ====================
    _make_dest("Munnar", "Kerala, India", "India", "Rolling emerald tea gardens, Eravikulam National Park, and cool mountain air.", "hill_station", "September to May", 2100, 3, "cool", 10.0889, 77.0595, 4.8, 4.8, True, True, "Carry warm layers; evenings drop below 15°C.", [
        ("Eravikulam National Park", "nature", "Nilgiri Tahr sanctuary and shola grasslands.", 200, 3.0, False, 4.7, 10.1973, 77.0586, "morning"),
        ("Tata Tea Museum", "museum", "Indoor tea-processing heritage tour.", 150, 1.5, True, 4.4, 10.0970, 77.0650, "afternoon"),
        ("Top Station", "viewpoint", "High-altitude panoramic viewpoint.", 0, 2.0, False, 4.6, 10.1257, 77.2454, "morning"),
    ]),
    _make_dest("Kochi", "Kerala, India", "India", "Fort Kochi Chinese fishing nets, spice markets, and Kathakali heritage.", "heritage", "October to March", 1900, 2, "tropical", 9.9312, 76.2673, 4.7, 4.7, True, True, "Use Ro-Ro ferry between Fort Kochi and Vypeen.", [
        ("Fort Kochi & Chinese Fishing Nets", "heritage", "Iconic cantilevered fishing nets at sunset.", 0, 2.0, False, 4.7, 9.9658, 76.2421, "evening"),
        ("Mattancherry Dutch Palace", "museum", "16th-century palace with Kerala murals.", 10, 1.5, True, 4.5, 9.9583, 76.2594, "afternoon"),
    ]),
    _make_dest("Alleppey", "Kerala, India", "India", "Serene Kerala backwaters, houseboat cruises, and coconut-fringed canals.", "nature", "October to March", 2600, 2, "tropical", 9.4981, 76.3388, 4.7, 4.8, True, True, "Shikara boats are a budget alternative to full houseboats.", [
        ("Alleppey Backwater Cruise", "nature", "Scenic canal boat ride past paddy fields.", 600, 3.0, False, 4.8, 9.4981, 76.3388, "morning"),
        ("Alappuzha Beach & Pier", "beach", "150-year-old sea pier sunset.", 0, 1.5, False, 4.5, 9.4926, 76.3183, "evening"),
    ]),
    _make_dest("Wayanad", "Kerala, India", "India", "Edakkal Caves, Banasura Sagar Dam, and misty Western Ghats forests.", "nature", "October to May", 1900, 3, "cool", 11.6854, 76.1320, 4.7, 4.7, True, True, "Edakkal Caves close by 4 PM.", [
        ("Edakkal Caves", "heritage", "Prehistoric Neolithic rock engravings.", 50, 2.5, False, 4.7, 11.6267, 76.2342, "morning"),
        ("Banasura Sagar Dam", "viewpoint", "India's largest earthen dam surrounded by hills.", 40, 2.0, False, 4.6, 11.6704, 75.9578, "afternoon"),
    ]),
    _make_dest("Ooty", "Tamil Nadu, India", "India", "Nilgiri Blue Mountains, heritage toy train, and botanical gardens.", "hill_station", "October to June", 1900, 3, "cool", 11.4102, 76.6950, 4.7, 4.6, True, True, "Reserve Nilgiri Mountain Railway seats early.", [
        ("Government Botanical Garden", "nature", "55-acre terraced Nilgiri flora garden.", 50, 2.0, False, 4.5, 11.4184, 76.7114, "morning"),
        ("Doddabetta Peak", "viewpoint", "Highest peak in the Nilgiris.", 20, 1.5, False, 4.4, 11.4008, 76.7358, "morning"),
    ]),
    _make_dest("Kodaikanal", "Tamil Nadu, India", "India", "Princess of Hill Stations with star-shaped lake, pine forests, and Coaker's Walk.", "hill_station", "October to May", 2000, 3, "cool", 10.2381, 77.4892, 4.7, 4.7, True, True, "Morning mist clears around 9 AM at Pillar Rocks.", [
        ("Kodai Lake & Coaker's Walk", "viewpoint", "Boating and cliffside valley promenade.", 50, 2.5, False, 4.7, 10.2343, 77.4865, "morning"),
        ("Pillar Rocks & Pine Forest", "nature", "Three giant granite pillars in mist.", 20, 2.0, False, 4.6, 10.2108, 77.4682, "afternoon"),
    ]),
    _make_dest("Pondicherry", "Puducherry, India", "India", "French colonial White Town, seaside promenade, and Auroville.", "beach", "October to March", 1800, 2, "pleasant", 11.9416, 79.8083, 4.7, 4.6, True, True, "Rent bicycles or scooters for White Town lanes.", [
        ("Promenade Beach & White Town", "beach", "Pedestrian seafront and French colonial streets.", 0, 2.0, False, 4.7, 11.9338, 79.8358, "evening"),
        ("Auroville Matrimandir View", "heritage", "Experimental township and peaceful gardens.", 0, 2.5, False, 4.6, 12.0069, 79.8106, "morning"),
    ]),
    _make_dest("Madurai", "Tamil Nadu, India", "India", "Ancient temple city home to the towering Meenakshi Amman Temple.", "heritage", "October to March", 1500, 2, "warm", 9.9252, 78.1198, 4.6, 4.6, True, True, "Follow temple dress code; phones are restricted inside.", [
        ("Meenakshi Amman Temple", "temple", "Iconic Dravidian temple with 14 colorful gopurams.", 50, 2.5, True, 4.9, 9.9195, 78.1193, "morning"),
        ("Thirumalai Nayakkar Palace", "heritage", "17th-century Indo-Saracenic palace.", 50, 1.5, True, 4.5, 9.9151, 78.1238, "afternoon"),
    ]),
    _make_dest("Goa", "Goa, India", "India", "Sun-kissed beaches, Portuguese quarters, water sports, and coastal cuisine.", "beach", "November to February", 2400, 4, "tropical", 15.2993, 74.1240, 4.4, 4.9, True, True, "Use licensed taxis/scooters with helmets.", [
        ("Baga & Calangute Beach", "beach", "Lively North Goa coastline and water sports.", 0, 3.0, False, 4.4, 15.5553, 73.7517, "evening"),
        ("Basilica of Bom Jesus", "heritage", "UNESCO World Heritage baroque church.", 0, 1.5, True, 4.7, 15.5009, 73.9116, "morning"),
        ("Fort Aguada", "heritage", "17th-century coastal Portuguese fort.", 50, 2.0, False, 4.5, 15.4920, 73.7737, "evening"),
    ]),
    _make_dest("Hyderabad", "Telangana, India", "India", "Charminar, Golconda Fort, Ramoji Film City, and world-famous biryani.", "city", "October to March", 2000, 3, "warm", 17.3850, 78.4867, 4.6, 4.7, True, True, "Visit Golconda Fort for the evening light & sound show.", [
        ("Charminar & Laad Bazaar", "heritage", "16th-century monument and bangle market.", 25, 2.0, False, 4.7, 17.3616, 78.4747, "morning"),
        ("Golconda Fort", "heritage", "Acoustic citadel and royal ruins.", 25, 2.5, False, 4.7, 17.3833, 78.4011, "afternoon"),
        ("Salar Jung Museum", "museum", "One of India's largest indoor art museums.", 50, 2.0, True, 4.6, 17.3714, 78.4804, "afternoon"),
    ]),
    _make_dest("Mumbai", "Maharashtra, India", "India", "Gateway of India, Marine Drive, Elephanta Caves, and Bollywood hub.", "city", "November to February", 2800, 3, "tropical", 19.0760, 72.8777, 4.5, 4.8, True, True, "Use local trains or Metro during peak hours.", [
        ("Gateway of India & Marine Drive", "heritage", "Iconic waterfront arch and Queen's Necklace.", 0, 2.5, False, 4.8, 18.9220, 72.8347, "evening"),
        ("Elephanta Caves", "heritage", "UNESCO rock-cut island caves via ferry.", 40, 3.5, False, 4.6, 18.9633, 72.9315, "morning"),
    ]),
    _make_dest("Lonavala", "Maharashtra, India", "India", "Sahyadri hill getaway with Bhushi Dam, Karla Caves, and monsoon waterfalls.", "hill_station", "July to February", 1900, 2, "cool", 18.7557, 73.4091, 4.6, 4.6, True, True, "Carry rainwear during June-September.", [
        ("Tiger's Leap & Bhushi Dam", "viewpoint", "Cliffside valley views and cascading steps.", 0, 2.5, False, 4.5, 18.7291, 73.3958, "morning"),
        ("Karla & Bhaja Caves", "heritage", "Ancient Buddhist rock-cut chaitya halls.", 25, 2.0, False, 4.6, 18.7834, 73.4706, "afternoon"),
    ]),
    _make_dest("Jaipur", "Rajasthan, India", "India", "The Pink City of Amber Fort, Hawa Mahal, City Palace, and royal bazaars.", "heritage", "October to March", 2000, 3, "warm", 26.9124, 75.7873, 4.4, 4.8, True, True, "Use official composite monument tickets.", [
        ("Amber Fort", "heritage", "Grand hilltop sandstone and marble palace.", 100, 3.0, False, 4.8, 26.9855, 75.8513, "morning"),
        ("Hawa Mahal & Jantar Mantar", "heritage", "Iconic honeycomb facade and observatory.", 100, 2.0, False, 4.7, 26.9239, 75.8267, "morning"),
        ("City Palace Museum", "museum", "Royal courtyards and indoor textile galleries.", 200, 2.0, True, 4.6, 26.9258, 75.8237, "afternoon"),
    ]),
    _make_dest("Udaipur", "Rajasthan, India", "India", "City of Lakes with marble palaces and Lake Pichola boat rides.", "heritage", "October to March", 2300, 3, "pleasant", 24.5854, 73.7125, 4.7, 4.8, True, True, "Book Lake Pichola sunset boats early.", [
        ("City Palace Udaipur", "museum", "Ornate lakeside palace museum.", 300, 2.5, True, 4.8, 24.5764, 73.6835, "morning"),
        ("Lake Pichola Boat Ride", "viewpoint", "Scenic boat cruise past Jag Mandir.", 400, 1.5, False, 4.8, 24.5720, 73.6790, "evening"),
    ]),
    _make_dest("Jaisalmer", "Rajasthan, India", "India", "Golden Thar Desert sandstone fort, camel safaris, and Sam Sand Dunes.", "adventure", "November to February", 2100, 3, "warm", 26.9157, 70.9083, 4.5, 4.7, True, True, "Stay hydrated in desert sun.", [
        ("Jaisalmer Golden Fort", "heritage", "Living 12th-century sandstone citadel.", 0, 2.5, False, 4.8, 26.9124, 70.9126, "morning"),
        ("Sam Sand Dunes Safari", "trek", "Sunset camel ride and desert camp.", 600, 3.0, False, 4.7, 26.8286, 70.5111, "evening"),
    ]),
    _make_dest("Agra", "Uttar Pradesh, India", "India", "Home to the Taj Mahal, Agra Fort, and Fatehpur Sikri.", "heritage", "October to March", 1800, 2, "warm", 27.1767, 78.0081, 4.4, 4.9, True, True, "Taj Mahal is closed on Fridays.", [
        ("Taj Mahal", "heritage", "UNESCO Wonder of the World ivory-white marble mausoleum.", 50, 3.0, False, 5.0, 27.1751, 78.0421, "morning"),
        ("Agra Fort", "heritage", "16th-century Mughal red sandstone fortress.", 50, 2.0, False, 4.7, 27.1795, 78.0211, "afternoon"),
    ]),
    _make_dest("New Delhi", "Delhi, India", "India", "India Gate, Qutub Minar, Humayun's Tomb, Red Fort, and Chandni Chowk.", "city", "October to March", 2200, 3, "pleasant", 28.6139, 77.2090, 4.3, 4.8, True, True, "Delhi Metro connects almost every monument.", [
        ("Qutub Minar & Humayun's Tomb", "heritage", "UNESCO Mughal and Sultanate monuments.", 80, 3.0, False, 4.8, 28.5245, 77.1855, "morning"),
        ("India Gate & National Museum", "museum", "War memorial boulevard and indoor museum.", 20, 2.5, True, 4.7, 28.6129, 77.2295, "evening"),
    ]),
    _make_dest("Varanasi", "Uttar Pradesh, India", "India", "Ancient spiritual capital on the Ganges with Dashashwamedh Ganga Aarti.", "heritage", "October to March", 1500, 3, "pleasant", 25.3176, 82.9739, 4.3, 4.8, True, True, "Arrive at Dashashwamedh Ghat by 5:30 PM for Ganga Aarti.", [
        ("Kashi Vishwanath & Dashashwamedh Ghat", "temple", "Sacred riverfront ghats and evening Ganga Aarti.", 0, 3.0, False, 4.9, 25.3068, 83.0104, "evening"),
        ("Sarnath Buddhist Site", "heritage", "Dhamek Stupa and archaeological museum.", 40, 2.0, True, 4.7, 25.3811, 83.0214, "morning"),
    ]),
    _make_dest("Rishikesh", "Uttarakhand, India", "India", "Yoga capital, Ganga Aarti, suspension bridges, and white-water rafting.", "adventure", "September to April", 1600, 3, "pleasant", 30.0869, 78.2676, 4.6, 4.7, True, True, "Choose certified rafting operators.", [
        ("Ganga River Rafting", "trek", "Grade II-III white-water rafting.", 600, 3.0, False, 4.8, 30.1250, 78.3200, "morning"),
        ("Triveni Ghat Ganga Aarti", "temple", "Evening riverside lamp ceremony.", 0, 1.5, False, 4.8, 30.1033, 78.2948, "evening"),
    ]),
    _make_dest("Manali", "Himachal Pradesh, India", "India", "Himalayan valley of snow peaks, Solang adventure sports, and pine forests.", "adventure", "October to June", 2200, 4, "cold", 32.2432, 77.1892, 4.5, 4.7, True, True, "Check Atal Tunnel / Rohtang weather advisories.", [
        ("Solang Valley", "trek", "Paragliding, cable car, and snow activities.", 300, 3.5, False, 4.7, 32.3161, 77.1572, "morning"),
        ("Hadimba Devi Temple", "temple", "Ancient cedar-forest pagoda temple.", 0, 1.5, False, 4.6, 32.2484, 77.1806, "afternoon"),
    ]),
    _make_dest("Shimla", "Himachal Pradesh, India", "India", "Queen of Hills with Mall Road, Jakhu Temple, and Kalka-Shimla toy train.", "hill_station", "March to June", 2100, 3, "cold", 31.1048, 77.1734, 4.7, 4.7, True, True, "Mall Road is pedestrian-only.", [
        ("The Ridge & Mall Road", "heritage", "Colonial promenade and Christ Church.", 0, 2.0, False, 4.7, 31.1048, 77.1734, "evening"),
        ("Jakhu Temple & Kufri", "viewpoint", "Hilltop views and cedar trails.", 0, 2.5, False, 4.6, 31.1008, 77.1844, "morning"),
    ]),
    _make_dest("Leh-Ladakh", "Ladakh, India", "India", "High-altitude Himalayan desert, Pangong Lake, and ancient monasteries.", "adventure", "May to September", 3200, 5, "cold", 34.1526, 77.5771, 4.4, 4.9, False, True, "Acclimatize 24-48 hours in Leh to prevent altitude sickness.", [
        ("Pangong Tso Lake", "nature", "Color-changing high-altitude alpine lake.", 0, 4.0, False, 4.9, 33.7595, 78.6674, "morning"),
        ("Shanti Stupa & Hall of Fame", "museum", "Peace pagoda and indoor Himalayan museum.", 100, 2.5, True, 4.8, 34.1750, 77.5740, "evening"),
    ]),
    _make_dest("Srinagar", "Jammu & Kashmir, India", "India", "Dal Lake shikara rides, Mughal gardens, and snow-capped Gulmarg access.", "nature", "April to October", 2600, 4, "cold", 34.0837, 74.7973, 4.4, 4.8, True, True, "Pre-book Gulmarg Gondola tickets online.", [
        ("Dal Lake Shikara Ride", "nature", "Iconic wooden boat ride past floating markets.", 500, 2.0, False, 4.9, 34.1000, 74.8500, "evening"),
        ("Nishat & Shalimar Mughal Gardens", "heritage", "Terraced lakeside Persian gardens.", 50, 2.0, False, 4.7, 34.1246, 74.8805, "morning"),
    ]),
    _make_dest("Amritsar", "Punjab, India", "India", "Golden Temple, Jallianwala Bagh, Wagah Border, and Punjabi cuisine.", "heritage", "October to March", 1600, 2, "pleasant", 31.6340, 74.8723, 4.7, 4.8, True, True, "Cover your head inside the Golden Temple complex.", [
        ("Golden Temple (Harmandir Sahib)", "temple", "Gilded Sikh sanctum surrounded by Amrit Sarovar.", 0, 2.5, False, 5.0, 31.6200, 74.8765, "morning"),
        ("Wagah Border Ceremony", "heritage", "Evening flag-lowering parade.", 0, 2.5, False, 4.8, 31.6047, 74.5742, "evening"),
    ]),
    _make_dest("Darjeeling", "West Bengal, India", "India", "Tiger Hill Kanchenjunga sunrise, tea estates, and Himalayan railway.", "hill_station", "March to May", 1900, 3, "cool", 27.0410, 88.2663, 4.7, 4.7, True, True, "Leave at 4 AM for Tiger Hill sunrise.", [
        ("Tiger Hill Sunrise", "viewpoint", "Golden dawn over Mt. Kanchenjunga.", 50, 2.0, False, 4.8, 26.9949, 88.2847, "morning"),
        ("Batasia Loop & Toy Train", "heritage", "Spiral Himalayan railway loop.", 30, 1.5, False, 4.7, 27.0169, 88.2484, "afternoon"),
    ]),
    _make_dest("Gangtok", "Sikkim, India", "India", "Tsomgo Lake, Rumtek Monastery, and panoramic Eastern Himalaya views.", "hill_station", "March to June", 2200, 4, "cool", 27.3314, 88.6138, 4.8, 4.7, True, True, "Carry passport-size photos and ID for Tsomgo Lake permits.", [
        ("Tsomgo (Changu) Lake", "nature", "Glacial high-altitude mountain lake.", 200, 3.0, False, 4.8, 27.3748, 88.7634, "morning"),
        ("MG Marg & Rumtek Monastery", "temple", "Pedestrian plaza and Buddhist monastery.", 0, 2.0, True, 4.7, 27.3257, 88.6122, "evening"),
    ]),
    _make_dest("Shillong", "Meghalaya, India", "India", "Scotland of the East, living root bridges nearby, and misty waterfalls.", "nature", "September to May", 2000, 3, "cool", 25.5788, 91.8933, 4.7, 4.7, True, True, "Combine with Cherrapunji & Dawki day trip.", [
        ("Elephant Falls & Shillong Peak", "waterfall", "Three-tiered forest waterfall and city overlook.", 50, 2.0, False, 4.6, 25.5364, 91.8226, "morning"),
        ("Umiam Lake", "viewpoint", "Scenic pine-ringed reservoir.", 0, 1.5, False, 4.7, 25.6562, 91.8963, "evening"),
    ]),
    _make_dest("Andaman", "Andaman & Nicobar, India", "India", "Radhanagar Beach, Havelock Island scuba diving, and Cellular Jail.", "beach", "November to May", 3400, 5, "tropical", 11.6234, 92.7265, 4.8, 4.9, True, True, "Book Makruzz/Govt ferry to Havelock early.", [
        ("Radhanagar Beach (Havelock)", "beach", "Asia's top-rated white sand sunset beach.", 0, 3.0, False, 4.9, 11.9840, 92.9510, "evening"),
        ("Cellular Jail National Memorial", "museum", "Historic colonial prison and light show.", 50, 2.0, True, 4.8, 11.6742, 92.7478, "afternoon"),
    ]),

    # ==================== WORLD PLACES ====================
    _make_dest("Dubai", "United Arab Emirates", "World", "Burj Khalifa, Desert Safari, Palm Jumeirah, and luxury shopping.", "city", "November to March", 8500, 4, "warm", 25.2048, 55.2708, 4.9, 4.9, True, True, "Use Nol Card on Dubai Metro to save on local travel.", [
        ("Burj Khalifa & Dubai Fountain", "viewpoint", "World's tallest tower observation deck.", 3500, 2.5, True, 4.9, 25.1972, 55.2744, "evening"),
        ("Desert Safari & BBQ Camp", "adventure", "Dune bashing and traditional desert dinner.", 2500, 4.0, False, 4.8, 25.0000, 55.4500, "evening"),
    ]),
    _make_dest("Singapore", "Singapore", "World", "Gardens by the Bay, Marina Bay Sands, Sentosa Island, and hawker centers.", "city", "Year-round", 9500, 4, "tropical", 1.3521, 103.8198, 4.9, 4.9, True, True, "Hawker centers offer great meals under ₹500.", [
        ("Gardens by the Bay & Supertrees", "nature", "Futuristic cooled conservatories and light show.", 1800, 3.0, True, 4.9, 1.2816, 103.8636, "evening"),
        ("Sentosa Island & Universal", "adventure", "Theme park, beaches, and cable car.", 4500, 5.0, False, 4.8, 1.2494, 103.8303, "morning"),
    ]),
    _make_dest("Bangkok", "Thailand", "World", "Grand Palace, floating markets, Wat Arun, and vibrant street food.", "city", "November to February", 4800, 4, "tropical", 13.7563, 100.5018, 4.5, 4.8, True, True, "Cover shoulders and knees at the Grand Palace.", [
        ("Grand Palace & Wat Pho", "temple", "Gilded royal palace and Reclining Buddha.", 1200, 3.0, False, 4.8, 13.7500, 100.4913, "morning"),
        ("Chao Phraya River & Wat Arun", "heritage", "Riverside temple cruise at sunset.", 400, 2.0, False, 4.8, 13.7437, 100.4889, "evening"),
    ]),
    _make_dest("Bali", "Indonesia", "World", "Ubud rice terraces, Uluwatu cliff temples, beaches, and wellness retreats.", "beach", "April to October", 5200, 5, "tropical", -8.3405, 115.0920, 4.7, 4.9, True, True, "Keep an International Driving Permit if renting scooters.", [
        ("Ubud Tegallalang Rice Terraces", "nature", "Lush emerald terraced hillsides.", 300, 2.0, False, 4.7, -8.4312, 115.2793, "morning"),
        ("Uluwatu Cliff Temple", "temple", "Ocean-cliff temple and Kecak fire dance.", 500, 2.5, False, 4.8, -8.8291, 115.0849, "evening"),
    ]),
    _make_dest("Kuala Lumpur", "Malaysia", "World", "Petronas Twin Towers, Batu Caves, and multicultural street food.", "city", "May to July", 5000, 3, "tropical", 3.1390, 101.6869, 4.6, 4.7, True, True, "Use Grab and KLIA Ekspres for airport transfers.", [
        ("Petronas Twin Towers & KLCC", "viewpoint", "Iconic skybridge and fountain park.", 1800, 2.0, True, 4.8, 3.1579, 101.7116, "evening"),
        ("Batu Caves", "temple", "Rainbow steps and limestone cave shrine.", 0, 2.0, False, 4.7, 3.2379, 101.6840, "morning"),
    ]),
    _make_dest("Maldives", "Maldives", "World", "Turquoise coral atolls, overwater villas, and world-class snorkeling.", "beach", "November to April", 13500, 4, "tropical", 4.1755, 73.5093, 4.9, 4.9, True, True, "Public islands like Maafushi are much more budget-friendly than private resorts.", [
        ("Maafushi Coral Snorkeling", "beach", "Reef snorkeling with turtles and rays.", 2500, 3.0, False, 4.9, 3.9423, 73.4907, "morning"),
        ("Malé Fish Market & Grand Mosque", "heritage", "Capital island walk and waterfront.", 0, 1.5, False, 4.5, 4.1778, 73.5096, "afternoon"),
    ]),
    _make_dest("Colombo", "Sri Lanka", "World", "Coastal capital with Galle Face Green, Gangaramaya Temple, and tea heritage.", "city", "December to March", 4200, 3, "tropical", 6.9271, 79.8612, 4.6, 4.5, True, True, "Apply for Sri Lanka ETA online prior to arrival.", [
        ("Galle Face Green", "beach", "Oceanfront promenade and street food.", 0, 1.5, False, 4.6, 6.9225, 79.8449, "evening"),
        ("Gangaramaya Temple & Lake", "temple", "Eclectic lakeside Buddhist temple and museum.", 300, 1.5, True, 4.7, 6.9167, 79.8567, "morning"),
    ]),
    _make_dest("Kathmandu", "Nepal", "World", "Himalayan gateway with Swayambhunath, Pashupatinath, and Boudhanath.", "heritage", "October to December", 3000, 4, "cool", 27.7172, 85.3240, 4.5, 4.7, True, True, "Indian citizens need only Voter ID or Passport.", [
        ("Swayambhunath (Monkey Temple)", "temple", "Hilltop ancient stupa overlooking the valley.", 200, 2.0, False, 4.8, 27.7149, 85.2903, "morning"),
        ("Boudhanath Stupa", "heritage", "UNESCO giant mandala stupa.", 300, 2.0, False, 4.9, 27.7215, 85.3620, "evening"),
    ]),
    _make_dest("Tokyo", "Japan", "World", "Shibuya Crossing, Senso-ji Temple, Mount Fuji access, and sushi culture.", "city", "March to May", 11500, 5, "pleasant", 35.6762, 139.6503, 4.9, 4.9, True, True, "Get a Suica/Pasmo IC card for seamless trains.", [
        ("Senso-ji Temple Asakusa", "temple", "Tokyo's oldest Buddhist temple and Nakamise market.", 0, 2.0, False, 4.8, 35.7148, 139.7967, "morning"),
        ("Shibuya Crossing & Meiji Shrine", "city", "World's busiest crossing and forested shrine.", 0, 2.5, False, 4.9, 35.6595, 139.7004, "evening"),
    ]),
    _make_dest("Seoul", "South Korea", "World", "Gyeongbokgung Palace, Myeongdong, Namsan Tower, and K-culture.", "city", "April to June", 9500, 4, "pleasant", 37.5665, 126.9780, 4.8, 4.8, True, True, "Use T-money card for subways and buses.", [
        ("Gyeongbokgung Palace", "heritage", "Grand Joseon dynasty royal palace.", 250, 2.5, False, 4.8, 37.5796, 126.9770, "morning"),
        ("N Seoul Tower (Namsan)", "viewpoint", "Panoramic city skyline observatory.", 1200, 2.0, True, 4.7, 37.5512, 126.9882, "evening"),
    ]),
    _make_dest("Paris", "France", "World", "Eiffel Tower, Louvre Museum, Seine cruises, and Montmartre cafes.", "heritage", "April to October", 13500, 5, "pleasant", 48.8566, 2.3522, 4.5, 4.9, True, True, "Book Louvre & Eiffel Tower timed entries weeks ahead.", [
        ("Eiffel Tower & Champ de Mars", "viewpoint", "Iconic iron lattice landmark and Seine views.", 2500, 2.5, False, 4.9, 48.8584, 2.2945, "evening"),
        ("Louvre Museum", "museum", "World's largest indoor art museum (Mona Lisa).", 2000, 3.5, True, 4.9, 48.8606, 2.3376, "morning"),
    ]),
    _make_dest("London", "United Kingdom", "World", "Big Ben, British Museum, Tower Bridge, and West End theatres.", "city", "May to September", 14500, 5, "cool", 51.5074, -0.1278, 4.7, 4.9, True, True, "British Museum and National Gallery are free entry.", [
        ("British Museum", "museum", "World-famous indoor museum (free admission).", 0, 3.0, True, 4.9, 51.5194, -0.1270, "morning"),
        ("Tower Bridge & Big Ben Walk", "heritage", "Thames riverside landmark walk.", 0, 2.5, False, 4.8, 51.5055, -0.0754, "evening"),
    ]),
    _make_dest("Rome", "Italy", "World", "Colosseum, Vatican Museums, Trevi Fountain, and authentic Italian cuisine.", "heritage", "April to June", 12000, 4, "pleasant", 41.9028, 12.4964, 4.5, 4.9, True, True, "Carry a refillable bottle for Rome's free drinking fountains.", [
        ("Colosseum & Roman Forum", "heritage", "Ancient Roman amphitheatre and ruins.", 1800, 3.0, False, 4.9, 41.8902, 12.4922, "morning"),
        ("Vatican Museums & Trevi Fountain", "museum", "Sistine Chapel and baroque fountain.", 1900, 3.5, True, 4.9, 41.9065, 12.4536, "afternoon"),
    ]),
    _make_dest("Zurich", "Switzerland", "World", "Swiss Alps gateway, Lake Zurich, Old Town, and scenic alpine trains.", "nature", "June to September", 16500, 4, "cold", 47.3769, 8.5417, 4.9, 4.8, True, True, "Swiss Travel Pass covers trains, buses, and lake boats.", [
        ("Lake Zurich & Old Town (Altstadt)", "heritage", "Medieval lanes and alpine lake promenade.", 0, 2.5, False, 4.8, 47.3717, 8.5422, "morning"),
        ("Uetliberg Mountain", "viewpoint", "Panoramic Alps and city overlook.", 900, 2.0, False, 4.8, 47.3495, 8.4920, "evening"),
    ]),
    _make_dest("Istanbul", "Turkey", "World", "Hagia Sophia, Blue Mosque, Grand Bazaar, and Bosphorus Strait.", "heritage", "April to May", 7800, 4, "pleasant", 41.0082, 28.9784, 4.5, 4.8, True, True, "Use Istanbulkart for trams and Bosphorus ferries.", [
        ("Hagia Sophia & Blue Mosque", "heritage", "Byzantine & Ottoman architectural icons.", 0, 2.5, True, 4.9, 41.0086, 28.9802, "morning"),
        ("Bosphorus Ferry & Grand Bazaar", "market", "Two-continent strait cruise and covered market.", 500, 3.0, True, 4.8, 41.0107, 28.9681, "afternoon"),
    ]),
    _make_dest("New York", "United States", "World", "Times Square, Central Park, Statue of Liberty, and Broadway.", "city", "April to June", 16500, 5, "pleasant", 40.7128, -74.0060, 4.5, 4.9, True, True, "Use OMNY contactless tap on the NYC Subway.", [
        ("Central Park & Times Square", "city", "843-acre urban park and neon crossroads.", 0, 3.0, False, 4.8, 40.7829, -73.9654, "morning"),
        ("Statue of Liberty Ferry", "heritage", "Harbour ferry to Liberty Island.", 2000, 3.5, False, 4.8, 40.6892, -74.0445, "afternoon"),
    ]),
    _make_dest("Sydney", "Australia", "World", "Sydney Opera House, Harbour Bridge, and Bondi Beach.", "city", "September to November", 13500, 5, "pleasant", -33.8688, 151.2093, 4.8, 4.8, True, True, "Bondi-to-Coogee coastal walk is free and scenic.", [
        ("Sydney Opera House & Harbour", "heritage", "Iconic sail-shaped harbour landmark.", 0, 2.0, False, 4.9, -33.8568, 151.2153, "morning"),
        ("Bondi Beach Coastal Walk", "beach", "Golden surf beach and cliffside trail.", 0, 2.5, False, 4.8, -33.8915, 151.2767, "evening"),
    ]),
    _make_dest("Cairo", "Egypt", "World", "Pyramids of Giza, Great Sphinx, Egyptian Museum, and Nile cruises.", "heritage", "October to April", 5800, 4, "warm", 30.0444, 31.2357, 4.3, 4.8, True, True, "Visit Giza Pyramids early morning.", [
        ("Pyramids of Giza & Sphinx", "heritage", "Last surviving Ancient Wonder of the World.", 1200, 3.5, False, 4.9, 29.9792, 31.1342, "morning"),
        ("Egyptian Museum", "museum", "Indoor Tutankhamun and pharaonic treasures.", 900, 2.5, True, 4.7, 30.0478, 31.2336, "afternoon"),
    ]),
]


def seed_database(db: Session) -> None:
    """Populate/upsert destinations, famous attractions, hotels, transport, reviews, and demo accounts."""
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

    existing_by_name = {d.name: d for d in db.query(Destination).all()}

    for d in DESTINATIONS_DATA:
        if d["name"] in existing_by_name:
            dest = existing_by_name[d["name"]]
            dest.avg_daily_cost_inr = d["avg_daily_cost_inr"]
            dest.local_safety_notes = d["local_safety_notes"]
            # Refresh generic fallback attractions with specific famous tourist spots
            existing_attrs = db.query(Attraction).filter(Attraction.destination_id == dest.id).all()
            if any("Landmark Square" in a.name or "Heritage & City Walk" in a.name for a in existing_attrs):
                db.query(Attraction).filter(Attraction.destination_id == dest.id).delete()
                db.flush()
                for attr in d["attractions"]:
                    db.add(Attraction(
                        destination_id=dest.id, name=attr[0], category=attr[1], description=attr[2],
                        entry_fee_inr=attr[3], avg_visit_hours=attr[4], is_indoor=attr[5],
                        rating=attr[6], latitude=attr[7], longitude=attr[8], best_time_of_day=attr[9],
                    ))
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
                destination_id=dest.id, name=attr[0], category=attr[1], description=attr[2],
                entry_fee_inr=attr[3], avg_visit_hours=attr[4], is_indoor=attr[5],
                rating=attr[6], latitude=attr[7], longitude=attr[8], best_time_of_day=attr[9],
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
        dist_blr = max(dist_blr, 55.0)
        is_world = d["region"] == "World"

        if not is_world and dist_blr <= 3000:
            db.add(TransportOption(
                origin_city="Bengaluru",
                destination_name=d["name"],
                mode="bus",
                operator_name="KSRTC / Intercity Express",
                distance_km=dist_blr,
                duration_hours=round(dist_blr / 48.0, 1),
                estimated_cost_inr=round(max(80.0, dist_blr * 1.6), -1),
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
                estimated_cost_inr=round(max(60.0, dist_blr * 1.1), -1),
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
            duration_hours=round(max(1.0, dist_blr / 720.0 + (2.0 if is_world else 1.0)), 1),
            estimated_cost_inr=round(max(2400.0, dist_blr * (6.2 if is_world else 3.8)), -2),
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
            Expense(trip_id=sample_trip.id, user_id=demo_user.id, title="KSRTC Volvo Bus Ticket", category="transportation", amount_inr=650.0, notes="Bengaluru to Madikeri"),
            Expense(trip_id=sample_trip.id, user_id=demo_user.id, title="Coffee Estate Homestay (2 nights)", category="accommodation", amount_inr=2200.0, notes="Includes breakfast"),
            Expense(trip_id=sample_trip.id, user_id=demo_user.id, title="Kodava Vegetarian Thali", category="food", amount_inr=380.0, notes="Lunch near Abbey Falls"),
        ])

        db.add(Notification(
            user_id=demo_user.id,
            alert_type="itinerary",
            title="Upcoming Trip: Coorg in 7 Days",
            message="Your 3-day Coorg itinerary is ready. Check live weather and pack a light rain jacket.",
            severity="info",
        ))

    db.commit()
