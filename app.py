from src.retriever import (
    retrieve,
    retrieve_metadata,
    collection,
    get_all_papers
)

from src.chat import generate_response
from src.multi_query import generate_search_queries
from src.query_router import route_query
from src.reranker import rerank

print("=" * 50)
print("AI Research Assistant")
print("=" * 50)

print(f"Total chunks in database: {collection.count()}")

# ===========================================
# Select Paper
# ===========================================

papers = get_all_papers()

print("\nAvailable Papers:\n")

for i, paper in enumerate(papers):
    print(f"{i+1}. {paper}")

choice = int(input("\nSelect Paper: "))

selected_paper = papers[choice - 1]

print(f"\nSelected Paper: {selected_paper}")

print("\nType 'exit' to quit.")

# ===========================================
# Chat Loop
# ===========================================

while True:

    query = input("\nYou: ")

    if query.lower() == "exit":
        break

    # ===========================================
    # Decide Retrieval Type
    # ===========================================

    route = route_query(query)

    # ===========================================
    # Metadata Retrieval
    # ===========================================

    if route == "metadata":

        print("\nMetadata query detected.")

        results = retrieve_metadata(selected_paper, query=query)

    # ===========================================
    # Semantic Retrieval
    # ===========================================

    else:

        print("\nSemantic query detected.")

        queries = generate_search_queries(query)

        print("\nGenerated Search Queries:")

        for q in queries:
            print("-", q)

        all_documents = []
        all_metadata = []
        all_distances = []

        for q in queries:

            result = retrieve(
                q,
                selected_paper
            )

            all_documents.extend(result["documents"])
            all_metadata.extend(result["metadata"])
            all_distances.extend(result["distances"])

        # Remove duplicates

        seen = set()

        documents = []
        metadata = []
        distances = []

        for doc, meta, dist in zip(
            all_documents,
            all_metadata,
            all_distances
        ):

            key = (
                meta["paper"],
                meta["chunk"]
            )

            if key not in seen:

                seen.add(key)

                documents.append(doc)
                metadata.append(meta)
                distances.append(dist)

        # Rerank with cross-encoder

        results = rerank(
            query,
            documents,
            metadata,
            distances,
            top_k=5
        )

    # ===========================================
    # Extract Results
    # ===========================================

    retrieved_documents = results["documents"]
    retrieved_metadata = results["metadata"]
    retrieved_distances = results["distances"]

    # ===========================================
    # Debug Output
    # ===========================================

    print("\n========== RAW RETRIEVAL RESULTS ==========\n")

    for i, doc in enumerate(retrieved_documents):

        print("=" * 60)
        print(f"Chunk {i+1}")
        print(f"Distance : {retrieved_distances[i]:.4f}")
        print(f"Paper    : {retrieved_metadata[i]['paper']}")
        print(f"Chunk    : {retrieved_metadata[i]['chunk']}")
        if 'page_start' in retrieved_metadata[i] and 'page_end' in retrieved_metadata[i]:
            if retrieved_metadata[i]['page_start'] == retrieved_metadata[i]['page_end']:
                print(f"Page     : {retrieved_metadata[i]['page_start']}")
            else:
                print(f"Pages    : {retrieved_metadata[i]['page_start']}-{retrieved_metadata[i]['page_end']}")
        elif 'page' in retrieved_metadata[i]:
            print(f"Page     : {retrieved_metadata[i]['page']}")
        if 'rerank_scores' in results:
            print(f"Rerank   : {results['rerank_scores'][i]:.4f}")
        print("\nContent:\n")
        print(doc[:500])

    # ===========================================
    # Build Context
    # ===========================================

    context = ""

    for doc, meta in zip(
        retrieved_documents,
        retrieved_metadata
    ):

        page_info = f"Page: {meta['page']}" if 'page' in meta else ""
        if 'page_start' in meta and 'page_end' in meta:
            if meta['page_start'] == meta['page_end']:
                page_info = f"Page: {meta['page_start']}"
            else:
                page_info = f"Pages: {meta['page_start']}-{meta['page_end']}"

        context += f"""
        Source: {meta["paper"]}
        Chunk: {meta["chunk"]}
        {page_info}

        {doc}

        ----------------------------------------

        """

    # ===========================================
    # Generate Response
    # ===========================================

    generate_response(
        query,
        context,
        retrieved_metadata,
        retrieved_distances
    )