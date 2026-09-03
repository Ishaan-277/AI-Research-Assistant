from sentence_transformers import CrossEncoder

reranker_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank(query, documents, metadata, distances, top_k=5):
    """Rerank retrieved chunks using a cross-encoder for higher relevance."""

    if not documents:
        return {
            "documents": [],
            "metadata": [],
            "distances": [],
            "rerank_scores": []
        }

    pairs = [(query, doc) for doc in documents]

    scores = reranker_model.predict(pairs)

    combined = list(
        zip(documents, metadata, distances, scores.tolist())
    )

    # Sort by cross-encoder score (higher = more relevant)
    combined.sort(key=lambda x: x[3], reverse=True)

    combined = combined[:top_k]

    return {
        "documents": [x[0] for x in combined],
        "metadata": [x[1] for x in combined],
        "distances": [x[2] for x in combined],
        "rerank_scores": [float(x[3]) for x in combined]
    }
