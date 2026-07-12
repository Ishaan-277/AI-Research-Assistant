import os

from .pdf_loader import load_pdf
from .text_splitter import split_text
from .embeddings import create_embeddings
from .vector_store import store_embeddings


def index_pdf(pdf_path):

    pages = load_pdf(pdf_path)

    chunks = split_text(pages)

    embeddings = create_embeddings(chunks)

    filename = os.path.splitext(
        os.path.basename(pdf_path)
    )[0]

    store_embeddings(
        chunks,
        embeddings,
        filename
    )

    print(f"{filename} indexed successfully.")