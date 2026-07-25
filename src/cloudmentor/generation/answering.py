from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field, replace

from cloudmentor.config import CloudMentorConfig
from cloudmentor.generation.prompts import build_answer_prompt, build_llm_answer_prompt
from cloudmentor.generation.providers import LLMProvider, create_provider
from cloudmentor.models import AnswerResult, RetrievalHit
from cloudmentor.retrieval import RetrievalEngine
from cloudmentor.security import (
    contains_secret_like_value,
    escape_markdown_html,
    limit_text,
    redact_secret_like_values,
)

AI_SERVICE_ANCHOR_TERMS = {
    "agents",
    "bedrock",
    "comprehend",
    "guardrails",
    "kendra",
    "knowledge",
    "lex",
    "polly",
    "q",
    "rag",
    "rekognition",
    "sagemaker",
    "textract",
    "transcribe",
    "translate",
}
AI_SERVICE_OVERVIEW_DOC_IDS = {
    "aws-ai-ml-managed-services",
    "aws-genai-exam-context",
    "aws-bedrock-overview",
    "aws-bedrock-rag-knowledge-bases",
    "aws-amazon-q-overview",
    "aws-sagemaker-ai-overview",
    "aws-kendra-rag-search",
    "clf-c02-services-machine-learning",
}


@dataclass(slots=True)
class AnswerService:
    config: CloudMentorConfig
    retriever: RetrievalEngine = field(init=False)
    provider: LLMProvider = field(init=False)
    conversation_context: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.retriever = RetrievalEngine.from_config(self.config)
        self.provider = create_provider(self.config)

    def answer(
        self,
        question: str,
        *,
        mode: str = "Ask AWS questions",
        domain: str = "All Domains",
        difficulty: str = "Beginner",
        explanation_length: str = "Concise",
    ) -> AnswerResult:
        cleaned_question = limit_text(question.strip(), self.config.max_input_chars, label="question")
        if contains_secret_like_value(cleaned_question):
            return AnswerResult(
                answer=(
                    "CloudMentor AI cannot process credentials or secret-like values. "
                    "Remove access keys, tokens, passwords, or personal information before asking."
                ),
                citations=[],
                retrieval_details=[],
                insufficient_evidence=True,
            )

        if self.config.answer_mode == "llm_only":
            return self._llm_answer(
                cleaned_question,
                mode=mode,
                domain=domain,
                difficulty=difficulty,
                explanation_length=explanation_length,
            )

        hits = self.retriever.search(cleaned_question, domain=domain)
        hits = _filter_supported_hits(cleaned_question, hits)
        hits = _prioritize_hits_for_question(cleaned_question, hits)
        hits = _renumber_hits(hits)
        if not hits:
            if self.config.answer_mode == "llm_fallback":
                return self._llm_answer(
                    cleaned_question,
                    mode=mode,
                    domain=domain,
                    difficulty=difficulty,
                    explanation_length=explanation_length,
                )
            return self._insufficient(cleaned_question)
        if self.config.answer_mode == "llm_fallback" and not _has_meaningful_overlap(
            cleaned_question, hits
        ):
            return self._llm_answer(
                cleaned_question,
                mode=mode,
                domain=domain,
                difficulty=difficulty,
                explanation_length=explanation_length,
            )

        if self.config.answer_mode == "rag_extractive":
            return self._rag_extractive_answer(
                cleaned_question,
                hits,
                explanation_length=explanation_length,
            )

        return self._rag_answer(
            cleaned_question,
            hits,
            mode=mode,
            domain=domain,
            difficulty=difficulty,
            explanation_length=explanation_length,
        )

    def _rag_answer(
        self,
        question: str,
        hits: list[RetrievalHit],
        *,
        mode: str,
        domain: str,
        difficulty: str,
        explanation_length: str,
    ) -> AnswerResult:
        prompt = build_answer_prompt(
            question=question,
            hits=hits,
            mode=mode,
            domain=domain,
            difficulty=difficulty,
            explanation_length=explanation_length,
            conversation_context=self.conversation_context[-4:],
        )
        generated, _ = self._generate(prompt)

        answer = redact_secret_like_values(generated)
        citations = _citations_from_hits(hits)
        self._remember(question, answer)
        return AnswerResult(
            answer=answer,
            citations=citations,
            retrieval_details=[hit.to_dict() for hit in hits],
            insufficient_evidence=False,
            prompt=prompt,
        )

    def _rag_extractive_answer(
        self,
        question: str,
        hits: list[RetrievalHit],
        *,
        explanation_length: str,
    ) -> AnswerResult:
        selected = _select_extractive_sentences(
            question,
            hits,
            limit=_extractive_sentence_limit(explanation_length),
        )
        if not selected:
            selected = [(_first_sentence(hits[0].text), hits[0])]

        direct, direct_hit = selected[0]
        key_points = selected[1:]
        answer_hits = _unique_hits_from_selection(selected)
        primary_source = answer_hits[0]

        sections = [
            f"Direct answer: {direct} [{direct_hit.rank}]",
        ]
        if key_points:
            sections.append(
                "Key points:\n"
                + "\n".join(f"- {sentence} [{hit.rank}]" for sentence, hit in key_points)
            )
        sections.append(
            "**Recommended learning link:** "
            f"{_markdown_link(primary_source.title, primary_source.source_url)}"
        )
        sections.append("Citations:\n" + _citations_markdown(answer_hits))
        sections.append(f"Study tip: {_extractive_study_tip(question, primary_source)}")

        answer = redact_secret_like_values("\n\n".join(sections))
        citations = _citations_from_hits(answer_hits)
        self._remember(question, answer)
        return AnswerResult(
            answer=answer,
            citations=citations,
            retrieval_details=[hit.to_dict() for hit in hits],
            insufficient_evidence=False,
            prompt="rag_extractive mode builds answers directly from retrieved local evidence.",
        )

    def _llm_answer(
        self,
        question: str,
        *,
        mode: str,
        domain: str,
        difficulty: str,
        explanation_length: str,
    ) -> AnswerResult:
        prompt = build_llm_answer_prompt(
            question=question,
            mode=mode,
            domain=domain,
            difficulty=difficulty,
            explanation_length=explanation_length,
            answer_mode=self.config.answer_mode,
            conversation_context=self.conversation_context[-4:],
        )
        generated, provider_unavailable = self._generate(prompt)
        answer = redact_secret_like_values(generated)
        self._remember(question, answer)
        return AnswerResult(
            answer=answer,
            citations=[],
            retrieval_details=[],
            insufficient_evidence=provider_unavailable,
            prompt=prompt,
        )

    def _insufficient(self, question: str) -> AnswerResult:
        answer = (
            "Insufficient evidence: I could not find enough relevant AWS CLF-C02 source material "
            "in the local knowledge base to answer this confidently. Add approved AWS sources or "
            "rebuild the index, then try again."
        )
        self._remember(question, answer)
        return AnswerResult(answer=answer, citations=[], retrieval_details=[], insufficient_evidence=True)

    def _generate(self, prompt: str) -> tuple[str, bool]:
        try:
            return self.provider.generate(prompt, max_chars=self.config.max_output_chars), False
        except RuntimeError as exc:
            return (
                "The configured model provider is unavailable. "
                f"Provider error: {exc} Switch CLOUDMENTOR_MODEL_PROVIDER=mock, start the local "
                "model server, or configure the required hosted provider API key.",
                True,
            )

    def _remember(self, question: str, answer: str) -> None:
        self.conversation_context.append(f"User: {question}")
        self.conversation_context.append(f"Assistant: {answer[:500]}")
        self.conversation_context = self.conversation_context[-8:]


def _citations_from_hits(hits: list[RetrievalHit]) -> list[dict[str, object]]:
    citations: list[dict[str, object]] = []
    seen: set[str] = set()
    for hit in hits:
        if hit.doc_id in seen:
            continue
        seen.add(hit.doc_id)
        citations.append(
            {
                "title": hit.title,
                "url": hit.source_url,
                "domain": hit.domain,
                "topic": hit.topic,
                "rank": hit.rank,
            }
        )
    return citations


def _has_meaningful_overlap(question: str, hits: list[RetrievalHit]) -> bool:
    return bool(_filter_supported_hits(question, hits))


def _filter_supported_hits(question: str, hits: list[RetrievalHit]) -> list[RetrievalHit]:
    if _is_software_engineer_relevance_question(question):
        role_hits = [hit for hit in hits if hit.doc_id == "aws-clf-c02-software-engineer-relevance"]
        if role_hits:
            return role_hits
    if _is_certification_value_question(question):
        role_terms = {"developer", "developers", "engineer", "engineers"}
        if role_terms & _content_terms(question):
            role_hits = [
                hit
                for hit in hits
                if hit.doc_id == "aws-clf-c02-software-engineer-relevance"
            ]
            if role_hits:
                return role_hits
        benefit_hits = [hit for hit in hits if hit.doc_id == "aws-certification-benefits"]
        if benefit_hits:
            return benefit_hits
        return [
            hit
            for hit in hits
            if {"certification", "benefit"} & _content_terms(f"{hit.title} {hit.topic} {hit.text}")
        ]
    if _is_exam_scope_question(question) and "bedrock" in _content_terms(question):
        scope_hits = [hit for hit in hits if hit.doc_id == "aws-genai-exam-context"]
        if scope_hits:
            return scope_hits
    if _is_aws_ai_services_overview_question(question):
        overview_hits = [hit for hit in hits if hit.doc_id in AI_SERVICE_OVERVIEW_DOC_IDS]
        if overview_hits:
            return overview_hits
    query_terms = _content_terms(question)
    if not query_terms:
        return hits
    matching_hits = [
        hit
        for hit in hits
        if query_terms & _content_terms(f"{hit.title} {hit.topic} {hit.text}")
    ]
    anchor_terms = query_terms & AI_SERVICE_ANCHOR_TERMS
    if anchor_terms:
        anchored_hits = [
            hit
            for hit in matching_hits
            if anchor_terms & _content_terms(f"{hit.title} {hit.topic} {hit.text}")
        ]
        if anchored_hits:
            return anchored_hits
    return matching_hits


def _prioritize_hits_for_question(question: str, hits: list[RetrievalHit]) -> list[RetrievalHit]:
    if not hits:
        return hits
    if _is_exam_scope_question(question):
        return _stable_sort_hits(
            hits,
            lambda hit: 1 if hit.doc_id == "aws-genai-exam-context" else 0,
        )
    if not _is_definition_question(question):
        return hits

    query_terms = _content_terms(question)
    if not query_terms:
        return hits
    return _stable_sort_hits(hits, lambda hit: _definition_hit_score(query_terms, hit))


def _stable_sort_hits(
    hits: list[RetrievalHit], score: Callable[[RetrievalHit], int]
) -> list[RetrievalHit]:
    return [
        hit
        for _, _, hit in sorted(
            ((score(hit), -index, hit) for index, hit in enumerate(hits)),
            reverse=True,
        )
    ]


def _definition_hit_score(query_terms: set[str], hit: RetrievalHit) -> int:
    title_terms = _content_terms(hit.title)
    score = 10 * len(query_terms & title_terms)
    if {"overview", "concepts"} & title_terms:
        score += 2
    if hit.doc_id == "aws-genai-exam-context":
        score -= 20
    return score


def _renumber_hits(hits: list[RetrievalHit]) -> list[RetrievalHit]:
    return [replace(hit, rank=rank) for rank, hit in enumerate(hits, start=1)]


def _select_extractive_sentences(
    question: str,
    hits: list[RetrievalHit],
    *,
    limit: int,
) -> list[tuple[str, RetrievalHit]]:
    query_terms = _content_terms(question)
    scored: list[tuple[int, int, str, RetrievalHit]] = []
    seen_sentences: set[str] = set()
    order = 0
    for hit in hits:
        hit_terms = _content_terms(f"{hit.title} {hit.topic}")
        for sentence in _sentences(hit.text):
            cleaned = _clean_sentence(sentence)
            if not cleaned or cleaned.lower() in seen_sentences:
                continue
            seen_sentences.add(cleaned.lower())
            sentence_terms = _content_terms(cleaned)
            overlap = len(query_terms & sentence_terms)
            source_boost = max(0, 5 - hit.rank)
            title_boost = 3 if query_terms & hit_terms else 0
            score = (overlap * 10) + title_boost + source_boost
            scored.append((score, -order, cleaned, hit))
            order += 1

    scored.sort(reverse=True)
    selected = [(sentence, hit) for score, _, sentence, hit in scored if score > 0]
    if not selected:
        selected = [(sentence, hit) for _, _, sentence, hit in scored]
    return selected[:limit]


def _extractive_sentence_limit(explanation_length: str) -> int:
    normalized = explanation_length.strip().lower()
    if normalized == "detailed":
        return 5
    if normalized == "step-by-step":
        return 6
    return 3


def _unique_hits_from_selection(selected: list[tuple[str, RetrievalHit]]) -> list[RetrievalHit]:
    hits: list[RetrievalHit] = []
    seen: set[str] = set()
    for _, hit in selected:
        if hit.doc_id in seen:
            continue
        seen.add(hit.doc_id)
        hits.append(hit)
    return hits


def _citations_markdown(hits: list[RetrievalHit]) -> str:
    lines: list[str] = []
    seen: set[str] = set()
    for hit in hits:
        if hit.doc_id in seen:
            continue
        seen.add(hit.doc_id)
        lines.append(f"[{hit.rank}] {_markdown_link(hit.title, hit.source_url)}")
    return "\n".join(lines)


def _markdown_link(label: str, url: str) -> str:
    safe_label = _escape_markdown_link_label(escape_markdown_html(label.strip()))
    safe_url = url.strip().replace(" ", "%20").replace(")", "%29")
    if not re.match(r"^https?://", safe_url, flags=re.IGNORECASE):
        return safe_label
    return f"[{safe_label}]({safe_url})"


def _escape_markdown_link_label(value: str) -> str:
    return value.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")


def _extractive_study_tip(question: str, primary_source: RetrievalHit) -> str:
    terms = _content_terms(question)
    if terms & {"developer", "developers", "engineer", "engineers"}:
        return (
            "connect the cited concept to service choices, security responsibilities, "
            "cost tradeoffs, and the role-specific limits of CLF-C02."
        )
    if {"compare", "difference", "versus", "vs"} & terms:
        return (
            "turn the cited points into a small comparison table: use case, operating model, "
            "security responsibility, and cost signal."
        )
    return (
        f"review {primary_source.title}, then explain the concept in one sentence and map it "
        "to the matching CLF-C02 domain."
    )


def _sentences(value: str) -> list[str]:
    return [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", value) if sentence.strip()]


def _first_sentence(value: str) -> str:
    sentences = _sentences(value)
    return _clean_sentence(sentences[0]) if sentences else value.strip()


def _clean_sentence(value: str) -> str:
    cleaned = redact_secret_like_values(value.strip())
    if not cleaned or cleaned.startswith("-"):
        return ""
    return cleaned


def _content_terms(value: str) -> set[str]:
    stop_words = {
        "a",
        "an",
        "and",
        "amazon",
        "are",
        "aws",
        "can",
        "does",
        "even",
        "for",
        "how",
        "is",
        "of",
        "or",
        "relevance",
        "relevant",
        "why",
        "should",
        "clf",
        "clf-c02",
        "c02",
        "the",
        "this",
        "test",
        "tests",
        "to",
        "take",
        "taking",
        "used",
        "what",
        "which",
        "with",
    }
    return {
        token
        for token in re.findall(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", value.lower())
        if token not in stop_words and (token == "q" or len(token) > 1)
    }


def _is_certification_value_question(question: str) -> bool:
    tokens = set(re.findall(r"[a-zA-Z0-9][a-zA-Z0-9_-]+", question.lower()))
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


def _is_software_engineer_relevance_question(question: str) -> bool:
    tokens = set(re.findall(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", question.lower()))
    role_terms = {"developer", "developers", "engineer", "engineers", "software"}
    relevance_terms = {
        "benefit",
        "benefits",
        "important",
        "importance",
        "relevance",
        "relevant",
        "useful",
        "value",
        "valuable",
        "worth",
    }
    return bool(tokens & role_terms) and bool(tokens & relevance_terms)


def _is_aws_ai_services_overview_question(question: str) -> bool:
    tokens = set(re.findall(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", question.lower()))
    ai_terms = {"ai", "artificial", "intelligence", "machine", "ml", "generative", "genai"}
    service_terms = {"offer", "offers", "offered", "service", "services"}
    provider_terms = {"amazon", "aws"}
    return bool(tokens & ai_terms) and bool(tokens & service_terms) and bool(tokens & provider_terms)


def _is_definition_question(question: str) -> bool:
    return bool(re.search(r"\bwhat\s+(?:is|are)\b", question.lower()))


def _is_exam_scope_question(question: str) -> bool:
    tokens = set(re.findall(r"[a-zA-Z0-9][a-zA-Z0-9_-]+", question.lower()))
    return bool(
        tokens
        & {
            "clf",
            "clf-c02",
            "c02",
            "exam",
            "included",
            "in-scope",
            "listed",
            "scope",
            "test",
        }
    )
