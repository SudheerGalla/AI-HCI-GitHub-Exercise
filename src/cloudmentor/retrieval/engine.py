from __future__ import annotations

import re
from dataclasses import dataclass

from cloudmentor.config import CloudMentorConfig
from cloudmentor.models import CLF_C02_DOMAINS, DocumentChunk, RetrievalHit
from cloudmentor.retrieval.embeddings import cosine_similarity, create_embedding_backend
from cloudmentor.retrieval.indexer import build_index, load_chunks, load_vectors

TERM_RE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]*")


@dataclass(slots=True)
class RetrievalEngine:
    config: CloudMentorConfig
    chunks: list[DocumentChunk]
    vectors: list[list[float]]
    embedding_backend_name: str

    @classmethod
    def from_config(cls, config: CloudMentorConfig, *, auto_build: bool = True) -> RetrievalEngine:
        chunks = load_chunks(config.chunks_path)
        vectors, backend_name = load_vectors(config.vectors_path)
        if auto_build and (not chunks or not vectors or len(chunks) != len(vectors)):
            build_index(config, prefer_sentence_transformers=False)
            chunks = load_chunks(config.chunks_path)
            vectors, backend_name = load_vectors(config.vectors_path)
        return cls(config=config, chunks=chunks, vectors=vectors, embedding_backend_name=backend_name)

    def search(
        self,
        query: str,
        *,
        domain: str = "All Domains",
        top_k: int | None = None,
        threshold: float | None = None,
    ) -> list[RetrievalHit]:
        if not self.chunks or not self.vectors:
            return []
        if domain not in CLF_C02_DOMAINS:
            domain = "All Domains"

        backend = create_embedding_backend(self.config.embedding_model, prefer_sentence_transformers=False)
        retrieval_query = _expand_query_for_intent(query)
        query_vector = backend.embed([retrieval_query])[0]
        minimum = self.config.relevance_threshold if threshold is None else threshold
        desired = top_k or self.config.retrieval_top_k
        scored: list[tuple[float, DocumentChunk]] = []
        for chunk, vector in zip(self.chunks, self.vectors, strict=False):
            if domain != "All Domains" and chunk.domain != domain:
                continue
            score = _hybrid_score(retrieval_query, chunk, cosine_similarity(query_vector, vector))
            if score >= minimum:
                scored.append((score, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        hits: list[RetrievalHit] = []
        for rank, (score, chunk) in enumerate(scored[:desired], start=1):
            hits.append(
                RetrievalHit(
                    faiss_id=chunk.faiss_id,
                    chunk_id=chunk.chunk_id,
                    doc_id=chunk.doc_id,
                    title=chunk.title,
                    text=chunk.text,
                    source_url=chunk.source_url,
                    domain=chunk.domain,
                    topic=chunk.topic,
                    score=float(score),
                    rank=rank,
                )
            )
        return hits


def _hybrid_score(query: str, chunk: DocumentChunk, vector_score: float) -> float:
    query_terms = _normalized_terms(query)
    text_terms = _normalized_terms(f"{chunk.title} {chunk.topic} {chunk.text}")
    if not query_terms:
        return vector_score
    overlap = len(query_terms & text_terms) / len(query_terms)
    title_boost = 0.12 if _query_covers_title(query_terms, chunk.title) else 0.0
    phrase_boost = 0.08 if query.lower()[:24] in chunk.text.lower() else 0.0
    return min(1.0, (0.6 * vector_score) + (0.32 * overlap) + title_boost + phrase_boost)


def _expand_query_for_intent(query: str) -> str:
    if _is_aws_ai_services_query(query):
        return (
            f"{query} artificial intelligence machine learning generative AI AWS AI services "
            "Amazon Bedrock Amazon Bedrock Knowledge Bases Retrieval Augmented Generation RAG "
            "Amazon Q Amazon Q Developer Amazon SageMaker AI Amazon Kendra Amazon Comprehend "
            "Amazon Lex Amazon Polly Amazon Rekognition Amazon Textract Amazon Transcribe "
            "Amazon Translate foundation models guardrails agents managed AI ML services"
        )
    if _is_certification_value_query(query):
        role_context = ""
        if _is_software_engineer_query(query):
            role_context = (
                " software engineer developer builds deploys supports applications AWS DevOps security "
                "operations teams service choices cost security tradeoffs foundational cloud literacy "
                "not deep software development coding architecture troubleshooting implementation"
            )
        return (
            f"{query} AWS Certification Benefits benefit passing AWS Certified Cloud Practitioner exam "
            "validates foundational AWS Cloud knowledge industry-recognized credential credibility "
            "confidence digital badges exam discount voucher recertification event recognition"
            f"{role_context}"
        )
    return query


def _is_aws_ai_services_query(query: str) -> bool:
    tokens = set(TERM_RE.findall(query.lower()))
    ai_terms = {"ai", "artificial", "intelligence", "machine", "ml", "generative", "genai"}
    service_terms = {"offer", "offers", "offered", "service", "services"}
    provider_terms = {"amazon", "aws"}
    return bool(tokens & ai_terms) and bool(tokens & service_terms) and bool(tokens & provider_terms)


def _is_certification_value_query(query: str) -> bool:
    tokens = set(TERM_RE.findall(query.lower()))
    value_terms = {"benefit", "benefits", "important", "importance", "value", "valuable", "worth", "why"}
    exam_terms = {
        "certification",
        "certified",
        "clf",
        "clf-c02",
        "c02",
        "cloud",
        "cloud-practitioner",
        "exam",
        "practitioner",
        "test",
    }
    return bool(tokens & value_terms) and bool(tokens & exam_terms)


def _is_software_engineer_query(query: str) -> bool:
    tokens = set(TERM_RE.findall(query.lower()))
    return bool(tokens & {"developer", "developers", "engineer", "engineers", "software"})


def _normalized_terms(value: str) -> set[str]:
    stop_words = {
        "the",
        "and",
        "amazon",
        "are",
        "a",
        "an",
        "is",
        "on",
        "or",
        "for",
        "with",
        "which",
        "what",
        "how",
        "does",
        "why",
        "should",
        "aws",
        "clf",
        "c02",
        "take",
        "taking",
        "test",
        "tests",
        "this",
    }
    terms: set[str] = set()
    for token in TERM_RE.findall(value.lower()):
        token = token.strip("_-")
        if token in stop_words or (token != "q" and len(token) < 3):
            continue
        if token.endswith("s") and len(token) > 4:
            token = token[:-1]
        terms.add(token)
    return terms


def _query_covers_title(query_terms: set[str], title: str) -> bool:
    title_terms = _normalized_terms(title) - {
        "concept",
        "context",
        "overview",
        "service",
        "services",
        "summary",
    }
    return bool(title_terms) and title_terms <= query_terms
