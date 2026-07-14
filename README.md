<div align="center">

# 📄 AskMyDoc

### Upload a PDF or image. Ask it anything. Get instant answers.

A lightweight RAG-powered Q&A app built with **Streamlit** and **Groq's** blazing-fast LLM inference — no OpenAI key required.

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://askmydoc-mpitacuwscfkgeyuts9vyf.streamlit.app/)

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge&logoColor=white)](https://groq.com/)
[![FAISS](https://img.shields.io/badge/FAISS-4285F4?style=for-the-badge&logo=meta&logoColor=white)](https://github.com/facebookresearch/faiss)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](#license)

### 🚀 [**Try it live →**](https://askmydoc-mpitacuwscfkgeyuts9vyf.streamlit.app/)

</div>

---

## ✨ What is this?

**AskMyDoc** turns any PDF or image into something you can have a conversation with. Drop in a research paper, a scanned invoice, a screenshot, or a chart — then just ask questions about it in plain English, and get answers grounded in the actual content.

No manual reading. No ctrl+F. Just ask.

---

## 🎬 How it works

```
┌─────────────┐        ┌──────────────────────┐        ┌────────────────────┐
│  PDF Upload │──────▶ │  Extract → Chunk →    │──────▶ │  FAISS Similarity   │
│             │        │  Embed (local, free)  │        │  Search (top-k)     │
└─────────────┘        └──────────────────────┘        └──────────┬─────────┘
                                                                    │
                                                                    ▼
┌─────────────┐                                          ┌────────────────────┐
│ Image Upload│─────────────────────────────────────────▶│   Groq LLM Answer   │
│             │           (sent directly)                 │  (text or vision)   │
└─────────────┘                                          └────────────────────┘
```

| Input | Pipeline | Model |
|---|---|---|
| 📄 **PDF** | Text extraction (PyMuPDF) → chunking → local embeddings (`sentence-transformers`) → FAISS retrieval → LLM answer | `llama-3.3-70b-versatile` |
| 🖼️ **Image** | Sent directly with your question | `llama-4-scout-17b-16e-instruct` (vision) |

---

## 📁 Supported File Types

AskMyDoc accepts **both document and image uploads** — pick whichever matches what you have:

| Type | Formats | Best for |
|---|---|---|
| 📄 **Documents** | `.pdf` | Reports, research papers, resumes, invoices, contracts, notes |
| 🖼️ **Images** | `.png` `.jpg` `.jpeg` `.webp` | Screenshots, charts, photos, diagrams, handwritten notes |

> 💡 Not sure which to pick? If it has selectable/copyable text, upload it as a **PDF**. If it's a scan, photo, or screenshot, upload it as an **image** — Groq's vision model will read it directly.

---

## 🚀 Features

- 📄 **PDF Q&A** — semantic search over document text, not just keyword matching
- 🖼️ **Image Q&A** — ask about charts, screenshots, photos, diagrams, handwriting, anything visual
- 💬 **Chat interface** — ask follow-up questions, not just one-shot queries
- ⚡ **Groq-powered** — near-instant responses thanks to Groq's LPU inference speed
- 🔒 **Local embeddings** — no extra API cost or latency for the retrieval step
- 🆓 **No OpenAI dependency** — runs entirely on Groq's free tier

---

## 🛠️ Tech Stack

- **Frontend:** Streamlit
- **LLM Inference:** Groq API (Llama 3.3 70B + Llama 4 Scout Vision)
- **PDF Parsing:** PyMuPDF (`fitz`)
- **Embeddings:** `sentence-transformers` (`all-MiniLM-L6-v2`)
- **Vector Search:** FAISS
- **Image Handling:** Pillow

---

## ⚙️ Setup

> 💡 **Just want to try it?** Skip local setup entirely — use the [**live demo**](https://askmydoc-mpitacuwscfkgeyuts9vyf.streamlit.app/) instead. You'll just need your own free Groq API key to paste into the sidebar.

### 1. Clone the repo
```bash
git clone https://github.com/Sahilmore469/AskMyDoc.git
cd AskMyDoc
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get a free Groq API key
Grab one at [console.groq.com](https://console.groq.com) → **API Keys** → **Create API Key**

### 4. Run the app
```bash
streamlit run app.py
```

### 5. Paste your API key
Once the app opens in your browser, paste your Groq API key into the sidebar — or set it as an environment variable beforehand so it auto-fills:

```powershell
$env:GROQ_API_KEY = "your-key-here"     # PowerShell
```
```bash
export GROQ_API_KEY="your-key-here"     # macOS/Linux
```

---

## 📸 Usage

1. Upload a **PDF** or an **image** — see [supported file types](#-supported-file-types) above
2. Wait a moment while it's processed (PDFs get chunked + indexed; images load instantly)
3. Type your question in the chat box
4. Ask follow-ups — the app remembers recent conversation context

---

## ⚠️ Known Limitations

- Scanned/image-only PDFs have no extractable text layer — upload those as an **image** instead
- Only one document is active at a time; uploading a new file resets the chat
- Embedded images/figures *inside* a PDF aren't separately analyzed — only the text layer
- Groq occasionally deprecates model IDs — if you hit a "model not found" error, check [console.groq.com/docs/models](https://console.groq.com/docs/models) and update the model names in `app.py`

---

## 🗺️ Roadmap

- [ ] OCR fallback for scanned PDFs (`pytesseract`)
- [ ] Multi-document support with a switcher
- [ ] Persist indexed documents across sessions
- [ ] Extract + embed images inside PDFs (full multimodal RAG)
- [ ] Export chat history as a report

---

## 📄 License

MIT — free to use, modify, and build on.

---

<div align="center">

Built by [Sahil More](https://github.com/Sahilmore469)

⭐ Star this repo if you found it useful!

</div>
