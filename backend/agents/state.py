# agents/state.py

from typing import TypedDict, Optional, Dict, Any


class AgentState(TypedDict, total=False):
    user_query: str

    # After normalization
    normalized_query: str

    # Intent is ONLY a hint
    intent: Dict[str, Any]

    # Routing decision
    route: str

    # Final output
    final_answer: str
