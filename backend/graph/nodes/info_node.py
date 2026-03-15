"""
Info node — answers company-related questions using hardcoded data.
"""

from company_data import get_company_context


def info_node(state: dict) -> dict:
    """Inject company context so the LLM node can answer info questions."""
    return {"company_context": get_company_context()}
