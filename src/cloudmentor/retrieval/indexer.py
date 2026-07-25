from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from cloudmentor.config import CloudMentorConfig
from cloudmentor.ingestion import chunk_record, load_source_records
from cloudmentor.models import DocumentChunk
from cloudmentor.retrieval.embeddings import create_embedding_backend


def build_index(
    config: CloudMentorConfig,
    *,
    source_paths: list[Path] | None = None,
    prefer_sentence_transformers: bool = True,
) -> dict[str, Any]:
    config.ensure_directories()
    paths = source_paths or _default_source_paths(config)
    records, errors = load_source_records(paths)
    chunks: list[DocumentChunk] = []
    next_id = 0
    for record in records:
        record_chunks = chunk_record(
            record,
            chunk_size=config.chunk_size,
            overlap=config.chunk_overlap,
            start_faiss_id=next_id,
        )
        chunks.extend(record_chunks)
        next_id += len(record_chunks)

    backend = create_embedding_backend(
        config.embedding_model, prefer_sentence_transformers=prefer_sentence_transformers
    )
    vectors = backend.embed([chunk.text for chunk in chunks]) if chunks else []

    _write_chunks(config.chunks_path, chunks)
    _write_vectors(config.vectors_path, vectors, backend.name)
    faiss_written = _try_write_faiss_index(config.index_path, vectors)
    return {
        "records": len(records),
        "chunks": len(chunks),
        "errors": errors,
        "embedding_backend": backend.name,
        "faiss_written": faiss_written,
        "chunks_path": str(config.chunks_path),
        "vectors_path": str(config.vectors_path),
        "index_path": str(config.index_path),
    }


def load_chunks(path: Path) -> list[DocumentChunk]:
    if not path.exists():
        return []
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [DocumentChunk(**item) for item in payload.get("chunks", [])]


def load_vectors(path: Path) -> tuple[list[list[float]], str]:
    if not path.exists():
        return [], ""
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload.get("vectors", []), payload.get("embedding_backend", "")


def _default_source_paths(config: CloudMentorConfig) -> list[Path]:
    raw_files = [path for path in sorted(config.raw_dir.rglob("*")) if path.is_file()]
    if raw_files:
        return raw_files
    return _sample_source_paths(config)


def _sample_source_paths(config: CloudMentorConfig) -> list[Path]:
    return [path for path in sorted(config.sample_dir.rglob("*.json")) if path.is_file()]


def _write_chunks(path: Path, chunks: list[DocumentChunk]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"chunks": [chunk.to_dict() for chunk in chunks]}
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _write_vectors(path: Path, vectors: list[list[float]], backend_name: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"embedding_backend": backend_name, "vectors": vectors}
    path.write_text(json.dumps(payload), encoding="utf-8")


def _try_write_faiss_index(path: Path, vectors: list[list[float]]) -> bool:
    if not vectors:
        return False
    try:
        import faiss
        import numpy as np
    except ImportError:
        return False

    array = np.array(vectors, dtype="float32")
    index = faiss.IndexFlatIP(array.shape[1])
    index.add(array)
    path.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(path))
    return True
