# agents/clarification_agent.py

from agents.state import AgentState

# -----------------------------------
# CLARIFICATION POLICY (EXTENSIBLE)
# -----------------------------------

DEFAULT_PRIORITY = [
    "course",
    "department",
    "semester",
    "academic_year",
    "shift",
    "section",
]

MAX_CLARIFICATION_ROUNDS = 1  # one-shot policy


def _humanize(field: str) -> str:
    return field.replace("_", " ")


def _sort_by_priority(fields: list) -> list:
    """
    Sort missing fields based on priority list.
    Unknown fields go last.
    """
    return sorted(
        fields,
        key=lambda x: DEFAULT_PRIORITY.index(x)
        if x in DEFAULT_PRIORITY
        else len(DEFAULT_PRIORITY),
    )


def clarification_agent(state: AgentState) -> AgentState:
    context = state.get("context", {})
    missing = context.get("missing_context", [])

    # Initialize counters safely
    round_count = state.get("clarification_round", 0)

    # No missing context → no clarification
    if not missing:
        state["needs_clarification"] = False
        return state

    # Stop if already asked
    if round_count >= MAX_CLARIFICATION_ROUNDS:
        state["needs_clarification"] = False
        state["clarification_blocked"] = True
        return state

    # Sort missing fields by importance
    ordered_missing = _sort_by_priority(missing)

    # Human-readable list
    readable = [_humanize(f) for f in ordered_missing]

    # Build question
    if len(readable) == 1:
        question = f"Please specify the {readable[0]}."
    else:
        question = (
            "Please specify "
            + ", ".join(readable[:-1])
            + " and "
            + readable[-1]
            + "."
        )

    # Update state
    state["final_answer"] = question
    state["needs_clarification"] = True
    state["clarification_fields"] = ordered_missing
    state["clarification_round"] = round_count + 1
    state["clarification_blocked"] = False

    return state
