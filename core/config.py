import os
import sys

_ALLOWED_ENV_KEYS = frozenset(
    {
        "EMBEDDING_BACKEND", "EMBEDDING_MODEL", "MAX_CONTEXT_TOKENS",
        "CHUNK_SIZE_TOKENS", "CHUNK_OVERLAP_TOKENS", "TOP_K_USER_DOC",
        "TOP_K_FRAMEWORK", "HIERARCHICAL_THRESHOLD_TOKENS", "MAP_BATCH_TOKENS",
        "RAG_LEVEL", "RERANK_MODEL", "RERANK_BACKEND", "RERANK_CANDIDATE_MULTIPLIER",
        "RERANK_MIN_RAM_GB", "BM25_RRF_K", "UPLOAD_DIR", "REPORT_DIR",
        "CHROMA_PERSIST_DIR", "DB_PATH",
    }
)


def _is_allowed_env_key(key: str) -> bool:
    return key.startswith("FORTIS_") or key in _ALLOWED_ENV_KEYS


def _load_env_file() -> None:
    """Minimal .env loader so documented env overrides actually take effect;
    real environment variables always win. Only simple KEY=VALUE lines are
    parsed; existing values are never replaced."""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, value = line.partition("=")
                key, value = key.strip(), value.strip().strip('"').strip("'")
                if key and key not in os.environ and _is_allowed_env_key(key):
                    os.environ.setdefault(key, value)
    except (OSError, UnicodeDecodeError, ValueError):
        pass


_load_env_file()


def _env_int(name: str, default: str) -> int:
    """int(os.getenv(...)) with graceful fallback; a malformed value must not
    kill the app at import time."""
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return int(default)


def _env_float(name: str, default: str) -> float:
    try:
        return float(os.getenv(name, default))
    except (TypeError, ValueError):
        return float(default)


# Data root: everything persistent (Chroma, SQLite, uploads, reports, models)
# lives under one directory. Override with FORTIS_DATA_DIR.
def _default_data_dir() -> str:
    if sys.platform == "win32":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        return os.path.join(base, "Fortis")
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return os.path.join(base, "Fortis")


DATA_DIR = os.getenv("FORTIS_DATA_DIR", _default_data_dir())


class Settings:
    # ---- Engine (llama.cpp) ----
    # Models are GGUF files managed by engine/model_manager.py, stored under
    # DATA_DIR/models. OLLAMA_* env vars are no longer used.
    models_dir: str = os.getenv("FORTIS_MODELS_DIR", os.path.join(DATA_DIR, "models"))
    default_model_tier: str = os.getenv("FORTIS_MODEL_TIER", "auto")
    n_ctx: int = _env_int("FORTIS_N_CTX", "8192")
    n_gpu_layers: int = _env_int("FORTIS_N_GPU_LAYERS", "-1")  # -1 = engine decides
    # CPU inference tuning. -1 = auto (physical core count, hyperthreads
    # excluded). Hyperthreads hurt llama.cpp throughput; default sizing
    # assumes ~2 physical cores per 4 logical ones on desktop parts.
    n_threads: int = _env_int("FORTIS_N_THREADS", "-1")
    n_batch: int = _env_int("FORTIS_N_BATCH", "512")
    # When true, the report pipeline sizes map batches for slow backends
    # (fewer, larger LLM calls) and the UI surfaces a progress endpoint.
    # Kept as one switch so stub/test runs exercise the same code paths.
    engine_slow_backend: bool = os.getenv("FORTIS_SLOW_BACKEND", "0") == "1"

    # ---- Embeddings ----
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")

    # ---- Storage ----
    chroma_persist_dir: str = os.getenv("CHROMA_PERSIST_DIR", os.path.join(DATA_DIR, "chroma"))
    upload_dir: str = os.getenv("UPLOAD_DIR", os.path.join(DATA_DIR, "uploads"))
    report_dir: str = os.getenv("REPORT_DIR", os.path.join(DATA_DIR, "reports"))
    db_path: str = os.getenv("DB_PATH", os.path.join(DATA_DIR, "engagements.sqlite3"))

    # ---- RAG budgets ----
    max_context_tokens: int = _env_int("MAX_CONTEXT_TOKENS", "6000")
    chunk_size_tokens: int = _env_int("CHUNK_SIZE_TOKENS", "500")
    chunk_overlap_tokens: int = _env_int("CHUNK_OVERLAP_TOKENS", "75")
    top_k_user_doc: int = _env_int("TOP_K_USER_DOC", "6")
    top_k_framework: int = _env_int("TOP_K_FRAMEWORK", "4")
    # Framework-aware lookup (core/framework_lookup.py): inject exact entries for
    # quoted IDs and complete lists for enumeration questions, ahead of the
    # top-k retrieval. FORTIS_FRAMEWORK_AWARE=0 restores the original behaviour.
    framework_aware: bool = os.getenv("FORTIS_FRAMEWORK_AWARE", "1").strip().lower() not in ("0", "false", "off", "no")
    # Local threat-intel playbooks (core/frameworks/fortis_playbooks.json):
    # indicator-matched injection and normal retrieval. FORTIS_PLAYBOOKS=0 hides
    # them completely (A/B evaluation baseline).
    # Conversation history sent to the model per turn. Measured: replaying the
    # UI's 16-message window made time-to-first-token ~13x longer and let earlier
    # wrong answers leak into later ones. Defaults keep the last 3 exchanges and
    # cap them to a token budget; FORTIS_HISTORY_MESSAGES=16 and a large
    # FORTIS_HISTORY_TOKENS restore the old behaviour.
    history_messages: int = _env_int("FORTIS_HISTORY_MESSAGES", "6")
    history_tokens: int = _env_int("FORTIS_HISTORY_TOKENS", "1500")
    playbooks: bool = os.getenv("FORTIS_PLAYBOOKS", "1").strip().lower() not in ("0", "false", "off", "no")

    # Above this many tokens of total uploaded content, report generation
    # switches from a single flat LLM pass to a map-reduce pipeline: each
    # document is analyzed in token-bounded batches (map), then the
    # candidate findings are merged, deduped, and framework-mapped in a
    # final pass (reduce). Below this, a flat pass is faster and simpler.
    hierarchical_threshold_tokens: int = _env_int("HIERARCHICAL_THRESHOLD_TOKENS", "5000")
    map_batch_tokens: int = _env_int("MAP_BATCH_TOKENS", "2800")

    # ---- RAG upgrade ----
    # Tiers: "basic" = dense-only retrieval (original behavior);
    # "standard" = + hybrid BM25/RRF, chunk enrichment, heuristic query
    # condensation (no extra LLM call); "full" = + LLM condensation and
    # cross-encoder reranking (auto-disabled below rerank_min_ram_gb).
    rag_level: str = os.getenv("RAG_LEVEL", "standard")
    rerank_model: str = os.getenv("RERANK_MODEL", "BAAI/bge-reranker-base")
    rerank_backend: str = os.getenv("RERANK_BACKEND", "sentence-transformers")  # "none" disables
    rerank_candidate_multiplier: int = _env_int("RERANK_CANDIDATE_MULTIPLIER", "4")
    rerank_min_ram_gb: float = _env_float("RERANK_MIN_RAM_GB", "8")
    bm25_rrf_k: int = _env_int("BM25_RRF_K", "60")


def _normalize_rag_level(value: str) -> str:
    value = (value or "").strip().lower()
    return value if value in ("basic", "standard", "full") else "standard"


settings = Settings()
settings.rag_level = _normalize_rag_level(settings.rag_level)

for d in (settings.chroma_persist_dir, settings.upload_dir, settings.report_dir, settings.models_dir):
    os.makedirs(d, exist_ok=True)
os.makedirs(os.path.dirname(settings.db_path), exist_ok=True)


# ---- network policy ("Everything stays on this machine") -------------------------
# Measured before this change: every start contacted huggingface.co (model
# metadata for the embedding model, an /api/agent-harnesses call) even when all
# models were already cached, and Hugging Face telemetry was enabled.
#   FORTIS_OFFLINE=auto (default): offline once the embedding model is cached
#   FORTIS_OFFLINE=1: always offline;  FORTIS_OFFLINE=0: never forced offline
# Explicit user actions that need the network (downloading a model tier) lift the
# block temporarily via engine.model_manager.allow_network(). Must run before any
# huggingface_hub / sentence-transformers import - core.config is imported first.
NETWORK_POLICY = {"mode": "", "offline": False, "reason": ""}


def _hf_hub_cache() -> str:
    if os.getenv("HF_HUB_CACHE"):
        return os.environ["HF_HUB_CACHE"]
    home = os.getenv("HF_HOME") or os.path.join(os.path.expanduser("~"), ".cache", "huggingface")
    return os.path.join(home, "hub")


def embedding_model_cached(name: str = None) -> bool:
    name = name or settings.embedding_model
    if os.path.isdir(name):  # a local path needs no download
        return True
    snaps = os.path.join(_hf_hub_cache(), "models--" + name.replace("/", "--"), "snapshots")
    try:
        return any(
            os.path.exists(os.path.join(snaps, d, "modules.json")) or os.path.exists(os.path.join(snaps, d, "config.json"))
            for d in os.listdir(snaps)
        )
    except OSError:
        return False


def apply_network_policy() -> dict:
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    mode = os.getenv("FORTIS_OFFLINE", "auto").strip().lower()
    if mode in ("1", "true", "on", "yes"):
        offline, reason = True, "FORTIS_OFFLINE=1"
    elif mode in ("0", "false", "off", "no"):
        offline, reason = False, "FORTIS_OFFLINE=0"
    elif os.getenv("EMBEDDING_BACKEND", "").strip().lower() == "hash-stub" or embedding_model_cached():
        offline, reason = True, "embedding model available locally"
    else:
        offline, reason = False, "embedding model not cached yet - first start needs to download it"
    if offline:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    NETWORK_POLICY.update(mode=mode, offline=os.environ.get("HF_HUB_OFFLINE") == "1", reason=reason)
    return NETWORK_POLICY


apply_network_policy()
