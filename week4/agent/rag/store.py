import json
import os

import chromadb
from dotenv import load_dotenv

from rag.embedding import embed

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.getenv("DATA_DIR", os.path.join(BASE_DIR, "storage"))
DB_DIR = os.path.join(DATA_DIR, "chroma")
INFO_PATH = os.path.join(DATA_DIR, "document.json")
COLLECTION_NAME = "document_chunks"

_client = None


def get_client():
    global _client
    if _client is None:
        os.makedirs(DB_DIR, exist_ok=True)
        _client = chromadb.PersistentClient(path=DB_DIR)
    return _client


def get_collection():
    return get_client().get_or_create_collection(name=COLLECTION_NAME)


def get_document_info():
    try:
        with open(INFO_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def save_document_info(info):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(INFO_PATH, "w", encoding="utf-8") as file:
        json.dump(info, file)


def build_index(chunks, source_name, rebuild=True):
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
            {"page": chunk["page"], "words": chunk["words"], "source": source_name}
            for chunk in chunks
        ],
    )
    return collection.count()


def search(question, k=3):
    collection = get_collection()
    total = collection.count()
    if total == 0:
        raise RuntimeError("No document has been uploaded yet. Ask the user to upload a PDF first.")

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