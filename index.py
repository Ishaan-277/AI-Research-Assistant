from src.pdf_loader import load_pdf, extract_pdf_metadata
from src.text_splitter import split_text
from src.embeddings import create_embeddings
from src.vector_store import store_embeddings
import os

pdf_folder = "data/raw"

for file in os.listdir(pdf_folder):

    if file.endswith(".pdf"):

        pdf_path = os.path.join(pdf_folder, file)

        print(f"Indexing {file}")

        pages = load_pdf(pdf_path)
        pdf_metadata = extract_pdf_metadata(pdf_path)

        chunks_with_pages = split_text(pages)

        chunk_texts = [c["text"] for c in chunks_with_pages]

        embeddings = create_embeddings(chunk_texts)

        filename = file.replace(".pdf", "")

        store_embeddings(
            chunks_with_pages,
            embeddings,
            filename,
            [c["page_start"] for c in chunks_with_pages],
            pdf_metadata=pdf_metadata,
        )

        print(f"  {filename}: {len(chunk_texts)} chunks indexed.")

print("\nIndexing completed successfully!")