from fastapi.middleware.cors import CORSMiddleware
import sqlite3, httpx, json, uuid
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from agents.tool_agent import ToolAgent  

app = FastAPI()

tool_agent = ToolAgent()           

print("TOOL_AGENT OK:", tool_agent)

class ChatRequest(BaseModel):
    message: str

MODEL_NAME = "llama3:8b"

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)       
conn = sqlite3.connect("memory.db", check_same_thread=False)
with conn:
    conn.execute("""
    CREATE TABLE IF NOT EXISTS session(
      id TEXT PRIMARY KEY,
      title TEXT
    )
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS message(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      session_id TEXT,
      role TEXT,
      content TEXT
    )
    """)

@app.post("/session/title/{session_id}")
def set_title(session_id: str, data: dict):
    title = data.get("title", "New Chat").strip()
    c = conn.cursor()

    c.execute(
        "UPDATE session SET title=? WHERE id=?",
        (title, session_id)
    )
    conn.commit()

    return {"ok": True, "title": title}

@app.post("/session")
def create_session():
    sid = str(uuid.uuid4())
    c = conn.cursor()

    c.execute(
        "INSERT INTO session(id,title) VALUES(?,?)",
        (sid, "New Chat")
    )
    conn.commit()

    return {"id": sid, "title": "New Chat"}

@app.get("/sessions")
def sessions():
    c = conn.cursor()
    c.execute("SELECT id,title FROM session")
    rows = c.fetchall()
    return [{"id": r[0], "title": r[1]} for r in rows]

@app.get("/history/{session_id}")
def history(session_id: str):
    c = conn.cursor()
    c.execute(
        "SELECT role,content FROM message WHERE session_id=? ORDER BY id",
        (session_id,)
    )
    return [{"role": r[0], "content": r[1]} for r in c.fetchall()]

@app.post("/chat/{session_id}")
async def chat(session_id: str, data: dict):
    c = conn.cursor()
    user_text = data["message"]


    c.execute(
        "INSERT INTO message(session_id,role,content) VALUES(?,?,?)",
        (session_id, "user", user_text)
    )
    conn.commit()

    c.execute(
        "SELECT role,content FROM message WHERE session_id=? ORDER BY id",
        (session_id,)
    )
    messages = [{"role": r[0], "content": r[1]} for r in c.fetchall()]

    async def stream():
        c_stream = conn.cursor()
        bot_output = ""

        
        async for token in tool_agent.stream_llm(
            messages=messages,  
            user_input=user_text
        ):
            bot_output += token
            yield token

        
        c_stream.execute(
            "INSERT INTO message(session_id,role,content) VALUES(?,?,?)",
            (session_id, "assistant", bot_output)
        )
        conn.commit()

        yield ""

    return StreamingResponse(stream(), media_type="text/plain")

@app.delete("/session/{sid}")
def delete_session(sid: str):
    c = conn.cursor()
    c.execute("DELETE FROM message WHERE session_id=?", (sid,))
    c.execute("DELETE FROM session WHERE id=?", (sid,))
    conn.commit()
    return {"ok": True}
