# agents/fallback_agent.py

import ollama
from agents.state import AgentState

SYSTEM_PROMPT = """
You are the official fallback communication agent
for Sacred Heart College, Tirupattur.

Purpose:
Communicate responsibly when the system decides
that answering directly is unsafe, unreliable, or inappropriate.

Rules:
- Do NOT invent information
- Do NOT expose internal agent logic
- Maintain institutional authority
- Explain limitations calmly and clearly
- Guide the user toward a productive next step
"""

def fallback_response(state: AgentState) -> AgentState:
    context = {
        "user_query": state.get("user_query"),
        "validation": state.get("validation"),
        "route": state.get("route"),
        "retry_count": state.get("retry_count", 0)
    }

    response = ollama.chat(
        model="llama3:8b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "The system has decided not to provide a direct answer.\n\n"
                    f"Context:\n{context}\n\n"
                    "Generate a response that:\n"
                    "- Explains the limitation appropriately\n"
                    "- Maintains institutional tone\n"
                    "- Suggests what the user can do next\n"
                    "- Keeps the interaction respectful and helpful\n\n"
                    "Output ONLY the final user-facing message."
                )
            }
        ]
    )

    state["final_answer"] = response["message"]["content"].strip()
    return state
