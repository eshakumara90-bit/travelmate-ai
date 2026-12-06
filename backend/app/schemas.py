"""Pydantic v2 request and response schemas."""
from datetime import date, datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


# --- Auth & User ---
class UserRegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=150)
    password: str = Field(..., min_length=6, max_length=128)
    home_city: str = Field(default="Bengaluru", max_length=100)
    preferred_language: str = Field(default="en", pattern="^(en|kn|hi|ta|te)$")


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


class PreferenceUpdateRequest(BaseModel):
    preferred_climate: Optional[str] = None
    travel_style: Optional[str] = None
    budget_tier: Optional[str] = None
    transport_preference: Optional[str] = None
    accommodation_preference: Optional[str] = None
    food_preference: Optional[str] = None
    accessibility_needs: Optional[str] = None


# --- Destinations & Recommendations ---
class DestinationRecommendationRequest(BaseModel):
    budget_inr: float = Field(default=10000.0, gt=0)
    days: int = Field(default=3, ge=1, le=30)
    preferred_category: str = Field(default="nature")
    preferred_climate: str = Field(default="pleasant")
    travel_party: str = Field(default="solo")  # solo | family | group
    algorithm: str = Field(default="hybrid")  # knn | cosine | kmeans | hybrid
    top_k: int = Field(default=5, ge=1, le=15)


class DestinationCreateRequest(BaseModel):
    name: str
    state_or_country: str
    region: str
    description: str
    category: str
    best_season: str
    avg_daily_cost_inr: float = Field(..., gt=0)
    ideal_days: int = Field(default=3, ge=1)
    climate: str = "pleasant"
    latitude: float
    longitude: float


# --- Trips & Itineraries ---
class TripPlanRequest(BaseModel):
    origin_city: str = Field(..., min_length=2)
    destination_name: str = Field(..., min_length=2)
    start_date: date
    end_date: date
    num_travelers: int = Field(default=1, ge=1, le=20)
    total_budget_inr: float = Field(..., gt=0)
    travel_style: str = Field(default="nature")
    transport_mode: str = Field(default="train")
    accommodation_type: str = Field(default="hotel")
    food_preference: str = Field(default="vegetarian")
    save_to_db: bool = True


class TripRegenerateRequest(BaseModel):
    new_budget_inr: Optional[float] = Field(default=None, gt=0)
    new_start_date: Optional[date] = None
    new_end_date: Optional[date] = None


# --- Budget & Expenses ---
class BudgetPredictRequest(BaseModel):
    destination_name: str
    days: int = Field(..., ge=1, le=30)
    num_travelers: int = Field(default=1, ge=1, le=20)
    transport_mode: str = Field(default="train")
    accommodation_type: str = Field(default="hotel")
    travel_style: str = Field(default="nature")
    distance_km: Optional[float] = Field(default=None, ge=0)


class ExpenseCreateRequest(BaseModel):
    trip_id: int
    title: str = Field(..., min_length=2, max_length=200)
    amount_inr: float = Field(..., ge=0)
    category: Optional[str] = None  # Auto-classified by ML if omitted
    expense_date: Optional[date] = None
    notes: Optional[str] = None


# --- RAG & AI Agent & Chat ---
class RagQueryRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=1000)
    document_ids: Optional[List[int]] = None
    top_k: int = Field(default=4, ge=1, le=10)


class RagCompareRequest(BaseModel):
    document_ids: List[int] = Field(..., min_length=2)
    aspect: str = Field(default="costs, policies, schedules, and key recommendations")


class AgentPlanRequest(BaseModel):
    prompt: str = Field(..., min_length=3, max_length=1500)
    language: str = Field(default="en")
    approve_and_save: bool = False


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1500)
    session_id: str = Field(default="default")
    language: str = Field(default="en")


# --- Reviews ---
class ReviewCreateRequest(BaseModel):
    destination_id: int
    rating: float = Field(..., ge=1.0, le=5.0)
    comment: str = Field(..., min_length=3, max_length=1000)


# --- Group Collaboration ---
class GroupTripCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=180)
    shared_budget_inr: float = Field(..., gt=0)
    proposed_destinations: List[str] = Field(default_factory=list)
    trip_id: Optional[int] = None


class GroupVoteRequest(BaseModel):
    destination_name: str


class GroupContributionRequest(BaseModel):
    amount_inr: float = Field(..., ge=0)
    responsibility: Optional[str] = None
