from typing import List


def split_text(text: str, chunk_size: int = 800, overlap: int = 120) -> List[str]:
    """
    Splits text into overlapping chunks.
    """

    words = text.split()

    if len(words) <= chunk_size:
        return [text]

    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = words[start:end]
        chunks.append(" ".join(chunk))

        start = end - overlap

        if start < 0:
            start = 0

    return chunks