from sentence_transformers import SentenceTransformer

embedding_model = SentenceTransformer("BAAI/bge-base-en-v1.5")

BGE_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


def create_embeddings(chunks):
    """Encode document chunks into embeddings (no prefix needed for documents)."""

    embeddings = embedding_model.encode(chunks)

    return embeddings


def create_query_embedding(query):
    """Encode a search query with the BGE instruction prefix for optimal retrieval."""

    prefixed_query = BGE_QUERY_PREFIX + query
    embedding = embedding_model.encode(prefixed_query)

    return embedding