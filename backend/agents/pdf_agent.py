import os
from typing import List
from agents.state import AgentState
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain_ollama import OllamaEmbeddings

PDF_DIR = "data/pdfs"
EMBED_MODEL = "mxbai-embed-large"
TOP_K = 6

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.0
)

_vectorstore = None

PDF_HINTS = {
    "policy": ["rule", "policy", "uniform", "discipline"],
    "finance": ["fee", "fees", "payment", "exam"],
    "schedule": ["exam", "schedule", "holiday", "date"],
    "general_info": ["college", "about", "profile", "history"],
    "facility": ["bus", "transport", "facility"],
    "person": ["hod", "principal", "founder"]
}

def _build_vectorstore() -> FAISS:
    documents = []

    for file in os.listdir(PDF_DIR):
        if not file.lower().endswith(".pdf"):
            continue

        loader = PyPDFLoader(os.path.join(PDF_DIR, file))
        pages = loader.load()

        for p in pages:
            p.metadata["source"] = file.lower()

        documents.extend(pages)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(documents)

    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    return FAISS.from_documents(chunks, embeddings)

def pdf_agent(state: AgentState) -> AgentState:
    global _vectorstore

    query = state.get("normalized_query") or state.get("user_query", "")
    intent = state.get("intent", {})

    if not query.strip():
        state["final_answer"] = "Please ask a valid question."
        return state

    if _vectorstore is None:
        _vectorstore = _build_vectorstore()

    enriched_query = query

    meta_keywords = (
        state.get("normalization_meta", {})
        .get("entities", {})
        .get("keywords", [])
    )

    if meta_keywords:
        enriched_query = enriched_query + " " + " ".join(meta_keywords)

    docs = _vectorstore.similarity_search(enriched_query, k=TOP_K * 2)

    intent_type = intent.get("primary_intent")
    hints = PDF_HINTS.get(intent_type, [])

    if hints:
        filtered = [
            d for d in docs
            if any(h in d.metadata.get("source", "") for h in hints)
        ]
        docs = filtered if filtered else docs[:TOP_K]
    else:
        docs = docs[:TOP_K]

    print("PDF_AGENT | docs:", len(docs))

    if not docs:
        state["final_answer"] = (
            "The requested information is not available "
            "in the official college documents."
        )
        return state
    context = "\n\n".join(d.page_content for d in docs)
    state["rag_context"] = context

    prompt = f"""
You are the official AI assistant of the college.

RULES:
- Answer ONLY from the provided context.
- Do NOT add external knowledge.
- If the context does not contain the answer, say so clearly.
- Be factual and concise.

Context:
{context}

Question:
{query}

Answer:
"""

    response = llm.invoke(prompt)

    answer_text = (
        response.content
        if hasattr(response, "content")
        else str(response)
    )

    state["final_answer"] = answer_text.strip()

    print("PDF_AGENT | answer:", repr(state["final_answer"]))

    return state
