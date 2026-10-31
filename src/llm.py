from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen3:8b",
    temperature=0,
    options={
        "thinking": False,
        "num_predict": 1024,
    }
)
