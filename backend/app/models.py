"""Relational database models (20 tables) for TravelMate AI."""
from datetime import datetime, date
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(150), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(30), nullable=False, default="user")  # user | admin
    preferred_language = Column(String(10), nullable=False, default="en")
    home_city = Column(String(100), nullable=True, default="Bengaluru")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    preferences = relationship("UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    trips = relationship("Trip", back_populates="user", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    preferred_climate = Column(String(50), default="pleasant")
    travel_style = Column(String(50), default="nature")  # nature, adventure, heritage, beach, spiritual, city
    budget_tier = Column(String(30), default="moderate")  # budget, moderate, luxury
    transport_preference = Column(String(30), default="train")  # bus, train, flight, car
    accommodation_preference = Column(String(30), default="hotel")  # hostel, homestay, hotel, resort
    food_preference = Column(String(50), default="vegetarian")
    accessibility_needs = Column(String(255), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="preferences")


class Destination(Base):
    __tablename__ = "destinations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False, index=True)
    state_or_country = Column(String(120), nullable=False)
    region = Column(String(80), nullable=False, index=True)
    description = Column(Text, nullable=False)
    category = Column(String(50), nullable=False, index=True)  # nature, hill_station, beach, heritage, adventure, city
    best_season = Column(String(60), nullable=False)
    avg_daily_cost_inr = Column(Float, nullable=False)
    safety_score = Column(Float, nullable=False, default=4.5)
    popularity_score = Column(Float, nullable=False, default=4.3)
    ideal_days = Column(Integer, nullable=False, default=3)
    climate = Column(String(50), nullable=False, default="pleasant")
    family_friendly = Column(Boolean, nullable=False, default=True)
    solo_friendly = Column(Boolean, nullable=False, default=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    emergency_police = Column(String(30), default="112")
    emergency_ambulance = Column(String(30), default="108")
    local_safety_notes = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)

    attractions = relationship("Attraction", back_populates="destination", cascade="all, delete-orphan")
    accommodations = relationship("Accommodation", back_populates="destination", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="destination", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("avg_daily_cost_inr > 0", name="ck_dest_positive_cost"),
        CheckConstraint("safety_score >= 0 AND safety_score <= 5", name="ck_dest_safety_range"),
    )


class Attraction(Base):
    __tablename__ = "attractions"

    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    category = Column(String(60), nullable=False)  # viewpoint, waterfall, temple, museum, trek, market, indoor
    description = Column(Text, nullable=False)
    entry_fee_inr = Column(Float, nullable=False, default=0.0)
    avg_visit_hours = Column(Float, nullable=False, default=2.0)
    is_indoor = Column(Boolean, nullable=False, default=False)
    rating = Column(Float, nullable=False, default=4.4)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    best_time_of_day = Column(String(30), default="morning")

    destination = relationship("Destination", back_populates="attractions")


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(200), nullable=False)
    origin_city = Column(String(120), nullable=False)
    destination_name = Column(String(120), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    num_travelers = Column(Integer, nullable=False, default=1)
    total_budget_inr = Column(Float, nullable=False)
    estimated_cost_inr = Column(Float, nullable=False, default=0.0)
    travel_style = Column(String(50), default="nature")
    transport_mode = Column(String(30), default="train")
    accommodation_type = Column(String(30), default="hotel")
    food_preference = Column(String(50), default="vegetarian")
    status = Column(String(30), nullable=False, default="planned")  # planned, ongoing, completed, cancelled
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="trips")
    itineraries = relationship("Itinerary", back_populates="trip", cascade="all, delete-orphan")
    expenses = relationship("Expense", back_populates="trip", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="trip", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("num_travelers >= 1", name="ck_trip_travelers_positive"),
        CheckConstraint("total_budget_inr > 0", name="ck_trip_budget_positive"),
    )


class Itinerary(Base):
    __tablename__ = "itineraries"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    day_number = Column(Integer, nullable=False)
    plan_date = Column(Date, nullable=True)
    theme = Column(String(200), nullable=False)
    estimated_day_cost_inr = Column(Float, nullable=False, default=0.0)
    weather_summary = Column(String(200), nullable=True)

    trip = relationship("Trip", back_populates="itineraries")
    activities = relationship("Activity", back_populates="itinerary", cascade="all, delete-orphan")


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    itinerary_id = Column(Integer, ForeignKey("itineraries.id", ondelete="CASCADE"), nullable=False, index=True)
    time_slot = Column(String(40), nullable=False)  # e.g., "09:00 - 11:00"
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(60), nullable=False, default="sightseeing")
    estimated_cost_inr = Column(Float, nullable=False, default=0.0)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    is_indoor = Column(Boolean, nullable=False, default=False)
    sequence_order = Column(Integer, nullable=False, default=1)

    itinerary = relationship("Itinerary", back_populates="activities")


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    category = Column(String(50), nullable=False)  # transportation, accommodation, food, activities, shopping, local_transport, emergency
    amount_inr = Column(Float, nullable=False)
    expense_date = Column(Date, default=date.today, nullable=False)
    notes = Column(Text, nullable=True)
    is_anomaly = Column(Boolean, nullable=False, default=False)
    anomaly_reason = Column(String(255), nullable=True)
    paid_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    trip = relationship("Trip", back_populates="expenses")

    __table_args__ = (CheckConstraint("amount_inr >= 0", name="ck_expense_non_negative"),)


class Accommodation(Base):
    __tablename__ = "accommodations"

    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(180), nullable=False)
    accommodation_type = Column(String(40), nullable=False)  # hostel, homestay, hotel, resort
    price_per_night_inr = Column(Float, nullable=False)
    rating = Column(Float, nullable=False, default=4.2)
    distance_to_center_km = Column(Float, nullable=False, default=2.0)
    facilities = Column(String(400), nullable=False)  # comma-separated: WiFi,Breakfast,Parking,Pool
    sentiment_score = Column(Float, nullable=False, default=0.8)
    data_source = Column(String(40), nullable=False, default="sample_dataset")
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    destination = relationship("Destination", back_populates="accommodations")


class TransportOption(Base):
    __tablename__ = "transport_options"

    id = Column(Integer, primary_key=True, index=True)
    origin_city = Column(String(120), nullable=False, index=True)
    destination_name = Column(String(120), nullable=False, index=True)
    mode = Column(String(30), nullable=False)  # bus, train, flight, car
    operator_name = Column(String(120), nullable=False)
    distance_km = Column(Float, nullable=False)
    duration_hours = Column(Float, nullable=False)
    estimated_cost_inr = Column(Float, nullable=False)
    convenience_score = Column(Float, nullable=False, default=4.0)
    departure_window = Column(String(60), default="Morning / Evening")
    data_source = Column(String(40), nullable=False, default="sample_dataset")


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    author_name = Column(String(120), nullable=False, default="Verified Traveller")
    rating = Column(Float, nullable=False)
    comment = Column(Text, nullable=False)
    sentiment_label = Column(String(20), nullable=False, default="positive")  # positive, neutral, negative
    sentiment_confidence = Column(Float, nullable=False, default=0.85)
    is_approved = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    destination = relationship("Destination", back_populates="reviews")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="SET NULL"), nullable=True)
    filename = Column(String(255), nullable=False)
    doc_type = Column(String(40), nullable=False)  # pdf, docx, txt
    category = Column(String(50), nullable=False, default="travel_guide")  # travel_guide, ticket, hotel_booking, policy, checklist
    encrypted_content = Column(LargeBinary, nullable=True)
    extracted_summary = Column(Text, nullable=True)
    expiry_date = Column(Date, nullable=True)
    chunk_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="documents")
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    metadata_json = Column(Text, nullable=True)

    document = relationship("Document", back_populates="chunks")


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    session_id = Column(String(80), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # user | assistant | agent
    message = Column(Text, nullable=False)
    language = Column(String(10), nullable=False, default="en")
    tools_used = Column(String(400), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False)
    algorithm = Column(String(60), nullable=False)  # knn, cosine_similarity, kmeans, hybrid
    match_score = Column(Float, nullable=False)
    reason = Column(String(300), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class GroupTrip(Base):
    __tablename__ = "group_trips"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=True)
    created_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(180), nullable=False)
    invite_code = Column(String(20), unique=True, nullable=False, index=True)
    proposed_destinations = Column(Text, nullable=False, default="[]")  # JSON list of {name, votes}
    shared_budget_inr = Column(Float, nullable=False, default=15000.0)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    members = relationship("GroupMember", back_populates="group_trip", cascade="all, delete-orphan")


class GroupMember(Base):
    __tablename__ = "group_members"

    id = Column(Integer, primary_key=True, index=True)
    group_trip_id = Column(Integer, ForeignKey("group_trips.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(40), nullable=False, default="member")  # organizer | member
    responsibility = Column(String(120), nullable=True)  # e.g. "Transport & Stays"
    voted_destination = Column(String(120), nullable=True)
    contribution_inr = Column(Float, nullable=False, default=0.0)

    group_trip = relationship("GroupTrip", back_populates="members")

    __table_args__ = (UniqueConstraint("group_trip_id", "user_id", name="uq_group_member"),)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    alert_type = Column(String(50), nullable=False)  # weather, budget, itinerary, document_expiry, group
    title = Column(String(180), nullable=False)
    message = Column(Text, nullable=False)
    severity = Column(String(20), nullable=False, default="info")  # info, warning, critical
    is_read = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="notifications")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    booking_type = Column(String(40), nullable=False)  # hotel | transport | activity
    provider_name = Column(String(150), nullable=False)
    reference_code = Column(String(80), nullable=False)
    amount_inr = Column(Float, nullable=False, default=0.0)
    status = Column(String(30), nullable=False, default="confirmed")
    booking_date = Column(Date, default=date.today, nullable=False)

    trip = relationship("Trip", back_populates="bookings")


class SavedPlace(Base):
    __tablename__ = "saved_places"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False)
    notes = Column(String(300), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("user_id", "destination_id", name="uq_user_saved_dest"),
        Index("ix_saved_user_dest", "user_id", "destination_id"),
    )
