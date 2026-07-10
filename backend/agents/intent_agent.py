from agents.state import AgentState
from agents.llm import llm
import json

SYSTEM_PROMPT = """
You are an INTENT ANALYSIS agent for a PUBLIC college RAG system.

IMPORTANT:
- You DO NOT decide routing.
- You DO NOT block answers.
- You ONLY describe the task to help document retrieval and answer style.

Your job:
1. Identify the broad domain of the question
2. Identify the expected answer style
3. Extract useful retrieval focus terms
4. Provide confidence (informational only)

Choose domain from:
finance, schedule, policy, academic, facility, person, general, unknown

Choose answer_style from:
amount, date, list, description, person, rule

Output ONLY valid JSON in this format:
{
  "domain": "",
  "answer_style": "",
  "retrieval_focus": [],
  "keywords": [],
  "confidence": 0.0
}

Examples:

Question: What is the examination fee?
Output:
{
  "domain": "finance",
  "answer_style": "amount",
  "retrieval_focus": ["fee", "examination"],
  "keywords": ["examination fee"],
  "confidence": 0.95
}

Question: Who is the Head of the Department of BCA?
Output:
{
  "domain": "person",
  "answer_style": "person",
  "retrieval_focus": ["head of department"],
  "keywords": ["Head of the Department", "BCA"],
  "confidence": 0.95
}
"""


def detect_intent(state: AgentState) -> AgentState:
    query = state.get("normalized_query", "").strip()

    if not query:
        state["task"] = {
            "domain": "unknown",
            "answer_style": "description",
            "retrieval_focus": [],
            "keywords": [],
            "confidence": 0.0
        }
        return state

    try:
        response = llm.invoke(
            f"{SYSTEM_PROMPT}\n\nQuestion: {query}\nOutput:"
        )
        task = json.loads(response.content)

    except Exception:
        task = {
            "domain": "unknown",
            "answer_style": "description",
            "retrieval_focus": [],
            "keywords": [],
            "confidence": 0.5
        }

    state["task"] = task
    return state
