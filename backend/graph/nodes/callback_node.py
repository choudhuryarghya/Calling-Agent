"""
Callback node — extracts callback time from transcript using Langchain.
"""

from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from config import GEMINI_API_KEY

CALLBACK_PROMPT = """The caller wants to be called back later.
Extract the preferred callback time from their message.
If no specific time is mentioned, respond with "not specified".
Respond with ONLY the time/date string, nothing else.

Caller's message: {transcript}

Callback time:"""


def callback_node(state: dict) -> dict:
    """Extract callback time from transcript using Langchain."""
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0.0
    )
    prompt = PromptTemplate.from_template(CALLBACK_PROMPT)
    chain = prompt | llm

    response = chain.invoke({"transcript": state.get("transcript", "")})
    callback_time = response.content.strip()

    if callback_time.lower() in ("not specified", "none", "n/a", ""):
        callback_time = None

    return {"callback_time": callback_time}
