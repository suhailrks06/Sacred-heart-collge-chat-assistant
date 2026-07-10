
import os
import sqlite3
import ollama
from agents.state import AgentState

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "sqlite.db")

SQL_SYSTEM_PROMPT = """
You are a schema-aware SQL planner for Sacred Heart College, Tirupattur.

Database schema (SQLite):

Table: office_info
Columns:
- timing (TEXT)
- contact (TEXT)
- email (TEXT)

Table: day_order_timetable
Columns:
- course (TEXT)
- day_order (INTEGER)
- period (INTEGER)
- subject (TEXT)
- faculty (TEXT)
- room (TEXT)

Rules:
- Generate ONLY a valid SQLite SELECT query.
- Use ONLY the tables and columns listed above.
- NEVER use INSERT, UPDATE, DELETE, DROP, ALTER.
- If the question cannot be answered using this schema, output exactly: NO_QUERY
- Output SQL only. No explanations.
"""

ANSWER_SYSTEM_PROMPT = """
You are the official academic assistant of Sacred Heart College, Tirupattur.

Rules:
- Answer ONLY using the provided database rows.
- Do NOT add or assume information.
- If rows are empty, clearly state the information is unavailable.
- Maintain a formal institutional tone.
"""

def _generate_sql(question: str) -> str:
    resp = ollama.chat(
        model="llama3:8b",
        messages=[
            {"role": "system", "content": SQL_SYSTEM_PROMPT},
            {"role": "user", "content": question}
        ]
    )
    sql = resp["message"]["content"].strip()
    if not sql.lower().startswith("select"):
        return "NO_QUERY"
    return sql

def _execute_sql(sql: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        cur.execute(sql)
        raw_rows = cur.fetchall()
        cols = [d[0] for d in cur.description]

        rows = [
            dict(zip(cols, row))
            for row in raw_rows
        ]

    finally:
        conn.close()
    return cols, rows

def _answer_from_rows(question: str, columns, rows) -> str:
    payload = {
        "columns": columns,
        "rows": rows
    }
    answer_resp = ollama.chat(
    model="llama3:8b",
    messages=[
        {"role": "system", "content": ANSWER_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                f"Question: {question}\n"
                f"Verified database rows (each field is exact):\n{rows}\n\n"
                "Use the values exactly as provided. "
                "Do not substitute or guess any field."
            )
        }
    ]
)

    return answer_resp["message"]["content"].strip()

def fetch_structured(state: AgentState) -> AgentState:
    question = state.get("user_query", "").strip()
    if not question:
        state["structured_confidence"] = 0.0
        state["final_answer"] = "The query is empty or unclear."
        return state

    sql = _generate_sql(question)
    if sql == "NO_QUERY":
        state["structured_confidence"] = 0.0
        state["final_answer"] = (
            "The requested information cannot be determined from the "
            "available structured academic records."
        )
        return state

    try:
        columns, rows = _execute_sql(sql)
    except Exception:
        state["structured_confidence"] = 0.0
        state["final_answer"] = "Unable to process the request at this time."
        return state

    if not rows:
        state["structured_confidence"] = 0.5
        state["final_answer"] = (
            "The requested information is not available in the current records."
        )
        return state
    answer = _answer_from_rows(question, columns, rows)
    state["structured_confidence"] = 1.0
    state["final_answer"] = answer
    return state
