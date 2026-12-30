import os

import chromadb

from rag.embedding import embed

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DB_DIR = os.path.join(BASE_DIR, "chroma_db")
COLLECTION_NAME = "osha_chunks"
SOURCE_NAME = "osha3080.pdf"

_client = None


def get_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=DB_DIR)
    return _client


def get_collection():
    return get_client().get_or_create_collection(name=COLLECTION_NAME)


def build_index(chunks, rebuild=True):
    client = get_client()
    if rebuild:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass  # the collection does not exist yet on the first run

    collection = client.get_or_create_collection(name=COLLECTION_NAME)
    texts = [chunk["text"] for chunk in chunks]
    vectors = embed(texts)

    collection.add(
        ids=[chunk["id"] for chunk in chunks],
        documents=texts,
        embeddings=vectors.tolist(),
        metadatas=[
            {"page": chunk["page"], "words": chunk["words"], "source": SOURCE_NAME}
            for chunk in chunks
        ],
    )
    return collection.count()


def search(question, k=3):
    collection = get_collection()
    total = collection.count()
    if total == 0:
        raise RuntimeError("The index is empty. Run index_pdf.py first.")

    query_vector = embed([question])[0].tolist()
    result = collection.query(
        query_embeddings=[query_vector],
        n_results=min(k, total),
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    rows = zip(
        result["ids"][0],
        result["documents"][0],
        result["metadatas"][0],
        result["distances"][0],
    )
    for chunk_id, text, metadata, distance in rows:
        hits.append(
            {
                "id": chunk_id,
                "page": metadata["page"],
                "text": text,
                "score": 1 - distance / 2,
            }
        )
    return hits