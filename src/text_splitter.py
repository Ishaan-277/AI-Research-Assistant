import re

from langchain_text_splitters import RecursiveCharacterTextSplitter


PAGE_MARKER_PATTERN = re.compile(r"\[\[PAGE_(\d+)\]\]")


def split_text(pages):
    """Split page-aware text into document-level chunks with page ranges.

    Args:
        pages: List of (page_number, text) tuples from load_pdf.

    Returns:
        List of dictionaries with text and page range metadata.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=250,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    if not pages:
        return []

    combined_pages = []

    for page_num, text in pages:
        combined_pages.append(f"[[PAGE_{page_num}]]\n{text.strip()}\n")

    combined_text = "\n".join(combined_pages)

    chunks_with_pages = []

    for chunk in splitter.split_text(combined_text):

        page_numbers = [int(page) for page in PAGE_MARKER_PATTERN.findall(chunk)]

        cleaned_chunk = PAGE_MARKER_PATTERN.sub("", chunk)
        cleaned_chunk = re.sub(r"\n{3,}", "\n\n", cleaned_chunk)
        cleaned_chunk = re.sub(r" +", " ", cleaned_chunk).strip()

        if not cleaned_chunk:
            continue

        if not page_numbers:
            page_numbers = [pages[0][0]]

        chunks_with_pages.append(
            {
                "text": cleaned_chunk,
                "page_start": min(page_numbers),
                "page_end": max(page_numbers),
            }
        )

    return chunks_with_pages