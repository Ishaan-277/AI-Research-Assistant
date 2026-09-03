import os

from .pdf_loader import load_pdf, extract_pdf_metadata
from .text_splitter import split_text
from .embeddings import create_embeddings
from .vector_store import store_embeddings


def index_pdf(pdf_path):
    """Full indexing pipeline: load PDF -> split -> embed -> store."""

    pages = load_pdf(pdf_path)
    pdf_metadata = extract_pdf_metadata(pdf_path)

    chunks_with_pages = split_text(pages)

    chunk_texts = [c["text"] for c in chunks_with_pages]

    embeddings = create_embeddings(chunk_texts)

    filename = os.path.splitext(
        os.path.basename(pdf_path)
    )[0]

    store_embeddings(
        chunks_with_pages,
        embeddings,
        filename,
        [c["page_start"] for c in chunks_with_pages],
        pdf_metadata=pdf_metadata,
    )

    print(f"{filename} indexed successfully. ({len(chunk_texts)} chunks)")