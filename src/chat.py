from .llm import llm
from .prompts import SYSTEM_PROMPT

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    SystemMessage,
)

messages = [
    SystemMessage(content=SYSTEM_PROMPT)
]


def generate_response(
    query,
    context,
    retrieved_metadata,
    retrieved_distances,
    stream_terminal=True
):

    prompt = f"""
            Context:
            {context}

            Question:
            {query}
            """

    messages.append(
        HumanMessage(content=prompt)
    )

    assistant_reply = ""

    if stream_terminal:
        print("\nAI: ", end="", flush=True)

    for chunk in llm.stream(messages):

        assistant_reply += chunk.content

        if stream_terminal:
            print(chunk.content, end="", flush=True)

    if stream_terminal:
        print()

    messages.pop()

    messages.append(
        HumanMessage(content=query)
    )

    messages.append(
        AIMessage(content=assistant_reply)
    )

    if stream_terminal:

        print("\n========== SOURCES ==========")

        for i, (meta, distance) in enumerate(
            zip(retrieved_metadata, retrieved_distances),
            start=1
        ):

            print(f"{i}. Paper: {meta['paper']}")
            print(f"   Chunk: {meta['chunk']}")
            print(f"   Distance: {distance:.4f}\n")

    return assistant_reply