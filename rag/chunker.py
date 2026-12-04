import re
from config import CHUNK_SIZE, CHUNK_OVERLAP, MIN_CHUNK_LEN

def chunk_text(text: str) -> list[str]:
    """Режет текст на перекрывающиеся чанки."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []

    chunks, i = [], 0
    step = CHUNK_SIZE - CHUNK_OVERLAP
    while i < len(text):
        piece = text[i:i + CHUNK_SIZE]
        if len(piece.strip()) >= MIN_CHUNK_LEN:
            chunks.append(piece)
        i += step
    return chunks
