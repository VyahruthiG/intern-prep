from pypdf import PdfReader

from rag.chunking import chunk_pages
from rag.pdf_loader import load_pdf_pages
from rag.store import build_index, save_document_info

CHUNK_SIZE = 150
OVERLAP = 30
MAX_PAGES = 300


def ingest_pdf(path, display_name):
    page_count = len(PdfReader(path).pages)
    if page_count > MAX_PAGES:
        raise ValueError(f"This PDF has {page_count} pages. The limit is {MAX_PAGES}.")

    pages = load_pdf_pages(path)
    chunks = chunk_pages(pages, CHUNK_SIZE, OVERLAP)
    if not chunks:
        raise ValueError("No text could be extracted from this PDF. It may be a scan.")

    count = build_index(chunks, source_name=display_name)
    info = {"name": display_name, "pages": page_count, "chunks": count}
    save_document_info(info)
    return info