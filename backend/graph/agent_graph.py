"""
LangGraph StateGraph for the Nova AI agent.
Routes: START → router → {info|sales|callback} → llm → END
"""

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from graph.state import ConversationState
from graph.nodes.router_node import router_node
from graph.nodes.info_node import info_node
from graph.nodes.sales_node import sales_node
from graph.nodes.callback_node import callback_node
from graph.nodes.llm_node import llm_node

# In-memory checkpointer keyed by call_id
memory = MemorySaver()


def route_by_intent(state: dict) -> str:
    """Conditional edge: route to the right node based on classified intent."""
    intent = state.get("intent", "inquiry")
    if intent == "sales":
        return "sales_node"
    elif intent == "callback":
        return "callback_node"
    elif intent == "end":
        return "llm_node"  # go straight to LLM for goodbye
    else:
        return "info_node"  # default: inquiry


def build_graph() -> StateGraph:
    """Build and compile the Nova conversation graph."""
    graph = StateGraph(ConversationState)

    # Add nodes
    graph.add_node("router_node", router_node)
    graph.add_node("info_node", info_node)
    graph.add_node("sales_node", sales_node)
    graph.add_node("callback_node", callback_node)
    graph.add_node("llm_node", llm_node)

    # Set entry point
    graph.set_entry_point("router_node")

    # Conditional edges from router
    graph.add_conditional_edges(
        "router_node",
        route_by_intent,
        {
            "info_node": "info_node",
            "sales_node": "sales_node",
            "callback_node": "callback_node",
            "llm_node": "llm_node",
        },
    )

    # All paths lead to llm_node
    graph.add_edge("info_node", "llm_node")
    graph.add_edge("sales_node", "llm_node")
    graph.add_edge("callback_node", "llm_node")

    # LLM node ends the graph
    graph.add_edge("llm_node", END)

    return graph.compile(checkpointer=memory)


# Singleton compiled graph
nova_graph = build_graph()


def run_graph(call_id: str, state_input: dict) -> dict:
    """
    Run the Nova graph for a given call.
    Uses call_id as the thread for MemorySaver checkpointing.
    """
    config = {"configurable": {"thread_id": call_id}}
    result = nova_graph.invoke(state_input, config=config)
    return result


def clear_memory(call_id: str):
    """Clear the conversation memory for a completed call."""
    # MemorySaver doesn't have a direct delete, but we can
    # overwrite with empty state
    pass
