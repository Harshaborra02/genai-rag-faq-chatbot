'''
python rag_inmemory.py --pdf data/report.pdf
'''

import os
import numpy as np
import google.generativeai as genai
from pypdf import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
import gradio as gr
from dotenv import load_dotenv

# =============================
# 1) Setup
# =============================
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise RuntimeError("Please set GOOGLE_API_KEY in .env or env vars")

# Configure Gemini
genai.configure(api_key=GOOGLE_API_KEY)

# Correct working models
EMBED_MODEL = "models/text-embedding-004"
GEN_MODEL = "models/gemini-2.5-flash"

# =============================
# 2) PDF Reader + Chunking
# =============================
def read_pdf(path: str):
    reader = PdfReader(path)
    texts = []

    for i, page in enumerate(reader.pages):
        txt = page.extract_text() or ""

        if txt.strip():
            texts.append((i + 1, txt))

    return texts


def chunk_texts(texts, chunk_size=1000, chunk_overlap=200):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", ".", ",", " "]
    )

    all_text = "\n\n".join([t for _, t in texts])

    chunks = splitter.split_text(all_text)

    return chunks


# =============================
# 3) Embeddings in memory
# =============================
def embed(text: str):

    out = genai.embed_content(
        model=EMBED_MODEL,
        content=text
    )

    return np.array(out["embedding"])


def build_index(chunks):

    embeddings = [embed(ch) for ch in chunks]

    return embeddings


# =============================
# 4) Retrieval
# =============================
def cosine_similarity(a, b):

    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b) + 1e-10
    )


def retrieve(query, chunks, embeddings, top_k=4):

    q_emb = embed(query)

    sims = [cosine_similarity(q_emb, e) for e in embeddings]

    top_ids = np.argsort(sims)[::-1][:top_k]

    return [(chunks[i], sims[i]) for i in top_ids]


# =============================
# 5) Answer with Gemini
# =============================
def answer_with_gemini(question, retrieved):

    model = genai.GenerativeModel(GEN_MODEL)

    context_texts = []

    for i, (chunk, score) in enumerate(retrieved):

        context_texts.append(
            f"[Chunk {i+1}, score={score:.2f}]\n{chunk}"
        )

    context_block = "\n\n".join(context_texts)

    prompt = f"""
You are a financial-report assistant.

Answer ONLY using the provided context.

If the answer is not in the context, say you don't know.

# Question
{question}

# Context
{context_block}

# Instructions
- Be concise
- Use bullet points for lists
"""

    response = model.generate_content(prompt)

    if hasattr(response, "text"):
        return response.text

    return str(response)


# =============================
# 6) Gradio Chatbot
# =============================
def make_chatbot(pdf_path):

    texts = read_pdf(pdf_path)

    chunks = chunk_texts(texts)

    embeddings = build_index(chunks)

    def chat_fn(message, history):

        retrieved = retrieve(
            message,
            chunks,
            embeddings,
            top_k=4
        )

        answer = answer_with_gemini(
            message,
            retrieved
        )

        return answer

    return gr.ChatInterface(
        fn=chat_fn,
        title="📑 In-Memory PDF QA (Gemini)"
    )


# =============================
# Run
# =============================
if __name__ == "__main__":

    import argparse

    ap = argparse.ArgumentParser()

    ap.add_argument(
        "--pdf",
        required=True,
        help="Path to PDF"
    )

    args = ap.parse_args()

    demo = make_chatbot(args.pdf)

    demo.launch()