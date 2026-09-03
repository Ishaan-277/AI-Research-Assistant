import chromadb

client = chromadb.PersistentClient(path="data/chroma_db")

collection = client.get_or_create_collection(
    name="research_papers"
)


def store_embeddings(chunks, embeddings, filename, page_numbers=None, pdf_metadata=None):
    """Store chunks with embeddings and rich metadata in ChromaDB."""

    ids = []
    metadata = []
    documents = []

    total = len(chunks)
    pdf_metadata = pdf_metadata or {}

    def _clean(value):
        if value is None:
            return ""

        return str(value).strip()

    for i in range(total):
        chunk = chunks[i]
        fallback_page = page_numbers[i] if page_numbers and i < len(page_numbers) else 1
        page_start = chunk.get("page_start", fallback_page)
        page_end = chunk.get("page_end", fallback_page)

        ids.append(f"{filename}_{i}")
        documents.append(chunk["text"])
        metadata.append(
        {
            "paper": filename,
            "paper_title": _clean(pdf_metadata.get("title") or chunk.get("paper_title")),
            "paper_author": _clean(pdf_metadata.get("author") or chunk.get("paper_author")),
            "paper_subject": _clean(pdf_metadata.get("subject") or chunk.get("paper_subject")),
            "paper_keywords": _clean(pdf_metadata.get("keywords") or chunk.get("paper_keywords")),
            "chunk": i,
            "page": page_start,
            "page_start": page_start,
            "page_end": page_end,
            "is_front_matter": page_start <= 2,
            "section": "front_matter" if page_start <= 2 else "body",
            "total_chunks": total
        }
        )

    try:
        collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings.tolist(),
        metadatas=metadata
        )
    except Exception:
        collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadata
        )
