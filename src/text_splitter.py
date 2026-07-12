from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_text(text):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_text(text)

    for i, chunk in enumerate(chunks[:5]):
        print("=" * 60)
        print(f"Chunk {i}")
        print(chunk)
        print()

    

    return chunks