from agents.state import AgentState
from typing import Dict, List

ROUTE_PDF = "pdf"
ROUTE_STRUCTURED = "structured"
ROUTE_HYBRID = "hybrid"          
ROUTE_FALLBACK = "fallback"     

WEIGHTS = {
    "keyword_match": 0.35,
    "intent_domain": 0.25,
    "question_form": 0.15,
    "answer_style": 0.15,
    "default_bias": 0.10
}

DOCUMENT_KEYWORDS = {
    "fee", "fees", "exam", "admission", "procedure", "rules",
    "policy", "program", "course", "syllabus", "holiday",
    "notice", "circular", "uniform", "scholarship",
    "department", "contact", "office"
}


STRUCTURED_HINTS = {
    "timetable", "period", "section", "attendance",
    "room", "internal", "marks"
}


def _keyword_signal(task: Dict) -> float:
    keywords = [k.lower() for k in task.get("keywords", [])]
    hits = sum(1 for k in keywords for d in DOCUMENT_KEYWORDS if d in k)
    return min(hits / 3, 1.0)  # normalized


def _structured_signal(task: Dict) -> float:
    keywords = [k.lower() for k in task.get("keywords", [])]
    hits = sum(1 for k in keywords for s in STRUCTURED_HINTS if s in k)
    return min(hits / 2, 1.0)


def _intent_domain_signal(intent: Dict) -> float:
    domain = intent.get("primary_intent", "unknown")
    if domain in {"academic", "finance", "policy", "schedule", "general_info"}:
        return 1.0
    return 0.4


def _question_form_signal(task: Dict) -> float:
    qtype = task.get("question_type")
    return 1.0 if qtype in {"what", "when", "who", "list"} else 0.5


def route(state: AgentState) -> AgentState:
    """
    Advanced, future-proof routing agent.

    - Produces routing PLAN, not just a route
    - Never blocks RAG
    - Allows structured & hybrid later
    """

    intent = state.get("intent", {})
    task = state.get("task", {})

    signals = {
        "keyword_match": _keyword_signal(task),
        "intent_domain": _intent_domain_signal(intent),
        "question_form": _question_form_signal(task),
        "structured_hint": _structured_signal(task),
        "default_bias": 1.0
    }

    pdf_score = (
        WEIGHTS["keyword_match"] * signals["keyword_match"] +
        WEIGHTS["intent_domain"] * signals["intent_domain"] +
        WEIGHTS["question_form"] * signals["question_form"] +
        WEIGHTS["default_bias"] * signals["default_bias"]
    )

    structured_score = (
        signals["structured_hint"] * 0.9
    )

    if structured_score > pdf_score + 0.2:
        primary = ROUTE_STRUCTURED
    else:
        primary = ROUTE_PDF 
    candidates: List[str] = [primary]
    if primary != ROUTE_PDF:
        candidates.append(ROUTE_PDF)
    state["route"] = primary
    state["routing_plan"] = {
        "primary": primary,
        "candidates": candidates,
        "scores": {
            "pdf": round(pdf_score, 3),
            "structured": round(structured_score, 3)
        },
        "signals": signals,
        "decision_reason": "weighted_signal_routing"
    }

    return state
