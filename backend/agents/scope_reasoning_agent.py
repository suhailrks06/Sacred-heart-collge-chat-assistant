from .state import AgentState
import ollama
import json

ALLOWED_SCOPES = {"in_scope", "out_of_scope"}

SYSTEM_PROMPT = """
You are a domain scope reasoning agent for an institutional AI system
of Sacred Heart College, Tirupattur.

You must reason whether a user query can be answered using
OFFICIAL COLLEGE DATA ONLY, such as:
- courses
- admissions
- fees
- examinations
- rules & regulations
- timetables
- office / administrative information

You must NOT answer the question.

Instead, reason internally and output a JSON object with:
- scope: "in_scope" or "out_of_scope"
- confidence: a number between 0.0 and 1.0
- reasoning: a short explanation of why

Rules:
- Do NOT explain concepts.
- Do NOT hallucinate facts.
- Do NOT output anything except valid JSON.
"""


def reason_scope(state: AgentState) -> AgentState:
    query = state.get("normalized_query") or state.get("user_query", "")
    if not query.strip():
        state["scope"] = "out_of_scope"
        state["scope_confidence"] = 0.0
        state["scope_reason"] = "Empty or meaningless query."
        return state

    try:
        response = ollama.chat(
            model="llama3:8b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": query}
            ]
        )

        raw = response["message"]["content"].strip()
        data = json.loads(raw)
        scope = data.get("scope")
        confidence = float(data.get("confidence", 0.0))
        reasoning = data.get("reasoning", "")
        institutional_intents = {
    "fees", "admission", "exam", "rules", "timetable", "office"
}

        if state.get("detected_intent") in institutional_intents:
            scope = "in_scope"
            reasoning = "Institutional intent detected; treated as in-scope by policy."
            confidence = max(confidence, 0.8)

        if scope not in ALLOWED_SCOPES:
            scope = "out_of_scope"
            confidence = min(confidence, 0.5)
            reasoning = "Invalid scope label returned by reasoning agent."

    except Exception as e:
        scope = "out_of_scope"
        confidence = 0.0
        reasoning = f"Scope reasoning failed safely: {str(e)}"

    state["scope"] = scope
    state["scope_confidence"] = confidence
    state["scope_reason"] = reasoning

    return state
