# agents/context_agent.py

import json
from agents.state import AgentState
from agents.llm import llm


PDF_SAFE_INTENTS = {
    "policy",
    "general_info",
    "facility",
    "person"
}


SYSTEM_PROMPT = """
You are a CONTEXT REQUIREMENT ANALYSIS agent for a college AI system.

Task:
- Decide what contextual information is REQUIRED to answer the question.
- Identify what is already provided.
- Identify what is missing.

Rules:
- Do NOT answer the question.
- Do NOT invent values.
- Only require context if it is absolutely necessary.
- If the question can be answered directly from official documents, require NO context.

Return ONLY valid JSON in the format:
{
  "required_context": [],
  "provided_context": {},
  "missing_context": []
}
"""


def extract_context(state: AgentState) -> AgentState:
    query = state.get("normalized_query", "")
    intent = state.get("intent", {})
    entities = state.get("normalization_meta", {}).get("entities", {})

    # 🟢 IMPORTANT FIX:
    # If intent is PDF-answerable, skip clarification logic
    if intent.get("primary_intent") in PDF_SAFE_INTENTS:
        state["context"] = {
            "required_context": [],
            "provided_context": {},
            "missing_context": []
        }
        return state

    if not query:
        state["context"] = {
            "required_context": [],
            "provided_context": {},
            "missing_context": []
        }
        return state

    prompt = f"""
{SYSTEM_PROMPT}

Question: {query}
Intent: {intent.get("primary_intent")}
Information need: {intent.get("information_need")}
Entities: {entities}

Output:
"""

    try:
        response = llm.invoke(prompt)
        context_data = json.loads(response.content)
    except Exception:
        context_data = {
            "required_context": [],
            "provided_context": {},
            "missing_context": []
        }

    state["context"] = context_data
    return state
