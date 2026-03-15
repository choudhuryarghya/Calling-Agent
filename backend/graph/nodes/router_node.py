"""
Router node — classifies the caller's intent using Langchain.
"""

from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from config import GEMINI_API_KEY

ROUTER_PROMPT = """You are an intent classifier for a business phone call.
Given the caller's latest message and conversation history, classify the intent into ONE of:
- inquiry: The caller is asking questions about the company, its services, location, etc.
- sales: The caller is interested in buying or learning more about a service, or is a potential lead.
- callback: The caller is busy and wants to schedule a callback, or says they can't talk now.
- end: The caller wants to end the conversation, says goodbye, or indicates they're done.

Respond with ONLY the intent label, nothing else.

Conversation history:
{history}

Latest message: {transcript}

Intent:"""


def router_node(state: dict) -> dict:
    """Classify intent from the latest transcript."""
    history_text = ""
    for msg in state.get("conversation_history", []):
        role = msg.get("role", "user")
        content = msg.get("content", "")
        history_text += f"{role}: {content}\n"

    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0.0
    )
    prompt = PromptTemplate.from_template(ROUTER_PROMPT)
    chain = prompt | llm

    response = chain.invoke({
        "history": history_text.strip() or "(start of conversation)",
        "transcript": state.get("transcript", ""),
    })
    
    intent = response.content.strip().lower()

    # Normalize
    if intent not in ("inquiry", "sales", "callback", "end"):
        intent = "inquiry"  # default fallback

    return {"intent": intent}
