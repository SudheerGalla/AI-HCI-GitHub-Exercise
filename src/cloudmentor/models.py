from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Any

CLF_C02_DOMAINS = [
    "All Domains",
    "Cloud Concepts",
    "Security and Compliance",
    "Cloud Technology and Services",
    "Billing, Pricing, and Support",
]


@dataclass(slots=True)
class SourceRecord:
    doc_id: str
    title: str
    content: str
    source_url: str
    domain: str
    topic: str
    document_type: str
    last_reviewed: str

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> SourceRecord:
        return cls(
            doc_id=str(value.get("doc_id", "")).strip(),
            title=str(value.get("title", "")).strip(),
            content=str(value.get("content", "")).strip(),
            source_url=str(value.get("source_url", "")).strip(),
            domain=str(value.get("domain", "")).strip(),
            topic=str(value.get("topic", "")).strip(),
            document_type=str(value.get("document_type", "")).strip(),
            last_reviewed=str(value.get("last_reviewed", "")).strip(),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class DocumentChunk:
    faiss_id: int
    chunk_id: str
    doc_id: str
    title: str
    text: str
    source_url: str
    domain: str
    topic: str
    document_type: str
    last_reviewed: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class RetrievalHit:
    faiss_id: int
    chunk_id: str
    doc_id: str
    title: str
    text: str
    source_url: str
    domain: str
    topic: str
    score: float
    rank: int

    def citation_label(self) -> str:
        return f"{self.title} ({self.topic})"

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["score"] = round(float(self.score), 4)
        return data


@dataclass(slots=True)
class AnswerResult:
    answer: str
    citations: list[dict[str, Any]]
    retrieval_details: list[dict[str, Any]]
    insufficient_evidence: bool
    prompt: str = ""


@dataclass(slots=True)
class QuizQuestion:
    question_id: str
    question: str
    options: dict[str, str]
    correct_option: str
    explanation: str
    domain: str
    topic: str
    difficulty: str
    source_doc_ids: list[str] = field(default_factory=list)

    def without_answer(self) -> dict[str, Any]:
        return {
            "question_id": self.question_id,
            "question": self.question,
            "options": self.options,
            "domain": self.domain,
            "topic": self.topic,
            "difficulty": self.difficulty,
            "source_doc_ids": self.source_doc_ids,
            "notice": "Generated practice question based on public AWS learning objectives; not an official AWS exam question.",
        }


@dataclass(slots=True)
class QuizResult:
    question_id: str
    selected_option: str
    correct_option: str
    is_correct: bool
    explanation: str
    domain: str
    topic: str


def utc_now_iso() -> str:
    return datetime.now(tz=UTC).replace(microsecond=0).isoformat()
