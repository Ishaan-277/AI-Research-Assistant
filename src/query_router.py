from .llm import llm
import re


def route_query(query):
    """Use the LLM to classify a query as metadata or semantic."""

    prompt = f"""Classify this question about a research paper into exactly one category.

Categories:
- "metadata": Questions about the paper's authors, title, publication date, journal, conference, affiliation, institution, email, or abstract.
- "semantic": Questions about the paper's content, methods, results, findings, concepts, or explanations.

Question: {query}

Reply with only one word: metadata or semantic"""

    try:
        response = llm.invoke(prompt)
        answer = response.content.strip().lower()

        # Strip think tags if present (Qwen 3 behavior)
        answer = re.sub(r'<think>.*?</think>', '', answer, flags=re.DOTALL).strip()

        if "metadata" in answer:
            return "metadata"

        return "semantic"

    except Exception:
        # Fallback to keyword matching
        return _keyword_route(query)


def _keyword_route(query):
    """Fallback keyword-based routing."""

    query = query.lower()

    metadata_keywords = [
        "author",
        "authors",
        "abstract",
        "title",
        "published",
        "publication",
        "affiliation",
        "institution",
        "email",
        "journal",
        "conference"
    ]

    for keyword in metadata_keywords:

        if keyword in query:
            return "metadata"

    return "semantic"