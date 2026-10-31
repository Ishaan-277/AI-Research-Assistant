# 📚 AI Research Assistant

An AI-powered **Retrieval-Augmented Generation (RAG)** application that enables users to upload multiple research papers and interact with them using natural language. The assistant retrieves the most relevant sections from the selected paper, reranks them using a cross-encoder for high precision, and streams accurate, evidence-backed answers using a local Large Language Model.

---

## 🚀 Key Features

- 📄 **Multi-PDF Upload & Indexing**: Upload and index multiple research papers with page-aware extraction.
- 🧹 **Text Cleaning & Normalization**: Automatically repairs PDF hyphenation breaks and collapses whitespace using PyMuPDF.
- 📐 **Page-Aware Chunking**: Tracks exact page numbers and page ranges for every chunk with recursive character splitting.
- 🔍 **Dense Semantic Retrieval**: Powered by `BAAI/bge-base-en-v1.5` embeddings with asymmetric query-specific instruction prefixes.
- ⚡ **Zero-Latency Query Routing**: Instant deterministic classification between metadata queries (author, title, date, abstract) and deep semantic queries (concepts, formulas, methods).
- 🎯 **Cross-Encoder Reranking**: Integrates `cross-encoder/ms-marco-MiniLM-L-6-v2` to rerank retrieved candidates for top relevance scores.
- 🌊 **Real-Time Token Streaming**: Answers stream live to the user in real time via `st.write_stream` with immediate visual feedback.
- 🏷️ **Rich Evidence Attribution**: Expandable source cards display chunk IDs, page numbers/ranges, vector distances, and rerank scores.
- 🎨 **Modern Dark UI**: Glassmorphic theme built with Streamlit and styled with Inter typography.
- 🔒 **100% Local Inference**: Runs locally using Ollama (`qwen3:8b`) and local vector storage without data leakage.

---

# 🖼️ Application Preview

## Home Page
![Home](assets/home.png)

---

## Upload & Index PDFs
![Upload](assets/Indexing_pdf.png)

---

## Ask Questions
![Chat](assets/Thinking.png)

---

## Answer with Retrieved Sources
![Sources](assets/output.png)

---

# 🏗️ System Architecture

```
                                      User
                                       │
                                       ▼
                              Streamlit Interface
                                       │
                         ┌─────────────┴─────────────┐
                         ▼                           ▼
                  Upload & Index PDFs           Ask Question
                         │                           │
                         ▼                           ▼
                     PyMuPDF                    Fast Query Router
                   (PDF Loader)                      │
                         │                     ┌─────┴─────┐
                         ▼                     │           │
                   Text Splitter            Metadata    Semantic
                (Page-Aware Chunks)         Retrieval   Retrieval
                         │                     │           │
                         ▼                     │     BGE Embeddings
                  Embedding Model              │    (Query Prefix)
              (BAAI/bge-base-en-v1.5)          │           │
                         │                     │           ▼
                         ▼                     │       ChromaDB
                ChromaDB Vector Store          │     Vector Search
                         │                     │           │
                         └──────────────┬──────┘           ▼
                                        │          Cross-Encoder Reranker
                                        │       (ms-marco-MiniLM-L-6-v2)
                                        │                  │
                                        ▼                  ▼
                                     Context Builder & Prompt
                                                │
                                                ▼
                                       Qwen 3 (Ollama)
                                    (Real-Time Streaming)
                                                │
                                                ▼
                                    Evidence-Backed Answer
```

---

# ⚙️ Tech Stack

### Frontend & UI
- **Streamlit** (Custom Glassmorphic Dark UI, live streaming with `st.write_stream`)

### Embeddings & Vector Storage
- **BAAI/bge-base-en-v1.5** (Sentence-Transformers)
- **ChromaDB** (Persistent vector store)

### Reranking
- **Cross-Encoder** (`cross-encoder/ms-marco-MiniLM-L-6-v2`)

### Local LLM Inference
- **Ollama** (`qwen3:8b`)

### Document Processing & Orchestration
- **PyMuPDF** (`fitz`) for fast, page-aware PDF parsing
- **LangChain Core** & **LangChain Text Splitters**
- **LangChain Ollama**

---

# 📂 Project Structure

```
AI-Research-Assistant
│
├── assets/                  # Application screenshots
├── data/
│   ├── raw/                 # Uploaded PDF research papers
│   └── chroma_db/           # Persistent ChromaDB vector database
├── src/
│   ├── chat.py              # Response generation & real-time token streaming
│   ├── embeddings.py        # BGE v1.5 document & query prefix encoding
│   ├── index_pdf.py         # End-to-end indexing pipeline
│   ├── llm.py               # Local Ollama LLM initialization & tuning
│   ├── multi_query.py       # Query expansion & query preparation
│   ├── pdf_loader.py        # PyMuPDF loader with page tracking & text cleaning
│   ├── prompts.py           # Grounded RAG system prompt
│   ├── query_router.py      # Fast deterministic query router (metadata vs semantic)
│   ├── reranker.py          # Cross-Encoder candidate reranker
│   ├── retriever.py         # Vector retrieval & front-matter metadata retrieval
│   ├── text_splitter.py     # Page-aware recursive text splitter
│   └── vector_store.py      # ChromaDB storage & metadata schema
│
├── app.py                   # Terminal / CLI interactive interface
├── streamlit_app.py         # Full-featured Streamlit web application
├── index.py                 # Batch PDF indexing utility script
├── requirements.txt         # Project dependencies
└── README.md                # Project documentation
```

---

# 🛠️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/Ishaan-277/AI-Research-Assistant.git
cd AI-Research-Assistant
```

### 2. Create and activate a virtual environment

#### Windows
```bash
python -m venv venv
.\venv\Scripts\activate
```

#### macOS / Linux
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama and pull the model

Download Ollama from [ollama.com](https://ollama.com), then pull the model:

```bash
ollama pull qwen3:8b
```

### 5. Launch the application

```bash
streamlit run streamlit_app.py
```

Or run the interactive CLI interface:

```bash
python app.py
```

---

# 💡 How It Works

1. **Upload & Clean**: Research papers are loaded via PyMuPDF. Words broken by hyphenated line-breaks are reconstructed and extra whitespace is normalized.
2. **Page-Aware Chunking**: Text is split recursively (1500 chars with 300 overlap) while maintaining precise page start and page end numbers.
3. **Dense Vector Embeddings**: Chunks are embedded using `BAAI/bge-base-en-v1.5` and stored in ChromaDB alongside rich metadata (paper, chunk, page range, front matter flag).
4. **Instant Query Routing**: Queries are classified in 0ms into metadata queries (authors, title, dates, abstract) or semantic queries (concepts, explanations).
5. **Retrieval & Cross-Encoder Reranking**: For semantic queries, BGE asymmetric prefixed queries retrieve candidate chunks from ChromaDB, which are then reranked by the cross-encoder for precision.
6. **Streaming Answer Generation**: The grounded prompt and context are passed to Qwen 3, streaming the response live to the UI with citations and evidence cards.

---

# 🔮 Future Improvements

- Hybrid Search combining BM25 keyword matching with dense vector search
- Multi-paper comparative analysis across the library
- Chat history persistence and session export (Markdown / PDF)
- Automatic executive summaries generated upon paper indexing

---

# 👨‍💻 Author

**Ishaan Awasthi**

- GitHub: [https://github.com/Ishaan-277](https://github.com/Ishaan-277)
- LinkedIn: [https://www.linkedin.com/in/ishaan-awasthi-4134a2373](https://www.linkedin.com/in/ishaan-awasthi-4134a2373)

---

## ⭐ If you found this project helpful, please give it a star!
