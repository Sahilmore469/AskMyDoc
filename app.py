"""
Doc & Image Q&A — powered by Groq
-----------------------------------
Upload a PDF or an image, then ask questions about it in a chat interface.

- PDFs: text is extracted, chunked, embedded locally (sentence-transformers),
  and indexed with FAISS. Questions retrieve the most relevant chunks, which
  are passed to a Groq text model (llama-3.3-70b-versatile) to answer.

- Images: sent directly to Groq's vision model
  (meta-llama/llama-4-scout-17b-16e-instruct) along with your question.

Run with:
    streamlit run app.py
"""

import base64
import io
import os

import fitz  # PyMuPDF
import numpy as np
import streamlit as st
from groq import Groq
from PIL import Image
from sentence_transformers import SentenceTransformer
import faiss

# --------------------------------------------------------------------------
# Config
# --------------------------------------------------------------------------
TEXT_MODEL = "llama-3.3-70b-versatile"
VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
TOP_K = 4

st.set_page_config(page_title="Doc & Image Q&A (Groq)", page_icon="📄", layout="centered")


# --------------------------------------------------------------------------
# Cached resources
# --------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def load_embedder():
    return SentenceTransformer(EMBED_MODEL_NAME)


def get_groq_client(api_key: str) -> Groq:
    return Groq(api_key=api_key)


# --------------------------------------------------------------------------
# PDF processing
# --------------------------------------------------------------------------
def extract_pdf_text(file_bytes: bytes) -> str:
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    text_parts = []
    for page in doc:
        text_parts.append(page.get_text())
    doc.close()
    return "\n".join(text_parts)


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP):
    text = text.strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


def build_faiss_index(chunks, embedder):
    embeddings = embedder.encode(chunks, normalize_embeddings=True)
    embeddings = np.array(embeddings, dtype="float32")
    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)
    return index


def retrieve_chunks(question: str, chunks, index, embedder, k: int = TOP_K):
    if index is None or not chunks:
        return []
    query_vec = embedder.encode([question], normalize_embeddings=True)
    query_vec = np.array(query_vec, dtype="float32")
    scores, indices = index.search(query_vec, min(k, len(chunks)))
    return [chunks[i] for i in indices[0] if i != -1]


# --------------------------------------------------------------------------
# Groq calls
# --------------------------------------------------------------------------
def ask_groq_text(client: Groq, context: str, question: str, history: list) -> str:
    system_prompt = (
        "You are a helpful assistant answering questions about a document. "
        "Use ONLY the provided context to answer. If the answer isn't in the "
        "context, say you can't find that information in the document."
    )
    messages = [{"role": "system", "content": system_prompt}]
    # include prior turns for conversational follow-ups
    for turn in history[-6:]:
        messages.append(turn)
    messages.append(
        {
            "role": "user",
            "content": f"Context from document:\n\"\"\"\n{context}\n\"\"\"\n\nQuestion: {question}",
        }
    )
    resp = client.chat.completions.create(
        model=TEXT_MODEL,
        messages=messages,
        temperature=0.2,
        max_tokens=1024,
    )
    return resp.choices[0].message.content


def ask_groq_vision(client: Groq, image_b64: str, mime_type: str, question: str) -> str:
    resp = client.chat.completions.create(
        model=VISION_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": question},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime_type};base64,{image_b64}"},
                    },
                ],
            }
        ],
        temperature=0.2,
        max_tokens=1024,
    )
    return resp.choices[0].message.content


# --------------------------------------------------------------------------
# Session state init
# --------------------------------------------------------------------------
defaults = {
    "doc_type": None,       # "pdf" or "image"
    "chunks": [],
    "faiss_index": None,
    "image_b64": None,
    "image_mime": None,
    "chat_history": [],     # list of {"role": ..., "content": ...}
    "current_file_name": None,
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Settings")
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        value=os.environ.get("GROQ_API_KEY", ""),
        help="Get a free key at console.groq.com",
    )
    st.caption(f"Text model: `{TEXT_MODEL}`")
    st.caption(f"Vision model: `{VISION_MODEL}`")

    if st.button("🗑️ Clear document & chat"):
        for key, value in defaults.items():
            st.session_state[key] = value
        st.rerun()

# --------------------------------------------------------------------------
# Main UI
# --------------------------------------------------------------------------
st.title("📄 Doc & Image Q&A")
st.write("Upload a PDF or an image, then ask questions about it below.")

uploaded_file = st.file_uploader(
    "Upload a PDF or image",
    type=["pdf", "png", "jpg", "jpeg", "webp"],
)

if uploaded_file is not None and uploaded_file.name != st.session_state["current_file_name"]:
    # New file uploaded — reset chat and process it
    st.session_state["chat_history"] = []
    st.session_state["current_file_name"] = uploaded_file.name
    file_bytes = uploaded_file.read()

    if uploaded_file.type == "application/pdf":
        with st.spinner("Extracting and indexing PDF text..."):
            text = extract_pdf_text(file_bytes)
            if not text.strip():
                st.error(
                    "No extractable text found in this PDF. "
                    "It may be a scanned/image-only PDF — try uploading it as an image instead."
                )
            else:
                embedder = load_embedder()
                chunks = chunk_text(text)
                index = build_faiss_index(chunks, embedder)
                st.session_state["doc_type"] = "pdf"
                st.session_state["chunks"] = chunks
                st.session_state["faiss_index"] = index
                st.success(f"PDF processed: {len(chunks)} chunks indexed.")
    else:
        img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_b64 = base64.b64encode(buffered.getvalue()).decode()
        st.session_state["doc_type"] = "image"
        st.session_state["image_b64"] = img_b64
        st.session_state["image_mime"] = "image/png"
        st.success("Image ready. Ask a question below.")

# Preview of current doc
if st.session_state["doc_type"] == "image" and st.session_state["image_b64"]:
    st.image(
        base64.b64decode(st.session_state["image_b64"]),
        caption=st.session_state["current_file_name"],
        use_container_width=True,
    )
elif st.session_state["doc_type"] == "pdf":
    st.info(f"📄 **{st.session_state['current_file_name']}** — ready for questions.")

st.divider()

# --------------------------------------------------------------------------
# Chat interface
# --------------------------------------------------------------------------
for msg in st.session_state["chat_history"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input("Ask a question about the uploaded document/image...")

if question:
    if not api_key:
        st.error("Please enter your Groq API key in the sidebar first.")
    elif st.session_state["doc_type"] is None:
        st.error("Please upload a PDF or image first.")
    else:
        st.session_state["chat_history"].append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        client = get_groq_client(api_key)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    if st.session_state["doc_type"] == "pdf":
                        embedder = load_embedder()
                        relevant_chunks = retrieve_chunks(
                            question,
                            st.session_state["chunks"],
                            st.session_state["faiss_index"],
                            embedder,
                        )
                        context = "\n\n---\n\n".join(relevant_chunks)
                        answer = ask_groq_text(
                            client, context, question, st.session_state["chat_history"]
                        )
                    else:
                        answer = ask_groq_vision(
                            client,
                            st.session_state["image_b64"],
                            st.session_state["image_mime"],
                            question,
                        )
                except Exception as e:
                    answer = f"⚠️ Error calling Groq API: {e}"

                st.markdown(answer)

        st.session_state["chat_history"].append({"role": "assistant", "content": answer})