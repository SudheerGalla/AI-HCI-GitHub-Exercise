from __future__ import annotations

from datetime import date
from urllib.parse import urlparse

from cloudmentor.models import CLF_C02_DOMAINS, SourceRecord


class SourceValidationError(ValueError):
    pass


def validate_record(record: SourceRecord) -> None:
    missing = [
        name
        for name in [
            "doc_id",
            "title",
            "content",
            "source_url",
            "domain",
            "topic",
            "document_type",
            "last_reviewed",
        ]
        if not getattr(record, name)
    ]
    if missing:
        raise SourceValidationError(f"{record.doc_id or '<unknown>'} missing: {', '.join(missing)}")
    if record.domain not in CLF_C02_DOMAINS[1:]:
        raise SourceValidationError(f"{record.doc_id} has unsupported CLF-C02 domain: {record.domain}")
    parsed = urlparse(record.source_url)
    if parsed.scheme == "file":
        return
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise SourceValidationError(f"{record.doc_id} has invalid source_url")
    if len(record.content.strip()) < 80:
        raise SourceValidationError(f"{record.doc_id} has too little content")
    try:
        date.fromisoformat(record.last_reviewed)
    except ValueError as exc:
        raise SourceValidationError(f"{record.doc_id} last_reviewed must be YYYY-MM-DD") from exc
