from sentence_transformers import CrossEncoder

reranker_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank(query, documents, metadata, distances, top_k=5):
    """Rerank retrieved chunks using a cross-encoder for higher relevance.
    
    Optimized to cap pairs to top candidates so inference completes in < 0.5s.
    """

    if not documents:
        return {
            "documents": [],
            "metadata": [],
            "distances": [],
            "rerank_scores": []
        }

    # Limit to top 10 candidates to keep reranking lightning-fast (<0.5s)
    candidates = list(zip(documents, metadata, distances))[:10]
    docs_to_rank = [c[0] for c in candidates]
    meta_to_rank = [c[1] for c in candidates]
    dist_to_rank = [c[2] for c in candidates]

    pairs = [(query, doc) for doc in docs_to_rank]
    scores = reranker_model.predict(pairs, batch_size=16, show_progress_bar=False)

    combined = list(
        zip(docs_to_rank, meta_to_rank, dist_to_rank, scores.tolist())
    )

    # Sort by cross-encoder score descending (higher = more relevant)
    combined.sort(key=lambda x: x[3], reverse=True)
    combined = combined[:top_k]

    return {
        "documents": [x[0] for x in combined],
        "metadata": [x[1] for x in combined],
        "distances": [x[2] for x in combined],
        "rerank_scores": [float(x[3]) for x in combined]
    }
