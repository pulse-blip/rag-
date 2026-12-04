import json
import hashlib
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from config import EMBED_MODEL_NAME, DOCS_DIR

class RagIndex:
    """Векторный индекс FAISS + метаданные чанков."""

    INDEX_PATH = DOCS_DIR / "_faiss.index"
    META_PATH = DOCS_DIR / "_meta.json"

    def __init__(self):
        self._model = SentenceTransformer(EMBED_MODEL_NAME)
        self._index: faiss.Index | None = None
        self._meta: list[dict] = []

    def load(self):
        if self.INDEX_PATH.exists() and self.META_PATH.exists():
            self._index = faiss.read_index(str(self.INDEX_PATH))
            self._meta = json.loads(self.META_PATH.read_text(encoding="utf-8"))
            print(f"[index] Загружено {len(self._meta)} чанков")

    def save(self):
        if self._index is not None:
            faiss.write_index(self._index, str(self.INDEX_PATH))
            self.META_PATH.write_text(
                json.dumps(self._meta, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

    def add_document(self, path: Path, chunks: list[str]) -> int:
        if not chunks:
            return 0

        vectors = self._model.encode(
            chunks, normalize_embeddings=True, show_progress_bar=False
        )
        vectors = np.asarray(vectors, dtype="float32")

        if self._index is None:
            self._index = faiss.IndexFlatIP(vectors.shape[1])
        self._index.add(vectors)

        for text in chunks:
            self._meta.append({
                "text": text,
                "source": path.name,
                "chunk_id": hashlib.md5(text.encode()).hexdigest()[:8],
            })
        return len(chunks)

    def search(self, query: str, k: int) -> list[tuple[float, dict]]:
        if self._index is None or not self._meta:
            return []
        qv = self._model.encode([query], normalize_embeddings=True).astype("float32")
        scores, ids = self._index.search(qv, min(k, len(self._meta)))
        return [
            (float(s), self._meta[i])
            for s, i in zip(scores[0], ids[0])
            if i != -1
        ]

    def clear(self):
        self._index = None
        self._meta = []
        for p in (self.INDEX_PATH, self.META_PATH):
            if p.exists():
                p.unlink()

    @property
    def total_chunks(self) -> int:
        return len(self._meta)

    @property
    def total_docs(self) -> int:
        return len({m["source"] for m in self._meta})
