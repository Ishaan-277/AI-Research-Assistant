import chromadb

client = chromadb.PersistentClient(path="data/chroma_db")

collection = client.get_or_create_collection(
    name="research_papers"
)


def store_embeddings(chunks, embeddings, filename):

    ids = []
    metadata = []

    for i in range(len(chunks)):
        ids.append(f"{filename}_{i}")
        metadata.append(
        {
            "paper": filename,
            "chunk": i
        }
        )

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings.tolist(),
        metadatas=metadata
    )   
    
