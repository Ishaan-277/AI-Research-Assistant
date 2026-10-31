import re

METADATA_PATTERNS = [
    r"\bauthor[s]?\b",
    r"\bwho (wrote|authored)\b",
    r"\bwritten by\b",
    r"\btitle\b",
    r"\bname of (the |this )?(paper|study|article)\b",
    r"\babstract\b",
    r"\bpublish(ed|er|ing|ation)?\b",
    r"\bwhen was\b",
    r"\bdate\b",
    r"\byear\b",
    r"\baffiliation[s]?\b",
    r"\binstitution[s]?\b",
    r"\buniversity\b",
    r"\bdepartment\b",
    r"\blab(oratory)?\b",
    r"\bemail[s]?\b",
    r"\bcontact\b",
    r"\bjournal[s]?\b",
    r"\bconference[s]?\b",
    r"\bvenue\b",
    r"\barxiv\b",
    r"\bdoi\b",
    r"\bcit(e|ed|ation|ations)\b",
    r"\bwho are the\b",
]


def route_query(query):
    """Fast, deterministic query routing without LLM latency (0ms)."""

    query_lower = query.lower()

    for pattern in METADATA_PATTERNS:
        if re.search(pattern, query_lower):
            return "metadata"

    return "semantic"
