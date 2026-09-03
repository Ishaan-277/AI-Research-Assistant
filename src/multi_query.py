from .llm import llm
import re


def generate_search_queries(query):
    """Generate multiple search query variations for better retrieval recall."""

    prompt = f"""You are generating search queries for a research paper retrieval system.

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

    text = response.content

    # Strip <think>...</think> blocks (Qwen 3 behavior)
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)

    queries = []

    for line in text.split("\n"):

        line = line.strip()

        if not line:
            continue

        # Remove numbering (1., 2., 3.) or dashes
        line = re.sub(r'^[\d]+[\.\)]\s*', '', line)
        line = line.strip("- ").strip()
        line = line.strip('"').strip("'")

        if line and len(line) > 3:
            queries.append(line)

    queries = queries[:3]

    # Always include the original query for guaranteed coverage
    if query not in queries:
        queries.insert(0, query)

    return queries[:4]