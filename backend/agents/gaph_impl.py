# backend/agents/gaph_impl.py
"""
Fallback graph implementation used when the real graph module isn't available.
"""
from typing import Any, Dict

class _SimpleGraph:
    def invoke(self, state: Dict[str, Any]) -> Dict[str, Any]:
        user_query = state.get("user_query", "")
        return {"final_answer": f"Echo: {user_query}"}

def build_graph():
    return _SimpleGraph()
