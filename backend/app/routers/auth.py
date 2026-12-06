"""Authentication, user profile, and travel preferences router."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User, UserPreference
from ..schemas import PreferenceUpdateRequest, TokenResponse, UserLoginRequest, UserRegisterRequest
from ..security import create_access_token, get_current_user, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def _serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "home_city": user.home_city,
        "preferred_language": user.preferred_language,
    }


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email.lower()).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        role="user",
        home_city=payload.home_city,
        preferred_language=payload.preferred_language,
    )
    db.add(user)
    db.flush()
    db.add(UserPreference(user_id=user.id))
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email, user.role)
    return TokenResponse(access_token=token, user=_serialize_user(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = create_access_token(user.id, user.email, user.role)
    return TokenResponse(access_token=token, user=_serialize_user(user))


@router.get("/me")
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    pref = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    return {
        "user": _serialize_user(current_user),
        "preferences": {
            "preferred_climate": pref.preferred_climate if pref else "pleasant",
            "travel_style": pref.travel_style if pref else "nature",
            "budget_tier": pref.budget_tier if pref else "moderate",
            "transport_preference": pref.transport_preference if pref else "train",
            "accommodation_preference": pref.accommodation_preference if pref else "hotel",
            "food_preference": pref.food_preference if pref else "vegetarian",
            "accessibility_needs": pref.accessibility_needs if pref else None,
        },
    }


@router.put("/preferences")
def update_preferences(
    payload: PreferenceUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pref = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not pref:
        pref = UserPreference(user_id=current_user.id)
        db.add(pref)

    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(pref, field, val)
    db.commit()
    db.refresh(pref)
    return {"message": "Preferences updated", "preferences": payload.model_dump(exclude_unset=True)}
