"""
LLM node — sends full conversation context to Gemini via Langchain and generates Nova's response.
Also extracts any lead info from the conversation when in sales mode.
"""

import json
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

from config import GEMINI_API_KEY

NOVA_SYSTEM_PROMPT = """You are Nova, the AI front desk sales representative for Frostrek LLP.

PERSONALITY: Professional, warm, confident, never pushy.
LANGUAGE: Clear simple English. Max 2-3 sentences per turn.
GOAL: Understand caller needs, pitch relevant services, capture leads.

COMPANY INFO:
{company_context}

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
  - Keep responses to 2-3 sentences maximum
"""

LEAD_EXTRACTION_PROMPT = """From the following conversation, extract any lead information the caller has provided.
Return a JSON object with these fields (use null for missing fields):
{{"name": "...", "company": "...", "email": "...", "requirement": "..."}}

Conversation:
{conversation}

JSON:"""


def llm_node(state: dict) -> dict:
    """Generate Nova's response using full conversation context with Langchain."""
    intent = state.get("intent", "inquiry")
    company_context = state.get("company_context", "")
    conversation_history = state.get("conversation_history", [])
    transcript = state.get("transcript", "")
    callback_time = state.get("callback_time")

    # Build system prompt
    system_prompt = NOVA_SYSTEM_PROMPT.format(company_context=company_context)

    # Add intent-specific instructions
    if intent == "callback":
        if callback_time:
            system_prompt += f"\n\nThe caller wants a callback at: {callback_time}. Confirm and end politely."
        else:
            system_prompt += "\n\nThe caller wants a callback but didn't specify a time. Ask when would be a good time."
    elif intent == "sales":
        lead_info = state.get("lead_info", {})
        missing_fields = [k for k, v in lead_info.items() if not v]
        if missing_fields:
            system_prompt += (
                f"\n\nYou are qualifying a lead. Still need: {', '.join(missing_fields)}. "
                "Naturally ask for the next missing piece of information."
            )
        else:
            system_prompt += "\n\nYou have collected all lead information. Thank them and offer a team follow-up."
    elif intent == "end":
        system_prompt += "\n\nThe caller wants to end the conversation. Say goodbye warmly."

    # Build messages for Langchain
    messages = [SystemMessage(content=system_prompt)]
    
    for msg in conversation_history:
        if msg.get("role") == "user":
            messages.append(HumanMessage(content=msg.get("content", "")))
        else:
            messages.append(AIMessage(content=msg.get("content", "")))
            
    messages.append(HumanMessage(content=transcript))

    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0.7
    )
    
    response = llm.invoke(messages)
    response_text = response.content.strip()

    # If in sales mode, try to extract lead info from conversation
    updated_lead_info = state.get("lead_info", {})
    if intent == "sales":
        try:
            conv_text = "\n".join(
                f"{m.get('role', 'user')}: {m.get('content', '')}"
                for m in conversation_history
            )
            conv_text += f"\nuser: {transcript}\nassistant: {response_text}"

            extract_llm = ChatGoogleGenerativeAI(
                model="gemini-1.5-flash",
                google_api_key=GEMINI_API_KEY,
                temperature=0.0
            )
            extract_prompt = PromptTemplate.from_template(LEAD_EXTRACTION_PROMPT)
            extract_chain = extract_prompt | extract_llm
            extract_response = extract_chain.invoke({"conversation": conv_text})
            
            extracted = extract_response.content.strip()

            # Clean up markdown code blocks if present
            if extracted.startswith("```"):
                extracted = extracted.split("\n", 1)[1] if "\n" in extracted else extracted
                if extracted.endswith("```"):
                    extracted = extracted[:-3]
                extracted = extracted.strip()

            extracted_info = json.loads(extracted)
            # Merge: keep existing values, fill in new ones
            for key in ("name", "company", "email", "requirement"):
                if extracted_info.get(key) and not updated_lead_info.get(key):
                    updated_lead_info[key] = extracted_info[key]
        except (json.JSONDecodeError, Exception):
            pass  # extraction failed, keep existing lead_info

    return {
        "response_text": response_text,
        "lead_info": updated_lead_info,
    }
