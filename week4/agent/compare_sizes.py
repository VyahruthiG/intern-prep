import os
import sys

from rag.chunking import chunk_pages
from rag.embedding import embed, top_matches
from rag.pdf_loader import load_pdf_pages

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PDF_PATH = os.path.join(os.path.dirname(__file__), "data", "osha3080.pdf")

SIZES = [60, 150, 300]
OVERLAP_FRACTION = 0.2

QUESTIONS = [
    "What are the five basic safety rules for using hand and power tools?",
    "What hazards are there when using powder-actuated tools?",
    "How should jacks be used safely?",
    "What precautions apply when using abrasive wheels?",
    "What protective equipment should workers wear when using hand tools?",
    "How should electric tools be protected against electric shock?",
]


def preview(text, length=110):
    return text[:length] + ("..." if len(text) > length else "")


def main():
    if not os.path.exists(PDF_PATH):
        print("PDF not found. Put osha3080.pdf in the data folder.")
        return

    pages = load_pdf_pages(PDF_PATH)
    question_vectors = embed(QUESTIONS)
    results = {question: {} for question in QUESTIONS}

    for size in SIZES:
        chunks = chunk_pages(pages, size, int(size * OVERLAP_FRACTION))
        vectors = embed([chunk["text"] for chunk in chunks])
        print(f"Embedded {len(chunks)} chunks of about {size} words")
        for question, question_vector in zip(QUESTIONS, question_vectors):
            matches = top_matches(question_vector, vectors, k=3)
            results[question][size] = [(chunks[index], score) for index, score in matches]

    for number, question in enumerate(QUESTIONS, start=1):
        print(f"\nQ{number}: {question}")
        for size in SIZES:
            matches = results[question][size]
            best_chunk, best_score = matches[0]
            top_pages = [chunk["page"] for chunk, _ in matches]
            print(
                f"  size {size:>3}: top-1 page {best_chunk['page']:>2} "
                f"(score {best_score:.3f}), top-3 pages {top_pages}"
            )
            print(f"            {preview(best_chunk['text'])}")


if __name__ == "__main__":
    main()