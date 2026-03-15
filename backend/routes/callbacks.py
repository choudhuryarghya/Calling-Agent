"""
Callback queue routes.
GET /callbacks — pending callbacks
POST /callbacks/{id}/trigger — trigger Vapi outbound for callback
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from models.database import get_db, Callback
from services.vapi_service import create_outbound_call

router = APIRouter()


@router.get("/callbacks")
def get_callbacks(db: Session = Depends(get_db)):
    """Get all callbacks, ordered by most recent."""
    callbacks = db.query(Callback).order_by(Callback.created_at.desc()).all()
    return [
        {
            "id": cb.id,
            "caller_number": cb.caller_number,
            "missed_at": cb.missed_at.isoformat() if cb.missed_at else None,
            "callback_time": cb.callback_time,
            "status": cb.status,
            "created_at": cb.created_at.isoformat() if cb.created_at else None,
        }
        for cb in callbacks
    ]


@router.post("/callbacks/{callback_id}/trigger")
async def trigger_callback(callback_id: int, db: Session = Depends(get_db)):
    """Trigger an outbound call for a pending callback."""
    callback = db.query(Callback).filter(Callback.id == callback_id).first()
    if not callback:
        raise HTTPException(status_code=404, detail="Callback not found")

    if callback.status == "resolved":
        raise HTTPException(status_code=400, detail="Callback already resolved")

    try:
        result = await create_outbound_call(
            phone_number=callback.caller_number,
            first_message=(
                "Hi, this is Nova from Frostrek LLP. "
                "You tried reaching us earlier — sorry we missed you! "
                "How can I help you today?"
            ),
        )

        callback.status = "calling"
        db.commit()

        return {
            "status": "success",
            "vapi_call_id": result.get("id"),
            "message": f"Calling back {callback.caller_number}",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to trigger callback: {str(e)}")
