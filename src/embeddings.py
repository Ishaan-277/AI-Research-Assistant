from sentence_transformers import SentenceTransformer

embedding_model = SentenceTransformer("BAAI/bge-base-en-v1.5")


def create_embeddings(chunks):

    embeddings = embedding_model.encode(chunks)

    return embeddings