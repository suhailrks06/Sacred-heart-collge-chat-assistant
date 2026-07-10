from agents.state import AgentState
import math
import re
from collections import Counter

def _tokenize(text: str):
    return [t.lower() for t in re.findall(r"\b\w+\b", text)]


def _semantic_overlap(answer: str, context: str) -> float:
    a_tokens = set(_tokenize(answer))
    c_tokens = set(_tokenize(context))
    if not a_tokens:
        return 0.0
    return len(a_tokens & c_tokens) / len(a_tokens)


def _evidence_density(context: str) -> float:
    tokens = _tokenize(context)
    return min(len(tokens) / 300, 1.0)


def _numeric_alignment(answer: str, context: str) -> bool:
    a_nums = set(re.findall(r"\d+", answer))
    c_nums = set(re.findall(r"\d+", context))
    if not a_nums:
        return True  
    return bool(a_nums & c_nums)


def _document_coverage(context: str):
    lines = context.splitlines()
    top_terms = Counter(_tokenize(context)).most_common(10)
    return [term for term, _ in top_terms]


def validate_answer(state: AgentState) -> AgentState:
    answer = state.get("final_answer", "").strip()
    context = state.get("rag_context", "").strip()
    task = state.get("task", {})

    validation = {
        "grounding_level": "low",
        "confidence_score": 0.3,
        "answer_quality": "weak",
        "evidence_strength": 0.0,
        "document_coverage": [],
        "reasoning_notes": ""
    }

    if not answer or not context:
        validation["reasoning_notes"] = "Answer or context missing."
        state["validation"] = validation
        return state

    overlap = _semantic_overlap(answer, context)
    evidence = _evidence_density(context)
    numeric_ok = _numeric_alignment(answer, context)

    evidence_strength = round((overlap * 0.6 + evidence * 0.4), 2)

    if overlap > 0.4 and numeric_ok:
        validation["grounding_level"] = "high"
        validation["answer_quality"] = "complete"
        validation["confidence_score"] = 0.9

    elif overlap > 0.25:
        validation["grounding_level"] = "medium"
        validation["answer_quality"] = "partial"
        validation["confidence_score"] = 0.7

    else:
        validation["grounding_level"] = "low"
        validation["answer_quality"] = "weak"
        validation["confidence_score"] = 0.4

    if task.get("answer_style") == "list" and len(answer.splitlines()) > 2:
        validation["confidence_score"] = min(validation["confidence_score"] + 0.05, 1.0)

    if task.get("answer_style") == "amount" and numeric_ok:
        validation["confidence_score"] = min(validation["confidence_score"] + 0.05, 1.0)

    # 🔹 Attach analytics
    validation["evidence_strength"] = evidence_strength
    validation["document_coverage"] = _document_coverage(context)
    validation["reasoning_notes"] = (
        f"Semantic overlap={overlap:.2f}, evidence_density={evidence:.2f}"
    )

    state["validation"] = validation
    return state
