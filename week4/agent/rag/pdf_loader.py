import re

from pypdf import PdfReader


def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()


def load_pdf_pages(path):
    reader = PdfReader(path)
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = clean_text(page.extract_text() or "")
        pages.append({"page": number, "text": text})
    return pages