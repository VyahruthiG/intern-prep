import os
import sys

from rag.ingest import ingest_pdf
from rag.store import DB_DIR

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PDF_PATH = os.path.join(os.path.dirname(__file__), "data", "osha3080.pdf")


def main():
    if not os.path.exists(PDF_PATH):
        print("PDF not found. Put osha3080.pdf in the data folder.")
        return

    print("Reading, chunking, embedding and storing (the first run loads the model)...")
    try:
        info = ingest_pdf(PDF_PATH, "osha3080.pdf")
    except ValueError as error:
        print(f"Error: {error}")
        return

    print(f"Stored {info['chunks']} chunks from {info['pages']} pages in {DB_DIR}")


if __name__ == "__main__":
    main()