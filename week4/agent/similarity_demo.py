import sys

import numpy as np

from rag.embedding import MODEL_NAME, cosine_similarity, embed, get_model, top_matches

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SENTENCES = [
    "Always wear safety goggles when you use a grinder.",
    "Power tools should be unplugged before you change a blade.",
    "A dull chisel is more dangerous than a sharp one because it slips.",
    "Employers must train workers to use each tool safely.",
    "The recipe needs two cups of flour and a pinch of salt.",
    "Our football team won the match by three goals.",
    "Keep the cord away from heat, oil and sharp edges.",
    "The museum opens at nine in the morning on weekdays.",
    "Damaged tools must be taken out of service right away.",
    "Python is a popular programming language for beginners.",
]

QUESTIONS = [
    "How do I protect my eyes when grinding?",
    "What should I do before replacing a saw blade?",
    "When should a broken tool stop being used?",
    "Who teaches workers how to use equipment?",
    "How do I keep a power cord from getting damaged?",
    "What time can I visit the museum?",
    "What is the capital of France?",
]


def show(question, vectors):
    query_vector = embed([question])[0]
    print(f"\nQuestion: {question}")
    for index, score in top_matches(query_vector, vectors, k=3):
        print(f"  {score:.3f}  [{index + 1}] {SENTENCES[index]}")


def main():
    model = get_model()
    print(f"Model: {MODEL_NAME}, reads up to {model.max_seq_length} tokens per text")

    vectors = embed(SENTENCES)
    print(f"Embedded {len(SENTENCES)} sentences into vectors of {vectors.shape[1]} numbers each")
    print("First 5 numbers of sentence 1:", [round(float(x), 3) for x in vectors[0][:5]])
    print("Length of vector 1:", round(float(np.linalg.norm(vectors[0])), 3))

    for question in QUESTIONS + sys.argv[1:]:
        show(question, vectors)

    print("\nCheck against the library's own similarity function:")
    try:
        query_vector = embed([QUESTIONS[0]])
        library_score = float(model.similarity(query_vector, vectors[0:1])[0][0])
        my_score = cosine_similarity(query_vector[0], vectors[0])
        print(f"  mine: {my_score:.4f}   library: {library_score:.4f}")
    except (AttributeError, TypeError, ValueError):
        print("  (this version of the library has no similarity function, skipped)")


if __name__ == "__main__":
    main()