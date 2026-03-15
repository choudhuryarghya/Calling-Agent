"""
Sales node — enriches state for lead qualification.
"""

from company_data import get_company_context


def sales_node(state: dict) -> dict:
    """
    Prepare context for lead qualification.
    The LLM node will handle the actual conversation to collect lead info.
    We inject company context and ensure lead_info dict exists.
    """
    lead_info = state.get("lead_info", {})
    if not lead_info:
        lead_info = {
            "name": None,
            "company": None,
            "email": None,
            "requirement": None,
        }

    return {
        "company_context": get_company_context(),
        "lead_info": lead_info,
    }
