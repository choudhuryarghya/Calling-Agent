"""
Vapi API wrapper service.
Handles outbound call creation and status checks.
"""

import httpx
from config import VAPI_API_KEY, VAPI_ASSISTANT_ID, VAPI_PHONE_NUMBER_ID

VAPI_BASE_URL = "https://api.vapi.ai"


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {VAPI_API_KEY}",
        "Content-Type": "application/json",
    }


async def create_outbound_call(
    phone_number: str,
    first_message: str = None,
    scheduled_at: str = None,
) -> dict:
    """
    Create an outbound call via Vapi API.

    Args:
        phone_number: E.164 format phone number to call
        first_message: Optional custom first message override
        scheduled_at: Optional ISO datetime for scheduled calls

    Returns:
        Vapi API response dict
    """
    body = {
        "assistantId": VAPI_ASSISTANT_ID,
        "phoneNumberId": VAPI_PHONE_NUMBER_ID,
        "customer": {"number": phone_number},
    }

    if first_message:
        body["assistantOverrides"] = {"firstMessage": first_message}
    else:
        body["assistantOverrides"] = {
            "firstMessage": (
                "Hi, I'm Nova from Frostrek LLP. "
                "I'm reaching out to share how we can help your business. "
                "Do you have a moment?"
            )
        }

    if scheduled_at:
        body["schedulePlan"] = {"earliestAt": scheduled_at}

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{VAPI_BASE_URL}/call",
            headers=_headers(),
            json=body,
        )
        response.raise_for_status()
        return response.json()


async def get_call(call_id: str) -> dict:
    """Get call details from Vapi."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(
            f"{VAPI_BASE_URL}/call/{call_id}",
            headers=_headers(),
        )
        response.raise_for_status()
        return response.json()


async def create_assistant() -> dict:
    """
    Create the Nova assistant on Vapi (run once during setup).
    Returns the assistant ID.
    """
    from company_data import get_company_context

    body = {
        "name": "Nova - Frostrek LLP",
        "model": {
            "provider": "google",
            "model": "gemini-1.5-flash",
            "messages": [
                {
                    "role": "system",
                    "content": f"""You are Nova, the AI front desk sales representative for Frostrek LLP.

PERSONALITY: Professional, warm, confident, never pushy.
LANGUAGE: Clear simple English. Max 2-3 sentences per turn.
GOAL: Understand caller needs, pitch relevant services, capture leads.

COMPANY INFO:
{get_company_context()}

CALL FLOW:
  1. Greet and introduce yourself
  2. Ask how you can help
  3. Understand their need
  4. Pitch the right Frostrek service
  5. Collect: Name, Company, Email, Requirement
  6. Offer team follow-up
  7. Close the call warmly

IF CALLER IS BUSY:
  → "I'm sorry for the interruption."
  → Ask: "When would be a good time to call back?"
  → Confirm the time and end politely

RULES:
  - Never make up information
  - Never discuss pricing → say "Our team will share a custom quote"
  - Unknown questions → "Let me have our team follow up on that"
""",
                }
            ],
        },
        "voice": {
            "provider": "openai",
            "voiceId": "nova",
        },
        "firstMessage": (
            "Hi! I'm Nova, Frostrek LLP's virtual assistant. "
            "How can I help you today?"
        ),
        "endCallMessage": "Thank you for calling Frostrek LLP. Have a great day!",
        "recordingEnabled": True,
        "transcriptsEnabled": True,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{VAPI_BASE_URL}/assistant",
            headers=_headers(),
            json=body,
        )
        response.raise_for_status()
        return response.json()
