def chunk_words(text, size, overlap):
    if size <= 0:
        raise ValueError("size must be positive")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be from 0 up to size - 1")

    words = text.split()
    step = size - overlap
    chunks = []

    for start in range(0, len(words), step):
        piece = words[start:start + size]
        chunks.append(" ".join(piece))
        if start + size >= len(words):
            break

    return chunks


def chunk_pages(pages, size, overlap):
    chunks = []
    for page in pages:
        for index, text in enumerate(chunk_words(page["text"], size, overlap)):
            chunks.append(
                {
                    "id": f"size{size}-p{page['page']}-c{index}",
                    "page": page["page"],
                    "text": text,
                    "words": len(text.split()),
                }
            )
    return chunks