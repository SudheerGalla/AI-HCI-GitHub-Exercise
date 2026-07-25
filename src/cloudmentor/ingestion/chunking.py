from __future__ import annotations

import hashlib

from cloudmentor.ingestion.text import compact_text
from cloudmentor.models import DocumentChunk, SourceRecord


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    cleaned = compact_text(text)
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: list[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        if end < len(cleaned):
            boundary = cleaned.rfind(". ", start, end)
            if boundary > start + chunk_size // 2:
                end = boundary + 1
        chunk = cleaned[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(cleaned):
            break
        start = max(end - overlap, start + 1)
    return chunks


def chunk_record(record: SourceRecord, *, chunk_size: int, overlap: int, start_faiss_id: int) -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []
    for offset, text in enumerate(chunk_text(record.content, chunk_size, overlap)):
        digest = hashlib.sha256(f"{record.doc_id}:{offset}:{text}".encode()).hexdigest()[:16]
        chunks.append(
            DocumentChunk(
                faiss_id=start_faiss_id + offset,
                chunk_id=f"{record.doc_id}:{digest}",
                doc_id=record.doc_id,
                title=record.title,
                text=text,
                source_url=record.source_url,
                domain=record.domain,
                topic=record.topic,
                document_type=record.document_type,
                last_reviewed=record.last_reviewed,
            )
        )
    return chunks
