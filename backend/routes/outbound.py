"""
Outbound call routes.
POST /call/outbound — single call, CSV bulk, scheduled
"""

import asyncio
import csv
import io
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional

from models.database import get_db, OutboundQueue
from services.vapi_service import create_outbound_call

router = APIRouter()


class OutboundCallRequest(BaseModel):
    phone_number: str
    notes: Optional[str] = None
    scheduled_at: Optional[str] = None  # ISO datetime string


class BulkCallResponse(BaseModel):
    total: int
    queued: int
    errors: list


@router.post("/call/outbound")
async def make_outbound_call(
    req: OutboundCallRequest,
    db: Session = Depends(get_db),
):
    """Initiate a single outbound call via Vapi."""
    # Save to outbound queue
    entry = OutboundQueue(
        phone_number=req.phone_number,
        notes=req.notes,
        status="calling" if not req.scheduled_at else "scheduled",
        scheduled_at=datetime.fromisoformat(req.scheduled_at) if req.scheduled_at else None,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)

    try:
        result = await create_outbound_call(
            phone_number=req.phone_number,
            scheduled_at=req.scheduled_at,
        )
        entry.status = "calling" if not req.scheduled_at else "scheduled"
        db.commit()

        return {
            "status": "success",
            "queue_id": entry.id,
            "vapi_call_id": result.get("id"),
            "message": f"Call {'scheduled' if req.scheduled_at else 'initiated'} to {req.phone_number}",
        }
    except Exception as e:
        entry.status = "failed"
        entry.outcome = str(e)[:200]
        db.commit()
        raise HTTPException(status_code=500, detail=f"Failed to initiate call: {str(e)}")


@router.post("/call/outbound/bulk")
async def bulk_outbound_calls(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Upload a CSV of phone numbers for bulk outbound calling."""
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a CSV file")

    content = await file.read()
    text = content.decode("utf-8")
    reader = csv.DictReader(io.StringIO(text))

    results = {"total": 0, "queued": 0, "errors": []}

    for row in reader:
        results["total"] += 1
        phone = row.get("phone_number", row.get("phone", row.get("number", ""))).strip()
        notes = row.get("notes", row.get("note", "")).strip()

        if not phone:
            results["errors"].append(f"Row {results['total']}: missing phone number")
            continue

        entry = OutboundQueue(
            phone_number=phone,
            notes=notes,
            status="pending",
        )
        db.add(entry)
        results["queued"] += 1

    db.commit()
    return results


@router.post("/call/outbound/call-all")
async def call_all_pending(db: Session = Depends(get_db)):
    """Call all pending numbers in the outbound queue."""
    pending = db.query(OutboundQueue).filter(OutboundQueue.status == "pending").all()

    if not pending:
        return {"status": "no_pending", "message": "No pending calls in queue"}

    called = 0
    errors = []

    for entry in pending:
        try:
            result = await create_outbound_call(phone_number=entry.phone_number)
            entry.status = "calling"
            entry.called_at = datetime.now(timezone.utc)
            db.commit()
            called += 1
            await asyncio.sleep(2)  # 2 second delay between calls
        except Exception as e:
            entry.status = "failed"
            entry.outcome = str(e)[:200]
            db.commit()
            errors.append({"number": entry.phone_number, "error": str(e)})

    return {"called": called, "errors": errors}


@router.get("/call/outbound/queue")
def get_outbound_queue(db: Session = Depends(get_db)):
    """Get all outbound queue entries."""
    entries = db.query(OutboundQueue).order_by(OutboundQueue.id.desc()).all()
    return [
        {
            "id": e.id,
            "phone_number": e.phone_number,
            "notes": e.notes,
            "status": e.status,
            "scheduled_at": e.scheduled_at.isoformat() if e.scheduled_at else None,
            "called_at": e.called_at.isoformat() if e.called_at else None,
            "outcome": e.outcome,
        }
        for e in entries
    ]
