import streamlit as st
import os

from src.retriever import (
    get_all_papers,
    retrieve,
    retrieve_metadata
)

from src.query_router import route_query
from src.chat import generate_response
from src.index_pdf import index_pdf

st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI Research Assistant")
st.write(
    "Chat with your research papers using Retrieval-Augmented Generation (RAG)."
)

# ======================================================
# SIDEBAR
# ======================================================

with st.sidebar:

    st.header("📂 Research Papers")

    uploaded_files = st.file_uploader(
        "Upload PDF(s)",
        type="pdf",
        accept_multiple_files=True
    )

    if st.button("📥 Index Uploaded PDFs"):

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
                st.info(f"ℹ️ Skipped {skipped} already indexed paper(s).")

            st.rerun()

        else:

            st.warning("Please upload at least one PDF.")

    st.divider()

    st.subheader("Available Papers")

    papers = get_all_papers()

    if len(papers) == 0:

        st.warning("No papers indexed yet.")
        paper = None

    else:

        paper = st.selectbox(
            "Select Paper",
            papers,
            key="paper_selector"
        )

        st.success(f"Selected Paper:\n\n{paper}")

# ======================================================
# CHAT
# ======================================================

st.divider()

st.subheader("💬 Chat")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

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

        with st.spinner("Searching paper..."):

            route = route_query(prompt)

            if route == "metadata":

                results = retrieve_metadata(paper)

            else:

                results = retrieve(
                    prompt,
                    paper
                )

            retrieved_documents = results["documents"]
            retrieved_metadata = results["metadata"]
            retrieved_distances = results["distances"]

            context = ""

            for doc, meta in zip(
                retrieved_documents,
                retrieved_metadata
            ):

                context += f"""
                Source: {meta["paper"]}
                Chunk: {meta["chunk"]}

                {doc}

                ----------------------------------------
"""

            answer = generate_response(
                prompt,
                context,
                retrieved_metadata,
                retrieved_distances,
                stream_terminal=False
            )

        st.markdown(answer)

        with st.expander("📄 Sources Used"):

            for meta, distance in zip(
                retrieved_metadata,
                retrieved_distances
            ):

                st.write(f"**Paper:** {meta['paper']}")
                st.write(f"Chunk: {meta['chunk']}")
                st.write(f"Distance: {distance:.4f}")
                st.divider()

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )