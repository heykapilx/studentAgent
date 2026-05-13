import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# ── LLM / OpenRouter ──────────────────────────
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "meta-llama/llama-3.1-8b-instruct:free")

# ── Databases ─────────────────────────────────
SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", "database/student_agent.db")
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "vector_store/chroma_db")

# ── File Upload ───────────────────────────────
UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "uploads/")

# ── RAG Settings ──────────────────────────────
CHUNK_SIZE = 500       # characters per chunk
CHUNK_OVERLAP = 50     # overlap between chunks
TOP_K_RESULTS = 5      # chunks to retrieve per query