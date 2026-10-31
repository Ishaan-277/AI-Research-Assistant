from .llm import llm
from .prompts import SYSTEM_PROMPT

from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
)


def _build_prompt(query, context, retrieved_metadata, retrieved_distances):
    source_summary = []

    for meta, distance in zip(retrieved_metadata, retrieved_distances):
        page_start = meta.get("page_start", meta.get("page", "?"))
        page_end = meta.get("page_end", meta.get("page", page_start))
        page_label = page_start if page_start == page_end else f"{page_start}-{page_end}"

        source_summary.append(
            f"- {meta['paper']} | chunk {meta['chunk']} | pages {page_label} | distance {distance:.4f}"
        )

    prompt = f"""Use only the evidence in the retrieved context.
If the context is not enough, say that you could not find enough support in the uploaded research papers.

Retrieved sources:
{chr(10).join(source_summary)}

Context:
{context}

Question:
{query}

Answer with a concise, evidence-grounded response.
"""
    return [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt)
    ]


def stream_response(query, context, retrieved_metadata, retrieved_distances):
    """Generator yielding text chunks for real-time streaming in Streamlit."""
    messages = _build_prompt(query, context, retrieved_metadata, retrieved_distances)

    for chunk in llm.stream(messages):
        if chunk.content:
            yield chunk.content


def generate_response(
    query,
    context,
    retrieved_metadata,
    retrieved_distances,
    stream_terminal=True
):
    messages = _build_prompt(query, context, retrieved_metadata, retrieved_distances)
    assistant_reply = ""

    if stream_terminal:
        print("\nAI: ", end="", flush=True)

    for chunk in llm.stream(messages):
        assistant_reply += chunk.content
        if stream_terminal:
            print(chunk.content, end="", flush=True)

    if stream_terminal:
        print()
        print("\n========== SOURCES ==========")
        for i, (meta, distance) in enumerate(
            zip(retrieved_metadata, retrieved_distances),
            start=1
        ):
            print(f"{i}. Paper: {meta['paper']}")
            print(f"   Chunk: {meta['chunk']}")
            print(f"   Distance: {distance:.4f}\n")

    return assistant_reply
