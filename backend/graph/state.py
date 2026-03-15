"""
LangGraph conversation state schema for Nova.
"""

from typing import TypedDict, Optional


class ConversationState(TypedDict, total=False):
    call_id: str
    direction: str                  # inbound | outbound
    caller_number: str
    transcript: str                 # latest user message
    conversation_history: list      # full chat history [{role, content}]
    intent: str                     # inquiry | sales | callback | end
    lead_info: dict                 # {name, company, email, requirement}
    callback_time: Optional[str]
    response_text: str              # Nova's reply
    company_context: str            # injected company data for this turn
