# tests/test_full_system.py

from agents.normalization_agent import normalize_query
from agents.intent_agent import detect_intent
from agents.routing_agent import route
from agents.pdf_agent import pdf_agent
from agents.validation_agent import validate_answer
from agents.response_agent import response_agent


def run_pipeline(user_query: str):
    print("=" * 120)
    print("USER QUERY :", user_query)

    state = {"user_query": user_query}

    # 1️⃣ Normalization
    state = normalize_query(state)
    print("\n[NORMALIZED]")
    print(state.get("normalized_query"))

    # 2️⃣ Intent / Task profiling
    state = detect_intent(state)
    print("\n[TASK PROFILE]")
    print(state.get("task"))

    # 3️⃣ Routing
    state = route(state)
    print("\n[ROUTE]")
    print(state.get("route"))

    # 4️⃣ PDF RAG
    state = pdf_agent(state)
    print("\n[RAW RAG ANSWER]")
    print(state.get("final_answer"))

    # 5️⃣ Validation
    state = validate_answer(state)
    print("\n[VALIDATION]")
    for k, v in state.get("validation", {}).items():
        print(f"{k}: {v}")

    # 6️⃣ Intelligent Response
    state = response_agent(state)
    print("\n[FINAL RESPONSE TO USER]")
    print(state.get("final_response"))

    # 7️⃣ Meta (optional, internal)
    print("\n[RESPONSE META]")
    print(state.get("response_meta"))

    print("=" * 120)


if __name__ == "__main__":
    test_queries = [
        "exam fee",
        "ug programs offered",
        "admission procedure",
        "bus fee",
        "uniform rule",
        "list of holidays",
        "when admission start",
        "hod of bca"
    ]

    for q in test_queries:
        run_pipeline(q)
<<<<<<<<< Temporary merge branch 1
hi this is suhail
=========
hi suhail
>>>>>>>>> Temporary merge branch 2
