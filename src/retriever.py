from sentence_transformers import SentenceTransformer
import chromadb

client = chromadb.PersistentClient(path="data/chroma_db")

collection = client.get_or_create_collection(
    name="research_papers"
)

embedding_model = SentenceTransformer("BAAI/bge-base-en-v1.5")

def retrieve(query, paper_name, n_results=5):

    query_embedding = embedding_model.encode(query)

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=n_results,
        where={
            "paper": paper_name
        }
    )

    return {
        "documents": results["documents"][0],
        "metadata": results["metadatas"][0],
        "distances": results["distances"][0]
    }


def retrieve_metadata(paper_name):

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

    # Sort by chunk number
    combined.sort(
        key=lambda x: x[1]["chunk"]
    )

    # Keep first 5 chunks (title + abstract + introduction + conclusion + future work)
    combined = combined[:5]

    return {
        "documents": [x[0] for x in combined],
        "metadata": [x[1] for x in combined],
        "distances": [0.0] * len(combined)
    }


def get_all_papers():

    results = collection.get()

    papers = []

    for meta in results["metadatas"]:

        if meta["paper"] not in papers:
            papers.append(meta["paper"])

    return papers