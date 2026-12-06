"""Collaborative Group Trip Planning, Destination Voting & Expense Splitting router."""
import json
import secrets
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import GroupMember, GroupTrip, User
from ..schemas import GroupContributionRequest, GroupTripCreateRequest, GroupVoteRequest
from ..security import get_current_user

router = APIRouter(prefix="/api/groups", tags=["Collaborative Group Trips"])


@router.post("")
def create_group_trip(
    payload: GroupTripCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    invite_code = secrets.token_hex(4).upper()
    proposals = [{"name": d, "votes": 0} for d in payload.proposed_destinations]
    gt = GroupTrip(
        trip_id=payload.trip_id,
        created_by_user_id=current_user.id,
        name=payload.name,
        invite_code=invite_code,
        proposed_destinations=json.dumps(proposals),
        shared_budget_inr=payload.shared_budget_inr,
    )
    db.add(gt)
    db.flush()
    db.add(GroupMember(group_trip_id=gt.id, user_id=current_user.id, role="organizer", responsibility="Trip Coordinator"))
    db.commit()
    db.refresh(gt)
    return {"id": gt.id, "name": gt.name, "invite_code": gt.invite_code, "proposed_destinations": proposals}


@router.get("")
def list_my_groups(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    memberships = db.query(GroupMember).filter(GroupMember.user_id == current_user.id).all()
    group_ids = [m.group_trip_id for m in memberships]
    groups = db.query(GroupTrip).filter(GroupTrip.id.in_(group_ids)).all() if group_ids else []

    out = []
    for g in groups:
        members = db.query(GroupMember).filter(GroupMember.group_trip_id == g.id).all()
        total_contributed = sum(m.contribution_inr for m in members)
        per_person_share = round(g.shared_budget_inr / max(1, len(members)), 2)
        out.append({
            "id": g.id,
            "name": g.name,
            "invite_code": g.invite_code,
            "shared_budget_inr": g.shared_budget_inr,
            "total_contributed_inr": round(total_contributed, 2),
            "per_person_share_inr": per_person_share,
            "proposed_destinations": json.loads(g.proposed_destinations),
            "members": [
                {
                    "user_id": m.user_id,
                    "role": m.role,
                    "responsibility": m.responsibility,
                    "voted_destination": m.voted_destination,
                    "contribution_inr": m.contribution_inr,
                    "balance_due_inr": round(per_person_share - m.contribution_inr, 2),
                }
                for m in members
            ],
        })
    return {"groups": out}


@router.post("/join/{invite_code}")
def join_group_by_code(invite_code: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    gt = db.query(GroupTrip).filter(GroupTrip.invite_code == invite_code.upper()).first()
    if not gt:
        raise HTTPException(status_code=404, detail="Invalid invite code")
    exists = db.query(GroupMember).filter(GroupMember.group_trip_id == gt.id, GroupMember.user_id == current_user.id).first()
    if not exists:
        db.add(GroupMember(group_trip_id=gt.id, user_id=current_user.id, role="member"))
        db.commit()
    return {"message": f"Joined group '{gt.name}'", "group_id": gt.id}


@router.post("/{group_id}/vote")
def vote_destination(
    group_id: int,
    payload: GroupVoteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    member = db.query(GroupMember).filter(GroupMember.group_trip_id == group_id, GroupMember.user_id == current_user.id).first()
    if not member:
        raise HTTPException(status_code=403, detail="You are not a member of this group trip")

    gt = db.query(GroupTrip).filter(GroupTrip.id == group_id).first()
    proposals = json.loads(gt.proposed_destinations)
    found = False
    for p in proposals:
        if p["name"].lower() == payload.destination_name.lower():
            p["votes"] += 1
            found = True
            break
    if not found:
        proposals.append({"name": payload.destination_name, "votes": 1})

    member.voted_destination = payload.destination_name
    gt.proposed_destinations = json.dumps(proposals)
    db.commit()
    return {"proposed_destinations": proposals}


@router.post("/{group_id}/contribute")
def add_group_contribution(
    group_id: int,
    payload: GroupContributionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    member = db.query(GroupMember).filter(GroupMember.group_trip_id == group_id, GroupMember.user_id == current_user.id).first()
    if not member:
        raise HTTPException(status_code=403, detail="Not a group member")
    member.contribution_inr += payload.amount_inr
    if payload.responsibility:
        member.responsibility = payload.responsibility
    db.commit()
    return {"message": "Contribution recorded", "total_contribution_inr": member.contribution_inr}
