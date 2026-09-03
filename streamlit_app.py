import html
import streamlit as st
import os

from src.retriever import (
    get_all_papers,
    retrieve,
    retrieve_metadata,
    collection
)

from src.query_router import route_query
from src.chat import generate_response
from src.index_pdf import index_pdf
from src.multi_query import generate_search_queries
from src.reranker import rerank

# ======================================================
# PAGE CONFIG
# ======================================================

st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ======================================================
# PREMIUM CUSTOM CSS
# ======================================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ===== GLOBAL ===== */
    .stApp {
        font-family: 'Inter', sans-serif;
        background: linear-gradient(160deg, #0a0a1a 0%, #111128 25%, #0f1a3a 50%, #0d1f4a 75%, #091235 100%);
    }

    html, body, [data-testid="stAppViewContainer"] {
        color: #c8c8e6;
    }

    header[data-testid="stHeader"] {
        background: rgba(10, 10, 26, 0.8) !important;
        backdrop-filter: blur(20px);
        border-bottom: 1px solid rgba(99, 102, 241, 0.08);
    }

    /* ===== SIDEBAR ===== */
    section[data-testid="stSidebar"] {
        background: rgba(12, 12, 30, 0.92) !important;
        backdrop-filter: blur(25px);
        border-right: 1px solid rgba(99, 102, 241, 0.08);
    }

    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
        color: #d0d0f0 !important;
    }

    /* ===== HERO HEADER ===== */
    .hero-container {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.08), rgba(139, 92, 246, 0.06), rgba(59, 130, 246, 0.05));
        border: 1px solid rgba(99, 102, 241, 0.12);
        border-radius: 24px;
        padding: 3rem 2.5rem 2.5rem;
        margin-bottom: 2rem;
        text-align: center;
        position: relative;
        overflow: hidden;
    }

    .hero-container::before {
        content: '';
        position: absolute;
        top: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 60%;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(99, 102, 241, 0.5), transparent);
    }

    .hero-title {
        font-size: 2.6rem;
        font-weight: 800;
        background: linear-gradient(135deg, #818cf8 0%, #a78bfa 40%, #c084fc 70%, #e879f9 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 0.6rem 0;
        letter-spacing: -0.03em;
        line-height: 1.2;
    }

    .hero-subtitle {
        color: rgba(180, 180, 210, 0.65);
        font-size: 1rem;
        font-weight: 300;
        max-width: 650px;
        margin: 0 auto;
        line-height: 1.6;
    }

    /* ===== STATS BAR ===== */
    .stats-row {
        display: flex;
        gap: 1rem;
        justify-content: center;
        margin-top: 1.8rem;
        flex-wrap: wrap;
    }

    .stat-card {
        background: rgba(99, 102, 241, 0.06);
        border: 1px solid rgba(99, 102, 241, 0.12);
        border-radius: 14px;
        padding: 0.8rem 1.4rem;
        text-align: center;
        min-width: 120px;
        transition: all 0.3s ease;
    }

    .stat-card:hover {
        border-color: rgba(99, 102, 241, 0.3);
        background: rgba(99, 102, 241, 0.1);
        transform: translateY(-2px);
    }

    .stat-number {
        font-size: 1.5rem;
        font-weight: 700;
        color: #818cf8;
        line-height: 1.2;
    }

    .stat-label {
        font-size: 0.68rem;
        color: rgba(180, 180, 210, 0.45);
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-top: 0.2rem;
    }

    /* ===== CHAT MESSAGES ===== */
    [data-testid="stChatMessage"] {
        background: rgba(15, 15, 40, 0.5) !important;
        border: 1px solid rgba(255, 255, 255, 0.04) !important;
        border-radius: 18px !important;
        backdrop-filter: blur(10px);
        margin-bottom: 0.8rem;
    }

    /* ===== SOURCE CARDS ===== */
    .source-card {
        background: linear-gradient(135deg, rgba(25, 25, 55, 0.9), rgba(35, 35, 70, 0.7));
        border: 1px solid rgba(99, 102, 241, 0.1);
        border-radius: 16px;
        padding: 1.2rem 1.4rem;
        margin-bottom: 0.7rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }

    .source-card:hover {
        border-color: rgba(99, 102, 241, 0.35);
        transform: translateY(-3px);
        box-shadow: 0 12px 30px rgba(99, 102, 241, 0.08);
    }

    .source-paper {
        font-weight: 600;
        color: #a78bfa;
        font-size: 0.92rem;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }

    .source-details {
        display: flex;
        gap: 0.8rem;
        flex-wrap: wrap;
        align-items: center;
    }

    .source-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.3rem;
        font-size: 0.72rem;
        font-weight: 500;
        padding: 0.2rem 0.65rem;
        border-radius: 20px;
    }

    .badge-chunk {
        background: rgba(99, 102, 241, 0.12);
        color: #818cf8;
        border: 1px solid rgba(99, 102, 241, 0.2);
    }

    .badge-page {
        background: rgba(34, 197, 94, 0.1);
        color: #4ade80;
        border: 1px solid rgba(34, 197, 94, 0.2);
    }

    .badge-distance {
        background: rgba(251, 191, 36, 0.1);
        color: #fbbf24;
        border: 1px solid rgba(251, 191, 36, 0.2);
    }

    .badge-score {
        background: rgba(236, 72, 153, 0.1);
        color: #f472b6;
        border: 1px solid rgba(236, 72, 153, 0.2);
    }

    /* ===== BUTTONS ===== */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important;
        border: none !important;
        border-radius: 14px !important;
        font-weight: 600 !important;
        padding: 0.65rem 1.5rem !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.9rem !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        letter-spacing: 0.01em !important;
    }

    .stButton > button:hover {
        box-shadow: 0 10px 30px rgba(99, 102, 241, 0.25) !important;
        transform: translateY(-2px) !important;
    }

    .stButton > button:active {
        transform: translateY(0px) !important;
    }

    /* ===== SELECT BOX ===== */
    .stSelectbox [data-baseweb="select"] {
        background: rgba(15, 15, 40, 0.6) !important;
        border-color: rgba(99, 102, 241, 0.15) !important;
        border-radius: 12px !important;
    }

    /* ===== FILE UPLOADER ===== */
    [data-testid="stFileUploader"] {
        border-radius: 16px !important;
    }

    [data-testid="stFileUploader"] section {
        background: rgba(99, 102, 241, 0.04) !important;
        border: 2px dashed rgba(99, 102, 241, 0.18) !important;
        border-radius: 16px !important;
        padding: 1.5rem !important;
    }

    /* ===== EXPANDER ===== */
    [data-testid="stExpander"] {
        background: rgba(15, 15, 40, 0.4) !important;
        border: 1px solid rgba(99, 102, 241, 0.1) !important;
        border-radius: 16px !important;
    }

    /* ===== DIVIDER ===== */
    hr {
        border-color: rgba(99, 102, 241, 0.08) !important;
    }

    /* ===== CHAT INPUT ===== */
    [data-testid="stChatInput"] {
        background: transparent !important;
    }

    [data-testid="stChatInput"] textarea {
        background: rgba(15, 15, 40, 0.6) !important;
        border: 1px solid rgba(99, 102, 241, 0.15) !important;
        border-radius: 16px !important;
        color: #d0d0f0 !important;
        font-family: 'Inter', sans-serif !important;
    }

    [data-testid="stChatInput"] textarea:focus {
        border-color: rgba(99, 102, 241, 0.4) !important;
        box-shadow: 0 0 20px rgba(99, 102, 241, 0.1) !important;
    }

    /* ===== ALERTS ===== */
    .stAlert {
        border-radius: 14px !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
    }

    /* ===== PROGRESS BAR ===== */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #6366f1, #8b5cf6, #a78bfa) !important;
        border-radius: 10px !important;
    }

    /* ===== PAPER CHIP ===== */
    .paper-chip {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.06), rgba(139, 92, 246, 0.04));
        border: 1px solid rgba(99, 102, 241, 0.1);
        border-radius: 12px;
        padding: 0.65rem 0.9rem;
        margin-bottom: 0.45rem;
        font-size: 0.82rem;
        color: #b4b4d8;
        transition: all 0.2s ease;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .paper-chip.active {
        border-color: rgba(99, 102, 241, 0.35);
        background: rgba(99, 102, 241, 0.12);
        color: #c4b5fd;
    }

    .paper-chip:hover {
        border-color: rgba(99, 102, 241, 0.3);
    }

    /* ===== ROUTE INDICATOR ===== */
    .route-indicator {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 0.2rem 0.6rem;
        border-radius: 20px;
        margin-bottom: 0.5rem;
    }

    .route-semantic {
        background: rgba(99, 102, 241, 0.12);
        color: #818cf8;
        border: 1px solid rgba(99, 102, 241, 0.25);
    }

    .route-metadata {
        background: rgba(34, 197, 94, 0.1);
        color: #4ade80;
        border: 1px solid rgba(34, 197, 94, 0.25);
    }

    /* ===== FOOTER ===== */
    .sidebar-footer {
        color: rgba(180, 180, 210, 0.3);
        font-size: 0.7rem;
        text-align: center;
        padding: 1rem 0;
        border-top: 1px solid rgba(99, 102, 241, 0.06);
        margin-top: 1rem;
    }

    /* ===== ANSWER SHELL ===== */
    .answer-shell {
        background: linear-gradient(135deg, rgba(18, 18, 48, 0.92), rgba(12, 17, 42, 0.88));
        border: 1px solid rgba(99, 102, 241, 0.12);
        border-radius: 22px;
        padding: 1.15rem 1.25rem;
        box-shadow: 0 20px 50px rgba(6, 8, 24, 0.28);
        line-height: 1.7;
    }

    .answer-shell p {
        color: #d7d8f3;
        margin-bottom: 0;
    }

    .evidence-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        margin-bottom: 0.85rem;
        flex-wrap: wrap;
    }

    .evidence-title {
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.14em;
        color: rgba(180, 180, 210, 0.55);
        font-weight: 700;
    }

    .evidence-subtitle {
        font-size: 0.82rem;
        color: rgba(180, 180, 210, 0.45);
    }

    .mini-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.3rem 0.7rem;
        border-radius: 999px;
        font-size: 0.7rem;
        font-weight: 600;
        border: 1px solid rgba(99, 102, 241, 0.16);
        background: rgba(99, 102, 241, 0.08);
        color: #c7d2fe;
    }

    .mini-pill.soft {
        background: rgba(34, 197, 94, 0.08);
        border-color: rgba(34, 197, 94, 0.16);
        color: #86efac;
    }

    /* ===== SCROLLBAR ===== */
    ::-webkit-scrollbar {
        width: 6px;
    }
    ::-webkit-scrollbar-track {
        background: rgba(10, 10, 26, 0.5);
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(99, 102, 241, 0.2);
        border-radius: 10px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(99, 102, 241, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# ======================================================
# SIDEBAR
# ======================================================

with st.sidebar:

    st.markdown("### 🔬 Upload Papers")

    uploaded_files = st.file_uploader(
        "Upload PDF(s)",
        type="pdf",
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

    if st.button("📥 Index Uploaded PDFs", use_container_width=True):

        if uploaded_files:

            os.makedirs("data/raw", exist_ok=True)

            papers = get_all_papers()

            indexed = 0
            skipped = 0

            progress = st.progress(0)

            total = len(uploaded_files)

            for i, uploaded_file in enumerate(uploaded_files):

                save_path = os.path.join(
                    "data/raw",
                    uploaded_file.name
                )

                with open(save_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                filename = os.path.splitext(
                    uploaded_file.name
                )[0]

                if filename not in papers:

                    with st.spinner(f"Indexing {filename}..."):

                        index_pdf(save_path)

                    indexed += 1

                else:

                    skipped += 1

                progress.progress((i + 1) / total)

            if indexed:
                st.success(f"✅ Indexed {indexed} paper(s).")

            if skipped:
                st.info(f"ℹ️ Skipped {skipped} already indexed.")

            st.rerun()

        else:

            st.warning("Please upload at least one PDF.")

    st.divider()

    st.markdown("### 📚 Your Library")

    papers = get_all_papers()

    if len(papers) == 0:

        st.info("No papers indexed yet. Upload PDFs above to get started.")
        paper = None

    else:

        paper = st.selectbox(
            "Select Paper",
            papers,
            key="paper_selector",
            label_visibility="collapsed"
        )

        for p in papers:
            if p == paper:
                st.markdown(
                    f'<div class="paper-chip active">📄 <strong>{p}</strong></div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f'<div class="paper-chip">📄 {p}</div>',
                    unsafe_allow_html=True
                )

    st.markdown(
        '<div class="sidebar-footer">'
        'RAG Pipeline • Qwen 3 8B • ChromaDB<br>'
        'BGE Embeddings • Cross-Encoder Reranking'
        '</div>',
        unsafe_allow_html=True
    )

# ======================================================
# HERO HEADER
# ======================================================

total_chunks = collection.count()
num_papers = len(papers) if papers else 0

st.markdown(f"""
<div class="hero-container">
    <div class="hero-title">🔬 AI Research Assistant</div>
    <p class="hero-subtitle">
        Upload research papers and ask questions. Get accurate, source-backed answers
        powered by multi-query retrieval, cross-encoder reranking, and local LLM inference.
    </p>
    <div class="stats-row">
        <div class="stat-card">
            <div class="stat-number">{num_papers}</div>
            <div class="stat-label">Papers</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">{total_chunks}</div>
            <div class="stat-label">Chunks</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">Qwen 3</div>
            <div class="stat-label">LLM</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">BGE v1.5</div>
            <div class="stat-label">Embeddings</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ======================================================
# CHAT INTERFACE
# ======================================================


def format_page_range(meta):

    start_page = meta.get("page_start", meta.get("page"))
    end_page = meta.get("page_end", meta.get("page"))

    if start_page is None:
        return "Unknown"

    if start_page == end_page:
        return f"Page {start_page}"

    return f"Pages {start_page}-{end_page}"


def render_sources(sources, title="Evidence"):

    if not sources:
        st.info("No sources were returned for this answer.")
        return

    with st.expander(f"📄 {title}", expanded=False):

        st.markdown(
            '<div class="evidence-header">'
            '<div class="evidence-title">Retrieved context</div>'
            f'<div class="evidence-subtitle">{len(sources)} supporting chunk(s)</div>'
            '</div>',
            unsafe_allow_html=True
        )

        for src in sources:

            paper_text = html.escape(str(src["paper"]))
            chunk_text = html.escape(str(src["chunk"]))

            score_html = (
                f'<span class="source-badge badge-score">⚡ {src["rerank_score"]}</span>'
                if "rerank_score" in src else ""
            )
            page_html = f'<span class="source-badge badge-page">📄 {format_page_range(src)}</span>'

            st.markdown(
                f'<div class="source-card">'
                f'<div class="source-paper">📚 {paper_text}</div>'
                f'<div class="source-details">'
                f'<span class="source-badge badge-chunk">Chunk {chunk_text}</span>'
                f'{page_html}'
                f'<span class="source-badge badge-distance">Dist {src["distance"]:.4f}</span>'
                f'{score_html}'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True
            )

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        if message["role"] == "assistant":
            st.markdown(
                f'<div class="answer-shell">{message["content"]}</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(message["content"])

        if "sources" in message and message["sources"]:
            render_sources(message["sources"])

prompt = st.chat_input(
    "Ask a question about the selected paper...",
    disabled=(paper is None)
)

if prompt and paper:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("🔍 Analyzing your question..."):

            route = route_query(prompt)

        if route == "metadata":

            st.markdown(
                '<span class="route-indicator route-metadata">📋 Metadata Query</span>',
                unsafe_allow_html=True
            )

            with st.spinner("📋 Retrieving paper metadata..."):
                results = retrieve_metadata(paper, query=prompt)

        else:

            st.markdown(
                '<span class="route-indicator route-semantic">🔍 Semantic Search</span>',
                unsafe_allow_html=True
            )

            with st.spinner("🧠 Expanding search queries..."):
                queries = generate_search_queries(prompt)

            with st.spinner(f"🔎 Searching across {len(queries)} query variations..."):

                all_documents = []
                all_metadata = []
                all_distances = []

                for q in queries:
                    result = retrieve(q, paper)
                    all_documents.extend(result["documents"])
                    all_metadata.extend(result["metadata"])
                    all_distances.extend(result["distances"])

                # Deduplicate
                seen = set()
                documents = []
                metadata = []
                distances = []

                for doc, meta, dist in zip(
                    all_documents,
                    all_metadata,
                    all_distances
                ):
                    key = (meta["paper"], meta["chunk"])
                    if key not in seen:
                        seen.add(key)
                        documents.append(doc)
                        metadata.append(meta)
                        distances.append(dist)

            with st.spinner("⚡ Reranking for relevance..."):
                results = rerank(
                    prompt,
                    documents,
                    metadata,
                    distances,
                    top_k=5
                )

        retrieved_documents = results["documents"]
        retrieved_metadata = results["metadata"]
        retrieved_distances = results["distances"]

        context = ""

        for doc, meta in zip(
            retrieved_documents,
            retrieved_metadata
        ):
            page_start = meta.get("page_start", meta.get("page"))
            page_end = meta.get("page_end", meta.get("page"))

            if page_start is None:
                page_info = ""
            elif page_start == page_end:
                page_info = f"Page: {page_start}"
            else:
                page_info = f"Pages: {page_start}-{page_end}"

            context += f"""
            Source: {meta["paper"]}
            Chunk: {meta["chunk"]}
            {page_info}

            {doc}

            ----------------------------------------
"""

        with st.spinner("💬 Generating answer..."):
            answer = generate_response(
                prompt,
                context,
                retrieved_metadata,
                retrieved_distances,
                stream_terminal=False
            )

        st.markdown(
            f'<div class="answer-shell">{html.escape(answer).replace("\n", "<br>")}</div>',
            unsafe_allow_html=True
        )

        # Build source display data
        sources = []
        for i, (meta, distance) in enumerate(
            zip(retrieved_metadata, retrieved_distances)
        ):
            src = {
                "paper": meta["paper"],
                "chunk": meta["chunk"],
                "distance": distance
            }
            if "page_start" in meta:
                src["page_start"] = meta["page_start"]
            if "page_end" in meta:
                src["page_end"] = meta["page_end"]
            elif "page" in meta:
                src["page_start"] = meta["page"]
                src["page_end"] = meta["page"]
            if "rerank_scores" in results:
                src["rerank_score"] = f"{results['rerank_scores'][i]:.4f}"
            sources.append(src)

        render_sources(sources, title="View Sources")

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "sources": sources
        }
    )