import os
import sys

from rag.chunking import chunk_pages
from rag.pdf_loader import load_pdf_pages
from rag.store import DB_DIR, build_index

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PDF_PATH = os.path.join(os.path.dirname(__file__), "data", "osha3080.pdf")
CHUNK_SIZE = 150
OVERLAP = 30


def main():
    if not os.path.exists(PDF_PATH):
        print("PDF not found. Put osha3080.pdf in the data folder.")
        return

    pages = load_pdf_pages(PDF_PATH)
    chunks = chunk_pages(pages, CHUNK_SIZE, OVERLAP)
    if not chunks:
        print("No text could be extracted from the PDF.")
        return

    print(f"{len(pages)} pages -> {len(chunks)} chunks ({CHUNK_SIZE} words, overlap {OVERLAP})")
    print("Embedding and storing (the first run loads the model, so this can take a minute)...")

    count = build_index(chunks)
    page_numbers = sorted({chunk["page"] for chunk in chunks})
    print(f"Stored {count} chunks in {DB_DIR}")
    print(f"Pages covered: {page_numbers[0]} to {page_numbers[-1]}")


if __name__ == "__main__":
    main()