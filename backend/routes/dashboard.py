"""
Dashboard API routes.
Stats, recent calls, active calls, leads.
"""

import json
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from models.database import get_db, Call, Lead, Callback

router = APIRouter()


@router.get("/dashboard/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Aggregate statistics for the dashboard home."""
    total_calls = db.query(func.count(Call.id)).scalar() or 0
    active_calls = db.query(func.count(Call.id)).filter(Call.status == "active").scalar() or 0
    total_leads = db.query(func.count(Lead.id)).scalar() or 0
    pending_callbacks = (
        db.query(func.count(Callback.id))
        .filter(Callback.status == "pending")
        .scalar() or 0
    )
    completed_calls = (
        db.query(func.count(Call.id))
        .filter(Call.status == "completed")
        .scalar() or 0
    )
    inbound_calls = (
        db.query(func.count(Call.id))
        .filter(Call.direction == "inbound")
        .scalar() or 0
    )
    outbound_calls = (
        db.query(func.count(Call.id))
        .filter(Call.direction == "outbound")
        .scalar() or 0
    )
    avg_duration = (
        db.query(func.avg(Call.duration_seconds))
        .filter(Call.duration_seconds.isnot(None))
        .scalar() or 0
    )

    return {
        "total_calls": total_calls,
        "active_calls": active_calls,
        "total_leads": total_leads,
        "pending_callbacks": pending_callbacks,
        "completed_calls": completed_calls,
        "inbound_calls": inbound_calls,
        "outbound_calls": outbound_calls,
        "avg_duration_seconds": round(avg_duration, 1),
    }


@router.get("/dashboard/calls")
def get_recent_calls(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    direction: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Get recent calls with optional filters."""
    query = db.query(Call)

    if direction:
        query = query.filter(Call.direction == direction)
    if status:
        query = query.filter(Call.status == status)

    total = query.count()
    calls = query.order_by(Call.created_at.desc()).offset(offset).limit(limit).all()

    return {
        "total": total,
        "calls": [
            {
                "id": c.id,
                "vapi_call_id": c.vapi_call_id,
                "direction": c.direction,
                "caller_number": c.caller_number,
                "status": c.status,
                "duration_seconds": c.duration_seconds,
                "outcome": c.outcome,
                "created_at": c.created_at.isoformat() if c.created_at else None,
                "has_transcript": bool(c.transcript_json),
            }
            for c in calls
        ],
    }


@router.get("/dashboard/calls/{call_id}")
def get_call_detail(call_id: int, db: Session = Depends(get_db)):
    """Get full call details including transcript."""
    call = db.query(Call).filter(Call.id == call_id).first()
    if not call:
        return {"error": "Call not found"}

    transcript = None
    if call.transcript_json:
        try:
            transcript = json.loads(call.transcript_json)
        except json.JSONDecodeError:
            transcript = call.transcript_json

    return {
        "id": call.id,
        "vapi_call_id": call.vapi_call_id,
        "direction": call.direction,
        "caller_number": call.caller_number,
        "status": call.status,
        "duration_seconds": call.duration_seconds,
        "transcript": transcript,
        "outcome": call.outcome,
        "created_at": call.created_at.isoformat() if call.created_at else None,
    }


@router.get("/dashboard/active")
def get_active_calls(db: Session = Depends(get_db)):
    """Get currently active calls."""
    from routes.vapi_webhook import active_calls

    calls = db.query(Call).filter(Call.status == "active").all()
    result = []
    for c in calls:
        call_state = active_calls.get(c.vapi_call_id, {})
        result.append({
            "id": c.id,
            "vapi_call_id": c.vapi_call_id,
            "direction": c.direction,
            "caller_number": c.caller_number,
            "created_at": c.created_at.isoformat() if c.created_at else None,
            "conversation_history": call_state.get("conversation_history", []),
        })

    return result


@router.get("/dashboard/leads")
def get_leads(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get captured leads."""
    leads = db.query(Lead).order_by(Lead.created_at.desc()).limit(limit).all()
    return [
        {
            "id": l.id,
            "call_id": l.call_id,
            "name": l.name,
            "company": l.company,
            "email": l.email,
            "requirement": l.requirement,
            "created_at": l.created_at.isoformat() if l.created_at else None,
        }
        for l in leads
    ]
