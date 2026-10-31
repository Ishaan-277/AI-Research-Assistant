from .embeddings import create_query_embedding
import chromadb
import re

client = chromadb.PersistentClient(path="data/chroma_db")

collection = client.get_or_create_collection(
    name="research_papers"
)


def retrieve(query, paper_name, n_results=10):
    """Semantic retrieval using BGE-prefixed query embeddings."""

    if collection.count() == 0:
        return {
            "documents": [],
            "metadata": [],
            "distances": []
        }

    query_embedding = create_query_embedding(query)

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=min(max(n_results + 4, 8), 16),
        where={
            "paper": paper_name
        }
    )

    documents = results["documents"][0]
    metadata = results["metadatas"][0]
    distances = results["distances"][0]

    candidates = list(zip(documents, metadata, distances))

    if not candidates:
        return {
            "documents": [],
            "metadata": [],
            "distances": []
        }

    best_distance = candidates[0][2]
    query_terms = _tokenize(query)

    scored_candidates = []

    for document, meta, distance in candidates:
        overlap = _token_overlap(query_terms, document)
        scored_candidates.append((document, meta, distance, overlap))

    filtered_candidates = [
        candidate
        for candidate in scored_candidates
        if candidate[3] > 0 or candidate[2] <= best_distance + 0.18
    ]

    if not filtered_candidates:
        filtered_candidates = scored_candidates

    filtered_candidates.sort(key=lambda item: (-item[3], item[2]))
    filtered_candidates = filtered_candidates[:n_results]

    return {
        "documents": [item[0] for item in filtered_candidates],
        "metadata": [item[1] for item in filtered_candidates],
        "distances": [item[2] for item in filtered_candidates]
    }


def retrieve_metadata(paper_name, query=None, n_results=6):
    """Retrieve the best front-matter chunks for metadata queries."""

    where_clause = {
        "paper": paper_name,
        "is_front_matter": True
    }

    if query and collection.count() > 0:
        try:
            query_embedding = create_query_embedding(query)

            results = collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=n_results,
                where=where_clause
            )

            return {
                "documents": results["documents"][0],
                "metadata": results["metadatas"][0],
                "distances": results["distances"][0]
            }

        except Exception:
            pass

    try:
        results = collection.get(where=where_clause)
    except Exception:
        results = collection.get(
            where={
                "paper": paper_name
            }
        )

    combined = list(
        zip(
            results["documents"],
            results["metadatas"]
        )
    )

    # Sort by page and chunk number
    combined.sort(
        key=lambda x: (x[1].get("page_start", x[1].get("page", 0)), x[1]["chunk"])
    )

    combined = combined[:n_results]

    return {
        "documents": [x[0] for x in combined],
        "metadata": [x[1] for x in combined],
        "distances": [0.0] * len(combined)
    }


def get_all_papers():
    """Get a list of all distinct paper names in the database."""

    results = collection.get()

    papers = []

    for meta in results["metadatas"]:

        if meta["paper"] not in papers:
            papers.append(meta["paper"])

    return papers


def _tokenize(text):
    tokens = re.findall(r"[a-z0-9]+", text.lower())

    stop_words = {
        "the", "and", "for", "with", "that", "this", "from", "into",
        "what", "which", "when", "where", "how", "why", "are", "was",
        "were", "does", "do", "did", "can", "could", "would", "should",
        "about", "paper", "document", "research"
    }

    return {
        token
        for token in tokens
        if len(token) > 2 and token not in stop_words
    }


def _token_overlap(query_terms, document):
    if not query_terms:
        return 0

    document_terms = _tokenize(document)

    return len(query_terms.intersection(document_terms))