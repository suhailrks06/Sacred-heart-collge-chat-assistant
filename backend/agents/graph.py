

from langgraph.graph import StateGraph, END
from agents.state import AgentState
from agents.normalization_agent import normalize_query
from agents.intent_agent import detect_intent
from agents.routing_agent import route              
from agents.pdf_agent import pdf_agent
from agents.validation_agent import validate_answer
from agents.response_agent import response_agent

def build_unstructured_graph():
    """
    Unstructured (RAG) graph.
    No clarification.
    No structured data.
    No retries.
    No blocking.
    """

    graph = StateGraph(AgentState)

   
    graph.add_node("normalize", normalize_query)
    graph.add_node("intent", detect_intent)
    graph.add_node("route", route)
    graph.add_node("pdf", pdf_agent)
    graph.add_node("validate", validate_answer)
    graph.add_node("respond", response_agent)
    graph.set_entry_point("normalize")
    graph.add_edge("normalize", "intent")
    graph.add_edge("intent", "route")
    graph.add_edge("route", "pdf")
    graph.add_edge("pdf", "validate")
    graph.add_edge("validate", "respond")
    graph.add_edge("respond", END)

    return graph.compile()
