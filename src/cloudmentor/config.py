from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional dependency
    load_dotenv = None

if load_dotenv is not None:
    load_dotenv()


def _bool_env(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _normalize_model_provider(value: str) -> str:
    provider = value.strip().lower().replace("-", "_")
    aliases = {
        "local": "ollama",
        "local_llm": "ollama",
        "local_ollama": "ollama",
        "llamacpp": "llama_cpp",
        "llama.cpp": "llama_cpp",
    }
    return aliases.get(provider, provider)


def _normalize_answer_mode(value: str) -> str:
    mode = value.strip().lower().replace("-", "_")
    aliases = {
        "extractive": "rag_extractive",
        "rag_extract": "rag_extractive",
    }
    return aliases.get(mode, mode)


@dataclass(slots=True)
class CloudMentorConfig:
    root_dir: Path
    data_dir: Path
    raw_dir: Path
    processed_dir: Path
    sample_dir: Path
    db_path: Path
    index_path: Path
    chunks_path: Path
    vectors_path: Path
    embedding_model: str
    model_provider: str
    answer_mode: str
    model_name: str
    provider_url: str
    provider_api_key: str
    provider_timeout_seconds: int
    generation_max_tokens: int
    generation_temperature: float
    retrieval_top_k: int
    relevance_threshold: float
    chunk_size: int
    chunk_overlap: int
    max_input_chars: int
    max_output_chars: int
    log_level: str
    use_sample_data: bool = True

    @classmethod
    def from_env(cls, root_dir: Path | None = None) -> CloudMentorConfig:
        root = (root_dir or Path.cwd()).resolve()
        if load_dotenv is not None:
            load_dotenv(root / ".env", override=False)

        def path_env(name: str, default: str) -> Path:
            value = os.environ.get(name, default)
            path = Path(value)
            if not path.is_absolute():
                path = root / path
            return path.resolve()

        data_dir = path_env("CLOUDMENTOR_DATA_DIR", "data")
        model_provider = _normalize_model_provider(
            _env_value("CLOUDMENTOR_MODEL_PROVIDER", "LLM_PROVIDER", default="mock")
        )
        config = cls(
            root_dir=root,
            data_dir=data_dir,
            raw_dir=path_env("CLOUDMENTOR_RAW_DIR", "data/raw"),
            processed_dir=path_env("CLOUDMENTOR_PROCESSED_DIR", "data/processed"),
            sample_dir=path_env("CLOUDMENTOR_SAMPLE_DIR", "data/sample"),
            db_path=path_env("CLOUDMENTOR_DB_PATH", "data/processed/app_state.sqlite"),
            index_path=path_env("CLOUDMENTOR_INDEX_PATH", "data/processed/faiss.index"),
            chunks_path=path_env("CLOUDMENTOR_CHUNKS_PATH", "data/processed/chunks.json"),
            vectors_path=path_env("CLOUDMENTOR_VECTORS_PATH", "data/processed/vectors.json"),
            embedding_model=os.environ.get(
                "CLOUDMENTOR_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
            ),
            model_provider=model_provider,
            answer_mode=_normalize_answer_mode(
                _env_value("CLOUDMENTOR_ANSWER_MODE", default="rag_extractive")
            ),
            model_name=_env_value(
                "CLOUDMENTOR_MODEL_NAME",
                "LLM_MODEL",
                default=_default_model_name(model_provider),
            ),
            provider_url=_env_value(
                "CLOUDMENTOR_PROVIDER_URL",
                default=_default_provider_url(model_provider),
            ),
            provider_api_key=_provider_api_key(model_provider),
            provider_timeout_seconds=int(os.environ.get("CLOUDMENTOR_PROVIDER_TIMEOUT_SECONDS", "30")),
            generation_max_tokens=int(
                _env_value("CLOUDMENTOR_LLM_MAX_TOKENS", "LLM_MAX_TOKENS", default="500")
            ),
            generation_temperature=float(
                _env_value("CLOUDMENTOR_LLM_TEMPERATURE", "LLM_TEMPERATURE", default="0.2")
            ),
            retrieval_top_k=int(os.environ.get("CLOUDMENTOR_RETRIEVAL_TOP_K", "4")),
            relevance_threshold=float(os.environ.get("CLOUDMENTOR_RELEVANCE_THRESHOLD", "0.12")),
            chunk_size=int(os.environ.get("CLOUDMENTOR_CHUNK_SIZE", "900")),
            chunk_overlap=int(os.environ.get("CLOUDMENTOR_CHUNK_OVERLAP", "120")),
            max_input_chars=int(os.environ.get("CLOUDMENTOR_MAX_INPUT_CHARS", "1200")),
            max_output_chars=int(os.environ.get("CLOUDMENTOR_MAX_OUTPUT_CHARS", "2200")),
            log_level=os.environ.get("CLOUDMENTOR_LOG_LEVEL", "INFO"),
            use_sample_data=_bool_env("CLOUDMENTOR_USE_SAMPLE_DATA", True),
        )
        config.validate()
        return config

    def ensure_directories(self) -> None:
        for path in [self.data_dir, self.raw_dir, self.processed_dir, self.sample_dir]:
            path.mkdir(parents=True, exist_ok=True)

    def validate(self) -> None:
        if self.model_provider not in {
            "mock",
            "ollama",
            "llama_cpp",
            "openai",
            "gemini",
            "xai",
            "huggingface",
        }:
            raise ValueError(
                "CLOUDMENTOR_MODEL_PROVIDER must be mock, local, ollama, llama_cpp, "
                "openai, gemini, xai, or huggingface"
            )
        if self.answer_mode not in {"rag_extractive", "rag", "llm_fallback", "llm_only"}:
            raise ValueError(
                "CLOUDMENTOR_ANSWER_MODE must be rag_extractive, rag, llm_fallback, or llm_only"
            )
        if self.retrieval_top_k < 1:
            raise ValueError("CLOUDMENTOR_RETRIEVAL_TOP_K must be at least 1")
        if not 0 <= self.relevance_threshold <= 1:
            raise ValueError("CLOUDMENTOR_RELEVANCE_THRESHOLD must be between 0 and 1")
        if self.chunk_size < 200:
            raise ValueError("CLOUDMENTOR_CHUNK_SIZE must be at least 200 characters")
        if self.chunk_overlap < 0 or self.chunk_overlap >= self.chunk_size:
            raise ValueError("CLOUDMENTOR_CHUNK_OVERLAP must be non-negative and smaller than chunk size")
        if self.max_input_chars < 100:
            raise ValueError("CLOUDMENTOR_MAX_INPUT_CHARS must be at least 100")
        if self.max_output_chars < 300:
            raise ValueError("CLOUDMENTOR_MAX_OUTPUT_CHARS must be at least 300")
        if self.generation_max_tokens < 1:
            raise ValueError("LLM_MAX_TOKENS must be at least 1")
        if not 0 <= self.generation_temperature <= 2:
            raise ValueError("LLM_TEMPERATURE must be between 0 and 2")


def _default_model_name(model_provider: str) -> str:
    return {
        "gemini": "gemini-3.6-flash",
        "huggingface": "Qwen/Qwen3-4B-Instruct-2507",
        "openai": "gpt-5.6",
        "xai": "grok-4.5",
    }.get(model_provider, "qwen3:4b")


def _default_provider_url(model_provider: str) -> str:
    return {
        "gemini": "https://generativelanguage.googleapis.com/v1beta/interactions",
        "openai": "https://api.openai.com/v1/responses",
        "xai": "https://api.x.ai/v1/responses",
    }.get(model_provider, "http://localhost:11434")


def _provider_api_key(model_provider: str) -> str:
    generic = _clean_env_secret(os.environ.get("CLOUDMENTOR_PROVIDER_API_KEY", ""))
    if generic:
        return generic
    provider_env = {
        "gemini": "CLOUDMENTOR_GEMINI_API_KEY",
        "huggingface": "HF_TOKEN",
        "openai": "CLOUDMENTOR_OPENAI_API_KEY",
        "xai": "CLOUDMENTOR_XAI_API_KEY",
    }.get(model_provider)
    provider_token = _clean_env_secret(os.environ.get(provider_env, "")) if provider_env else ""
    if provider_token:
        return provider_token
    if model_provider == "openai":
        return _clean_env_secret(os.environ.get("OPENAI_API_KEY", ""))
    return ""


def _clean_env_secret(value: str) -> str:
    return value.strip().strip("'\"")


def _env_value(primary: str, *aliases: str, default: str) -> str:
    for name in (primary, *aliases):
        value = os.environ.get(name)
        if value is not None and value.strip():
            return value.strip().strip("'\"")
    return default
