
# 📚 AI Research Assistant

An AI-powered **Retrieval-Augmented Generation (RAG)** application that enables users to upload multiple research papers and interact with them using natural language. The assistant retrieves the most relevant sections from the selected paper and generates accurate, context-aware answers using a local Large Language Model.

---

## 🚀 Features

- 📄 Upload and index multiple research papers (PDF)
- 🔍 Semantic search using dense embeddings
- 🧠 Retrieval-Augmented Generation (RAG)
- 📚 Multi-PDF support with paper selection
- 🏷️ Metadata-aware retrieval for author, title, and abstract queries
- 💬 Interactive Streamlit chat interface
- ⚡ Local inference using Ollama (Qwen)
- 🗂️ ChromaDB vector database for persistent storage
- 🔎 Query routing for metadata vs semantic questions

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
                                               Upload & Index PDFs           Ask Questions
                                                      │                           │
                                                      ▼                           ▼
                                               PDF Loader                  Query Router
                                                      │                     │
                                                      ▼               ┌─────┴─────┐
                                               Text Splitter           │           │
                                                      │           Metadata    Semantic
                                                      ▼           Retrieval   Retrieval
                                               Embedding Model          │           │
                                               (BAAI/bge-base-en-v1.5)  └─────┬─────┘
                                                      │                       ▼
                                                      ▼                 Context Builder
                                               ChromaDB Vector Store         │
                                                      │                      ▼
                                                      └──────────────► Qwen (Ollama)
                                                                             │
                                                                             ▼
                                                                        Final Answer


# ⚙️ Tech Stack

### Frontend

- Streamlit

### Backend

- Python

### LLM

- Ollama
- Qwen 3 8B

### Embedding Model

- BAAI/bge-base-en-v1.5

### Vector Database

- ChromaDB

### Libraries

- LangChain
- Sentence Transformers
- PyPDF
- Streamlit

---

# 📂 Project Structure

```
AI-Research-Assistant
│
├── assets/
├── data/
├── src/
│   ├── chat.py
│   ├── embeddings.py
│   ├── index_pdf.py
│   ├── llm.py
│   ├── pdf_loader.py
│   ├── query_router.py
│   ├── retriever.py
│   ├── text_splitter.py
│   └── vector_store.py
│
├── app.py
├── streamlit_app.py
├── index.py
├── requirements.txt
└── README.md
```

---

# 🛠️ Installation

Clone the repository

```bash
git clone https://github.com/Ishaan-277/AI-Research-Assistant.git

cd AI-Research-Assistant
```

Create a virtual environment

```bash
python -m venv venv
```

Activate it

### Windows

```bash
.\venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Install Ollama and pull the model

```bash
ollama pull qwen3:8b
```

Run the application

```bash
streamlit run streamlit_app.py
```

---

# 💡 How It Works

1. Upload one or more research papers.
2. PDFs are split into smaller chunks.
3. Each chunk is converted into vector embeddings.
4. Embeddings are stored inside ChromaDB.
5. User selects a paper.
6. The query is routed:
   - Metadata queries (author, title, abstract)
   - Semantic queries (concepts, explanations)
7. Relevant chunks are retrieved.
8. Retrieved context is sent to the local LLM.
9. The assistant generates an accurate response with source information.

---

# 🔮 Future Improvements

- Hybrid Search (BM25 + Vector Search)
- Cross-Encoder Reranking
- Page-level citations
- Conversation memory
- Cross-paper comparison
- Research paper summarization
- Deploy on Streamlit Community Cloud or Hugging Face Spaces
- Authentication & user accounts

---

# 📈 Skills Demonstrated

- Retrieval-Augmented Generation (RAG)
- Large Language Models (LLMs)
- Semantic Search
- Vector Databases
- Embedding Models
- LangChain
- Streamlit
- ChromaDB
- PDF Processing
- Information Retrieval
- Python Software Development

---

# 👨‍💻 Author

**Ishaan Awasthi**

- GitHub: https://github.com/Ishaan-277
- LinkedIn: www.linkedin.com/in/ishaan-awasthi-4134a2373

---

## ⭐ If you found this project interesting, consider giving it a star!


