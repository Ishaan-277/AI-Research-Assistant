import re


def generate_search_queries(query):
    """Fast, zero-latency search query preparation.
    
    BGE v1.5 with the query instruction prefix directly retrieves optimal passages
    from natural language queries. We keep the original query and extract key phrases
    without introducing a blocking 30-second LLM call.
    """

    query = query.strip()
    queries = [query]

    # Generate a concise keyword variation if the question begins with common question phrases
    cleaned = re.sub(
        r'^(what (is|are|was|were)|how (does|do|can|is)|explain|describe|tell me about|can you explain|why (is|are|does))\s+',
        '',
        query,
        flags=re.IGNORECASE
    ).strip("? .!")

    if cleaned and cleaned.lower() != query.lower() and len(cleaned) > 4:
        queries.append(cleaned)

    return queries
