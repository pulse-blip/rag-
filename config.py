import os
from pathlib import Path

BASE_DIR = Path(__file__).parent
DOCS_DIR = BASE_DIR / "documents"
DOCS_DIR.mkdir(exist_ok=True)

# --- Чанкинг ---
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
MIN_CHUNK_LEN = 50

# --- Поиск ---
EMBED_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
TOP_K = 4

# --- LLM ---
USE_LOCAL_LLM = os.getenv("USE_LOCAL_LLM", "false").lower() == "true"
LOCAL_MODEL_PATH = os.getenv("LOCAL_MODEL_PATH", str(BASE_DIR / "models" / "model.gguf"))
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# --- Flask ---
HOST = "127.0.0.1"
PORT = 5000
MAX_UPLOAD_MB = 200
ALLOWED_EXT = {".pdf", ".docx", ".txt", ".md"}
