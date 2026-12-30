import json
import os
import sys

from rag.chunking import chunk_pages
from rag.embedding import get_model
from rag.pdf_loader import load_pdf_pages

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = os.path.dirname(__file__)
PDF_PATH = os.path.join(BASE_DIR, "data", "osha3080.pdf")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

SIZES = [60, 150, 300]
OVERLAP_FRACTION = 0.2


def count_tokens(tokenizer, text):
    return len(tokenizer(text, truncation=False, verbose=False)["input_ids"])


def preview(text, length=160):
    return text[:length] + ("..." if len(text) > length else "")


def main():
    if not os.path.exists(PDF_PATH):
        print("PDF not found. Put osha3080.pdf in the data folder.")
        return

    pages = load_pdf_pages(PDF_PATH)
    empty_pages = [page["page"] for page in pages if page["text"] == ""]
    total_words = sum(len(page["text"].split()) for page in pages)
    print(f"Pages: {len(pages)}   Words: {total_words}   Pages without text: {empty_pages or 'none'}")

    sample_page = pages[min(4, len(pages) - 1)]
    print(f"\nExtraction check, start of PDF page {sample_page['page']}:")
    print(preview(sample_page["text"], 400))

    model = get_model()
    tokenizer = model.tokenizer
    token_limit = model.max_seq_length
    print(f"\nThe embedding model reads at most {token_limit} tokens per text.")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for size in SIZES:
        overlap = int(size * OVERLAP_FRACTION)
        chunks = chunk_pages(pages, size, overlap)
        word_counts = [chunk["words"] for chunk in chunks]
        too_long = sum(
            1 for chunk in chunks if count_tokens(tokenizer, chunk["text"]) > token_limit
        )

        print(f"\n=== Chunk size {size} words, overlap {overlap} words ===")
        print(f"chunks: {len(chunks)}")
        print(
            f"words per chunk: average {sum(word_counts) / len(word_counts):.0f}, "
            f"smallest {min(word_counts)}, largest {max(word_counts)}"
        )
        print(f"chunks longer than {token_limit} tokens (the model cuts them off): {too_long}")

        example = next((c for c in chunks if c["page"] == sample_page["page"]), chunks[0])
        print(f"example, {example['id']} (page {example['page']}, {example['words']} words):")
        print(f"  {preview(example['text'])}")

        path = os.path.join(OUTPUT_DIR, f"chunks_{size}.json")
        with open(path, "w", encoding="utf-8") as file:
            json.dump(chunks, file, indent=2, ensure_ascii=False)

    print(f"\nChunks saved in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()