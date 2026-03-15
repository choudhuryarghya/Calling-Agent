"""
Vapi webhook handler.
POST /webhook/vapi — handles assistant-request, call-started, transcript, call-ended
"""

import json
from datetime import datetime, timezone

from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session

from models.database import get_db, Call, Lead, Callback
from graph.agent_graph import run_graph, clear_memory
from config import VAPI_ASSISTANT_ID

router = APIRouter()

# Track active calls in memory for quick lookup
active_calls: dict = {}


@router.post("/webhook/vapi")
async def vapi_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Main Vapi webhook endpoint.
    Handles all event types from Vapi.
    """
    body = await request.json()
    message = body.get("message", body)
    event_type = message.get("type", "")

    if event_type == "assistant-request":
        return handle_assistant_request(message, db)
    elif event_type == "call-started" or event_type == "call.started":
        return handle_call_started(message, db)
    elif event_type == "transcript":
        return await handle_transcript(message, db)
    elif event_type == "call-ended" or event_type == "call.ended":
        return handle_call_ended(message, db)
    elif event_type == "end-of-call-report":
        return handle_end_of_call_report(message, db)
    else:
        return {"status": "ok", "message": f"Unhandled event type: {event_type}"}


def handle_assistant_request(message: dict, db: Session) -> dict:
    """
    Vapi asks which assistant to use for an inbound call.
    If another call is active, queue a callback; otherwise route to Nova.
    """
    call_info = message.get("call", {})
    caller_number = call_info.get("customer", {}).get("number", "unknown")

    # Check if there's an active call
    active_count = db.query(Call).filter(Call.status == "active").count()

    if active_count > 0:
        # Busy — add to callback queue
        callback = Callback(
            caller_number=caller_number,
            missed_at=datetime.now(timezone.utc),
            status="pending",
        )
        db.add(callback)
        db.commit()

        return {
            "assistantId": VAPI_ASSISTANT_ID,
            "assistantOverrides": {
                "firstMessage": (
                    "Hi! Thanks for calling Frostrek LLP. "
                    "We're currently helping another caller. "
                    "Nova will call you back shortly. Have a great day!"
                ),
            },
        }

    return {"assistantId": VAPI_ASSISTANT_ID}


def handle_call_started(message: dict, db: Session) -> dict:
    """Save a new call record when a call starts."""
    call_data = message.get("call", {})
    call_id = call_data.get("id", "")
    direction = call_data.get("type", "inbound")  # inbound or outbound
    caller_number = call_data.get("customer", {}).get("number", "unknown")

    # Normalize direction
    if direction not in ("inbound", "outbound"):
        direction = "inbound"

    call = Call(
        vapi_call_id=call_id,
        direction=direction,
        caller_number=caller_number,
        status="active",
    )
    db.add(call)
    db.commit()

    active_calls[call_id] = {
        "conversation_history": [],
        "lead_info": {},
    }

    return {"status": "ok"}


async def handle_transcript(message: dict, db: Session) -> dict:
    """
    Process a transcript event from Vapi.
    Run LangGraph to generate Nova's response.
    """
    call_data = message.get("call", {})
    call_id = call_data.get("id", "")
    transcript_text = message.get("transcript", "")
    role = message.get("role", "user")

    # Only process user messages
    if role != "user" and role != "customer":
        return {"status": "ok"}

    # Get or initialize call state
    call_state = active_calls.get(call_id, {
        "conversation_history": [],
        "lead_info": {},
    })

    conversation_history = call_state.get("conversation_history", [])

    # Build state for LangGraph
    state_input = {
        "call_id": call_id,
        "direction": call_data.get("type", "inbound"),
        "caller_number": call_data.get("customer", {}).get("number", "unknown"),
        "transcript": transcript_text,
        "conversation_history": conversation_history,
        "lead_info": call_state.get("lead_info", {}),
    }

    # Run the graph
    result = run_graph(call_id, state_input)

    response_text = result.get("response_text", "I'm sorry, could you repeat that?")

    # Update conversation history
    conversation_history.append({"role": "user", "content": transcript_text})
    conversation_history.append({"role": "assistant", "content": response_text})

    # Update active call state
    active_calls[call_id] = {
        "conversation_history": conversation_history,
        "lead_info": result.get("lead_info", {}),
    }

    return {"response": response_text}


def handle_call_ended(message: dict, db: Session) -> dict:
    """Update call record when a call ends."""
    call_data = message.get("call", {})
    call_id = call_data.get("id", "")
    duration = call_data.get("duration", 0)

    # Update call in database
    call = db.query(Call).filter(Call.vapi_call_id == call_id).first()
    if call:
        call.status = "completed"
        call.duration_seconds = duration

        # Save conversation history as transcript
        call_state = active_calls.get(call_id, {})
        if call_state.get("conversation_history"):
            call.transcript_json = json.dumps(call_state["conversation_history"])

        # Save lead info if captured
        lead_info = call_state.get("lead_info", {})
        if any(lead_info.get(k) for k in ("name", "company", "email", "requirement")):
            lead = Lead(
                call_id=call_id,
                name=lead_info.get("name"),
                company=lead_info.get("company"),
                email=lead_info.get("email"),
                requirement=lead_info.get("requirement"),
            )
            db.add(lead)
            call.outcome = "lead_captured"
        else:
            call.outcome = "inquiry"

        db.commit()

    # Update outbound queue if applicable
    from models.database import OutboundQueue
    outbound = db.query(OutboundQueue).filter(
        OutboundQueue.phone_number == call_data.get("customer", {}).get("number", "")
    ).filter(OutboundQueue.status == "calling").first()
    if outbound:
        outbound.status = "completed"
        outbound.outcome = call.outcome if call else "completed"
        db.commit()

    # Update callback if applicable
    caller_number = call_data.get("customer", {}).get("number", "")
    callback = db.query(Callback).filter(
        Callback.caller_number == caller_number,
        Callback.status == "calling",
    ).first()
    if callback:
        callback.status = "resolved"
        db.commit()

    # Clean up
    active_calls.pop(call_id, None)
    clear_memory(call_id)

    return {"status": "ok"}


def handle_end_of_call_report(message: dict, db: Session) -> dict:
    """Handle the end-of-call report with full transcript and summary."""
    call_data = message.get("call", {})
    call_id = call_data.get("id", "")

    call = db.query(Call).filter(Call.vapi_call_id == call_id).first()
    if call:
        # Update with full transcript from report if available
        transcript = message.get("transcript", "")
        if transcript:
            call.transcript_json = json.dumps(transcript) if isinstance(transcript, list) else transcript

        summary = message.get("summary", "")
        if summary and not call.outcome:
            call.outcome = summary[:200]

        duration = call_data.get("duration", 0) or message.get("durationSeconds", 0)
        if duration:
            call.duration_seconds = duration

        db.commit()

    return {"status": "ok"}
