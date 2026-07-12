from .llm import llm


def generate_search_queries(query):

    prompt = f"""
    You are generating search queries for a research paper retrieval system.

    Generate exactly 3 search queries.

    Rules:
    - Never use placeholders like [paper title].
    - Use the user's actual question.
    - Keep each query under 10 words.
    - Return only the queries.
    - One query per line.

    Question:
    {query}
    """

    response = llm.invoke(prompt)

    queries = [
        line.strip("- ").strip()
        for line in response.content.split("\n")
        if line.strip()
    ]

    return queries[:3]