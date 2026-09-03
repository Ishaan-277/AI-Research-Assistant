import fitz
import re


def _clean_value(value):
    if value is None:
        return ""

    if isinstance(value, str):
        return value.strip()

    return str(value).strip()


def clean_text(text):
    """Clean raw PDF text by fixing hyphenation and whitespace."""

    # Rejoin hyphenated line-break words (e.g. "trans-\nformer" -> "transformer")
    text = re.sub(r'(\w)-\n(\w)', r'\1\2', text)

    # Replace single newlines with spaces (preserve paragraph breaks)
    text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)

    # Collapse multiple spaces into one
    text = re.sub(r' +', ' ', text)

    # Collapse 3+ newlines into double newline
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


def _guess_title(first_page_text):
    lines = [line.strip() for line in first_page_text.splitlines() if line.strip()]

    for line in lines[:10]:
        lower_line = line.lower()

        if lower_line in {"abstract", "introduction"}:
            continue

        if len(line) >= 8 and len(line) <= 180:
            return line

    return ""


def _guess_author(first_page_text):
    lines = [line.strip() for line in first_page_text.splitlines() if line.strip()]

    title = _guess_title(first_page_text)
    start_index = 0

    if title in lines:
        start_index = lines.index(title) + 1

    for line in lines[start_index:start_index + 6]:
        lower_line = line.lower()

        if lower_line in {"abstract", "introduction"}:
            break

        if 3 <= len(line) <= 140:
            return line

    return ""


def load_pdf(pdf_path):
    """Load a PDF and return a list of (page_number, cleaned_text) tuples."""

    document = fitz.open(pdf_path)

    pages = []

    for page_num, page in enumerate(document):

        text = page.get_text()
        cleaned = clean_text(text)

        if cleaned:
            pages.append((page_num + 1, cleaned))

    return pages


def extract_pdf_metadata(pdf_path):
    """Extract native PDF metadata and lightweight front-matter hints."""

    document = fitz.open(pdf_path)
    metadata = document.metadata or {}

    first_page_text = ""

    if len(document) > 0:
        first_page_text = document[0].get_text()

    title = _clean_value(metadata.get("title")) or _guess_title(first_page_text)
    author = _clean_value(metadata.get("author")) or _guess_author(first_page_text)
    subject = _clean_value(metadata.get("subject"))
    keywords = _clean_value(metadata.get("keywords"))

    return {
        "title": title,
        "author": author,
        "subject": subject,
        "keywords": keywords,
        "page_count": len(document),
    }