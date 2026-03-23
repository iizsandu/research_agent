import os
from dotenv import load_dotenv

load_dotenv()

# --- Cerebras LLM ---
# Available models: "llama3.1-8b" | "qwen-3-235b-instruct"
CEREBRAS_API_KEY = os.getenv("CEREBRAS_API_KEY", "")
CEREBRAS_MODEL = os.getenv("CEREBRAS_MODEL", "llama3.1-8b")

VALID_CEREBRAS_MODELS = {"llama3.1-8b", "qwen-3-235b-instruct"}
if CEREBRAS_MODEL not in VALID_CEREBRAS_MODELS:
    raise ValueError(
        f"Invalid CEREBRAS_MODEL '{CEREBRAS_MODEL}'. "
        f"Must be one of: {VALID_CEREBRAS_MODELS}"
    )

# Cerebras rate limits (requests per minute)
# llama3.1-8b:        30 RPM  (free tier)
# qwen-3-235b:        10 RPM  (heavier model, lower limit)
CEREBRAS_RPM = int(os.getenv("CEREBRAS_RPM", "30" if CEREBRAS_MODEL == "llama3.1-8b" else "10"))

# --- APIs ---
SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")
CORE_API_KEY = os.getenv("CORE_API_KEY", "")

# SerpAPI: 100 searches/month on free tier — use sparingly
SERPAPI_MAX_PER_RUN = int(os.getenv("SERPAPI_MAX_PER_RUN", "3"))

# CORE API: 10 requests/minute on free tier
CORE_RPM = int(os.getenv("CORE_RPM", "10"))

# Semantic Scholar: 100 requests/5min unauthenticated
SS_DELAY_SECONDS = float(os.getenv("SS_DELAY_SECONDS", "1.0"))

# --- MongoDB ---
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "research_agent")

# --- Pipeline ---
TOP_N_PAPERS = int(os.getenv("TOP_N_PAPERS", "20"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))

# Max papers fetched per adapter per query variant
ADAPTER_MAX_RESULTS = int(os.getenv("ADAPTER_MAX_RESULTS", "10"))

# Max parallel workers for retrieval (keep low to avoid rate limits)
RETRIEVAL_WORKERS = int(os.getenv("RETRIEVAL_WORKERS", "3"))

# Max parallel workers for PDF + LLM extraction
EXTRACTION_WORKERS = int(os.getenv("EXTRACTION_WORKERS", "2"))

SOURCES_ENABLED = os.getenv(
    "SOURCES_ENABLED", "semantic_scholar,arxiv,openalex,core,google_scholar"
).split(",")
