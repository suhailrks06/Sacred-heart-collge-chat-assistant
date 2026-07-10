from agents.state import AgentState

def _confidence_band(score: float) -> str:
    if score >= 0.9:
        return "very_high"
    elif score >= 0.75:
        return "high"
    elif score >= 0.6:
        return "medium"
    else:
        return "low"

def _decide_verbosity(task: dict, validation: dict) -> str:
    """
    Decide how detailed the response should be.
    """
    if task.get("answer_style") == "amount":
        return "concise"
    if validation.get("answer_quality") == "partial":
        return "moderate"
    if task.get("answer_style") == "list":
        return "structured"
    return "moderate"

def _is_synthesized(answer: str) -> bool:
    """
    Heuristic: synthesized answers usually have lists or
    combined statements not directly quoted.
    """
    return (
        "\n" in answer
        or "," in answer
        or len(answer.split()) > 40
    )

def response_agent(state: AgentState) -> AgentState:
    raw_answer = state.get("final_answer", "").strip()
    validation = state.get("validation", {})
    task = state.get("task", {})

    if not raw_answer:
        state["final_response"] = (
            "The requested information is not available in the official college records."
        )
        return state

    confidence_score = validation.get("confidence_score", 0.0)
    grounding = validation.get("grounding_level", "low")
    quality = validation.get("answer_quality", "weak")

    confidence_band = _confidence_band(confidence_score)
    verbosity = _decide_verbosity(task, validation)
    synthesized = _is_synthesized(raw_answer)
    core_answer = raw_answer.strip()

    if confidence_band in {"very_high", "high"}:
        trust_statement = (
            "This information is clearly supported by official college documents."
        )
    elif confidence_band == "medium":
        trust_statement = (
            "This information is based on available official records."
        )
    else:
        trust_statement = (
            "This information is based on limited official references."
        )

    user_guidance = ""
    if quality == "partial":
        user_guidance = (
            "Details may vary depending on department, academic year, or official notices."
        )

    followup_hint = ""
    if task.get("domain") == "policy":
        followup_hint = (
            "For updates, please check recent official notices."
        )
    elif task.get("domain") == "academic" and synthesized:
        followup_hint = (
            "For the complete and updated list, refer to the respective course document."
        )

    response_blocks = []

    response_blocks.append("Here’s what the official records indicate:\n")

    response_blocks.append(core_answer)

    if verbosity != "concise":
        response_blocks.append("\n" + trust_statement)

    if user_guidance:
        response_blocks.append(user_guidance)

    if followup_hint:
        response_blocks.append(followup_hint)

    state["response_meta"] = {
        "confidence_band": confidence_band,
        "grounding": grounding,
        "quality": quality,
        "verbosity": verbosity,
        "synthesized": synthesized
    }

    state["final_response"] = "\n".join(response_blocks)
    return state
