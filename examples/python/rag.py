"""PDF Q&A (RAG-lite) — all six stages in one file.

Usage:
    pip install -r requirements.txt
    export AWS_REGION=us-east-1
    export BEDROCK_MODEL_ID=us.anthropic.claude-sonnet-4-6
    python rag.py mydoc.pdf "What is the refund policy?"
"""
import json
import os
import re
import sys

import boto3
from pypdf import PdfReader


# ---------- Stage 1: Extract ----------

def extract_text(path: str) -> str:
    reader = PdfReader(path)
    return "\n\n".join(page.extract_text() or "" for page in reader.pages)


# ---------- Stage 2: Chunk ----------

def chunk_text(text: str, size: int = 500, overlap: int = 100) -> list[dict]:
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append({"index": len(chunks), "text": text[start:end].strip()})
        start += size - overlap
    return chunks


# ---------- Stage 3: Retrieve ----------

def retrieve(question: str, chunks: list[dict], top_n: int = 3) -> list[dict]:
    def words(t: str) -> set[str]:
        return set(re.sub(r"[^\w\s]", "", t.lower()).split())

    q_words = words(question)
    scored = sorted(chunks, key=lambda c: len(words(c["text"]) & q_words), reverse=True)
    return scored[:top_n]


# ---------- Stage 4: Build prompt ----------

def build_prompt(question: str, top_chunks: list[dict]) -> tuple[str, str]:
    system = (
        "You are a helpful assistant that answers questions about a document.\n"
        "Answer ONLY from the context below. If the answer is not in the context, "
        'say "I don\'t have enough information in the provided document to answer that."\n'
        "Cite the chunk index (e.g. [chunk 3]) after each claim."
    )
    context_blocks = "\n".join(
        f"--- chunk {c['index']} ---\n{c['text']}" for c in top_chunks
    )
    return system, f"Context:\n{context_blocks}\n\nQuestion: {question}"


# ---------- Stage 5: Call Bedrock (streaming) ----------

def call_claude(system: str, user_message: str) -> str:
    client = boto3.client("bedrock-runtime", region_name=os.environ["AWS_REGION"])
    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "system": system,
        "messages": [{"role": "user", "content": user_message}],
    }
    resp = client.invoke_model_with_response_stream(
        modelId=os.environ["BEDROCK_MODEL_ID"],
        body=json.dumps(body),
    )
    full_text = ""
    for event in resp["body"]:
        delta = json.loads(event["chunk"]["bytes"])
        if delta.get("type") == "content_block_delta":
            piece = delta["delta"].get("text", "")
            print(piece, end="", flush=True)
            full_text += piece
    print()
    return full_text


# ---------- Stage 6: Wire it all together ----------

def ask(pdf_path: str, question: str) -> None:
    print(f"\n📄 Loading {pdf_path}…")
    text = extract_text(pdf_path)
    chunks = chunk_text(text)
    top = retrieve(question, chunks)

    print(f"🔍 Retrieved {len(top)} chunks (indices: {[c['index'] for c in top]})")
    system, user_msg = build_prompt(question, top)

    print("\n💬 Answer:\n")
    call_claude(system, user_msg)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python rag.py <pdf_path> <question>")
        sys.exit(1)
    ask(pdf_path=sys.argv[1], question=" ".join(sys.argv[2:]))
