from agents.state import AgentState
from agents.llm import llm
import json
import re

ABBREVIATIONS = {
    "hod": "Head of the Department",
    "dept": "department",
    "sem": "semester",
    "ug": "undergraduate",
    "pg": "postgraduate",
}

DOMAIN_PHRASES = {
    "exam fee": "examination fee",
    "fees": "fee structure",
    "bus fee": "transport fee",
    "office timing": "office working hours",
}

SYSTEM_PROMPT = """
You are an advanced query normalization agent for a PUBLIC college chatbot.

Your job is to:
1. Rewrite the query into clear, formal English.
2. Preserve the user's intent exactly.
3. Expand abbreviations.
4. Normalize academic terminology.
5. Convert fragments into proper questions when needed.

STRICT RULES:
- Do NOT answer the question.
- Do NOT ask follow-up questions.
- Do NOT remove important details.
- Output MUST be valid JSON in the format below.

JSON FORMAT:
{
  "normalized_query": "",
  "query_type": "fact | list | date | amount | general",
  "key_terms": [],
  "confidence": 0.0
}

Examples:

Input: hod of bca
Output:
{
  "normalized_query": "Who is the Head of the Department of BCA?",
  "query_type": "fact",
  "key_terms": ["Head of the Department", "BCA"],
  "confidence": 0.95
}

Input: exam fee
Output:
{
  "normalized_query": "What is the examination fee?",
  "query_type": "amount",
  "key_terms": ["examination fee"],
  "confidence": 0.9
}
"""

def _expand_abbreviations(text: str) -> str:
    for short, full in ABBREVIATIONS.items():
        text = re.sub(rf"\b{short}\b", full, text, flags=re.IGNORECASE)
    return text


def _normalize_phrases(text: str) -> str:
    for k, v in DOMAIN_PHRASES.items():
        text = re.sub(rf"\b{k}\b", v, text, flags=re.IGNORECASE)
    return text

def normalize_query(state: AgentState) -> AgentState:
    raw_query = state.get("user_query", "").strip()

    if not raw_query:
        state["normalized_query"] = ""
        state["normalization_meta"] = {}
        return state
    preprocessed = raw_query.lower().strip()
    preprocessed = _expand_abbreviations(preprocessed)
    preprocessed = _normalize_phrases(preprocessed)

    try:
        response = llm.invoke(
            f"{SYSTEM_PROMPT}\n\nInput: {preprocessed}\nOutput:"
        )
        data = json.loads(response.content)

        state["normalized_query"] = data.get("normalized_query", raw_query)
        state["normalization_meta"] = {
            "query_type": data.get("query_type", "general"),
            "key_terms": data.get("key_terms", []),
            "confidence": data.get("confidence", 0.7)
        }

    except Exception:
        state["normalized_query"] = raw_query
        state["normalization_meta"] = {
            "query_type": "general",
            "key_terms": [],
            "confidence": 0.5
        }

    return state
