from src.pdf_loader import load_pdf
from src.text_splitter import split_text
from src.embeddings import create_embeddings
from src.vector_store import store_embeddings
import os

pdf_folder = "data/raw"

for file in os.listdir(pdf_folder):

    if file.endswith(".pdf"):

        pdf_path = os.path.join(pdf_folder, file)

        print(f"Indexing {file}")

        text = load_pdf(pdf_path)

        chunks = split_text(text)

        embeddings = create_embeddings(chunks)

        filename = file.replace(".pdf", "")

        store_embeddings(
            chunks,
            embeddings,
            filename
        )

print("\nIndexing completed successfully!")