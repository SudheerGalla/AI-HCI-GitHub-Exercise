from __future__ import annotations

import json
from pathlib import Path

from cloudmentor.ingestion.text import normalize_text
from cloudmentor.ingestion.validation import SourceValidationError, validate_record
from cloudmentor.models import SourceRecord

SUPPORTED_EXTENSIONS = {".json", ".md", ".markdown", ".txt", ".pdf", ".html", ".htm"}


def load_source_records(paths: list[Path]) -> tuple[list[SourceRecord], list[str]]:
    records: list[SourceRecord] = []
    errors: list[str] = []
    seen_doc_ids: set[str] = set()
    seen_content: set[str] = set()

    for path in paths:
        if path.is_dir():
            child_paths = [child for child in sorted(path.rglob("*")) if child.is_file()]
        else:
            child_paths = [path]

        for child in child_paths:
            if child.suffix.lower() not in SUPPORTED_EXTENSIONS:
                errors.append(f"Unsupported document type: {child}")
                continue
            try:
                for record in _load_path(child):
                    record.content = normalize_text(record.content)
                    validate_record(record)
                    content_key = record.content.lower()
                    if record.doc_id in seen_doc_ids:
                        errors.append(f"Duplicate doc_id skipped: {record.doc_id}")
                        continue
                    if content_key in seen_content:
                        errors.append(f"Duplicate content skipped: {record.doc_id}")
                        continue
                    seen_doc_ids.add(record.doc_id)
                    seen_content.add(content_key)
                    records.append(record)
            except (OSError, json.JSONDecodeError, SourceValidationError, ValueError) as exc:
                errors.append(f"{child}: {exc}")

    return records, errors


def _load_path(path: Path) -> list[SourceRecord]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        values = payload if isinstance(payload, list) else payload.get("records", [])
        return [SourceRecord.from_dict(item) for item in values]
    if suffix in {".md", ".markdown", ".txt"}:
        return [_record_from_plain_text(path, path.read_text(encoding="utf-8"))]
    if suffix == ".pdf":
        return [_record_from_plain_text(path, _extract_pdf_text(path))]
    if suffix in {".html", ".htm"}:
        return [_record_from_plain_text(path, _extract_html_text(path))]
    raise ValueError(f"Unsupported extension: {path.suffix}")


def _record_from_plain_text(path: Path, content: str) -> SourceRecord:
    return SourceRecord(
        doc_id=path.stem,
        title=path.stem.replace("-", " ").replace("_", " ").title(),
        content=content,
        source_url=f"file://{path.resolve()}",
        domain="Cloud Concepts",
        topic="Imported local source",
        document_type=path.suffix.lstrip(".") or "text",
        last_reviewed="2026-07-25",
    )


def _extract_pdf_text(path: Path) -> str:
    try:
        import fitz  # PyMuPDF
    except ImportError as exc:
        raise ValueError("PyMuPDF is required for PDF ingestion. Install PyMuPDF first.") from exc

    parts: list[str] = []
    with fitz.open(path) as doc:
        for page in doc:
            parts.append(page.get_text())
    return "\n".join(parts)


def _extract_html_text(path: Path) -> str:
    try:
        from bs4 import BeautifulSoup
    except ImportError as exc:
        raise ValueError("beautifulsoup4 is required for HTML ingestion. Install beautifulsoup4 first.") from exc

    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="ignore"), "html.parser")
    for element in soup(["script", "style", "noscript"]):
        element.decompose()
    return soup.get_text(separator=" ")
