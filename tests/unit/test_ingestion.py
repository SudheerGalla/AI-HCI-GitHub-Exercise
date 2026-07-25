from __future__ import annotations

import unittest

from cloudmentor.ingestion.chunking import chunk_record, chunk_text
from cloudmentor.ingestion.text import normalize_text
from cloudmentor.ingestion.validation import validate_record
from cloudmentor.models import SourceRecord


class IngestionTests(unittest.TestCase):
    def test_normalize_and_chunk_text(self) -> None:
        text = "AWS   cloud\n\n\ncomputing offers pay-as-you-go pricing. " * 20
        normalized = normalize_text(text)
        chunks = chunk_text(normalized, chunk_size=220, overlap=30)
        self.assertNotIn("   ", normalized)
        self.assertGreater(len(chunks), 1)

    def test_metadata_is_preserved_in_chunks(self) -> None:
        record = SourceRecord(
            doc_id="doc",
            title="Title",
            content="AWS shared responsibility model explains customer and AWS responsibilities. " * 12,
            source_url="https://example.com/aws",
            domain="Security and Compliance",
            topic="Shared responsibility",
            document_type="sample",
            last_reviewed="2026-07-25",
        )
        validate_record(record)
        chunks = chunk_record(record, chunk_size=250, overlap=30, start_faiss_id=7)
        self.assertEqual(chunks[0].domain, "Security and Compliance")
        self.assertEqual(chunks[0].faiss_id, 7)


if __name__ == "__main__":
    unittest.main()
