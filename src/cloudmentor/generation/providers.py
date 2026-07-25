from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Protocol

from cloudmentor.config import CloudMentorConfig
from cloudmentor.generation.huggingface_provider import HuggingFaceProvider


class LLMProvider(Protocol):
    name: str

    def generate(self, prompt: str, *, max_chars: int) -> str:
        ...


@dataclass(slots=True)
class MockProvider:
    name: str = "deterministic-mock"

    def generate(self, prompt: str, *, max_chars: int) -> str:
        evidence_blocks = _evidence_blocks_from_prompt(prompt)
        question = _question_from_prompt(prompt)
        if not evidence_blocks:
            return _mock_llm_answer(question, prompt, max_chars)

        selected = _select_evidence_sentences(question, evidence_blocks)
        direct = selected[0] if selected else _first_sentence(evidence_blocks[0]["evidence"])
        rationale = " ".join(selected[1:3])
        citations = _citation_text(evidence_blocks)
        study_tip = _study_tip(question, evidence_blocks)
        body = (
            f"Direct answer: {direct} [{evidence_blocks[0]['number']}]\n\n"
            f"Rationale: {rationale or direct} [{evidence_blocks[0]['number']}]\n\n"
            f"Citations: {citations}\n\n"
            f"Study tip: {study_tip}"
        )
        return body[:max_chars]


@dataclass(slots=True)
class OllamaProvider:
    config: CloudMentorConfig
    name: str = "ollama"

    def generate(self, prompt: str, *, max_chars: int) -> str:
        endpoint = self.config.provider_url.rstrip("/") + "/api/generate"
        payload = {
            "model": self.config.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": self.config.generation_max_tokens,
                "temperature": self.config.generation_temperature,
            },
        }
        return _post_json(endpoint, payload, self.config.provider_timeout_seconds)[:max_chars]


@dataclass(slots=True)
class LlamaCppProvider:
    config: CloudMentorConfig
    name: str = "llama_cpp"

    def generate(self, prompt: str, *, max_chars: int) -> str:
        endpoint = self.config.provider_url.rstrip("/") + "/completion"
        payload = {
            "prompt": prompt,
            "n_predict": self.config.generation_max_tokens,
            "temperature": self.config.generation_temperature,
        }
        return _post_json(endpoint, payload, self.config.provider_timeout_seconds)[:max_chars]


@dataclass(slots=True)
class OpenAIProvider:
    config: CloudMentorConfig
    name: str = "openai"

    def generate(self, prompt: str, *, max_chars: int) -> str:
        _require_api_key(self.config, "CLOUDMENTOR_OPENAI_API_KEY")
        payload = {
            "model": self.config.model_name,
            "input": prompt,
            "max_output_tokens": self.config.generation_max_tokens,
            "temperature": self.config.generation_temperature,
        }
        data = _post_json_data(
            self.config.provider_url,
            payload,
            self.config.provider_timeout_seconds,
            headers={"Authorization": f"Bearer {self.config.provider_api_key}"},
        )
        return _extract_generated_text(data)[:max_chars]


@dataclass(slots=True)
class GeminiProvider:
    config: CloudMentorConfig
    name: str = "gemini"

    def generate(self, prompt: str, *, max_chars: int) -> str:
        _require_api_key(self.config, "CLOUDMENTOR_GEMINI_API_KEY")
        payload = {
            "model": self.config.model_name,
            "input": prompt,
            "generation_config": {
                "max_output_tokens": self.config.generation_max_tokens,
                "temperature": self.config.generation_temperature,
            },
        }
        data = _post_json_data(
            self.config.provider_url,
            payload,
            self.config.provider_timeout_seconds,
            headers={"x-goog-api-key": self.config.provider_api_key},
        )
        return _extract_generated_text(data)[:max_chars]


@dataclass(slots=True)
class XAIProvider:
    config: CloudMentorConfig
    name: str = "xai"

    def generate(self, prompt: str, *, max_chars: int) -> str:
        _require_api_key(self.config, "CLOUDMENTOR_XAI_API_KEY")
        payload = {
            "model": self.config.model_name,
            "input": prompt,
            "max_output_tokens": self.config.generation_max_tokens,
            "temperature": self.config.generation_temperature,
        }
        data = _post_json_data(
            self.config.provider_url,
            payload,
            self.config.provider_timeout_seconds,
            headers={"Authorization": f"Bearer {self.config.provider_api_key}"},
        )
        return _extract_generated_text(data)[:max_chars]


def create_provider(config: CloudMentorConfig) -> LLMProvider:
    if config.model_provider == "ollama":
        return OllamaProvider(config)
    if config.model_provider == "llama_cpp":
        return LlamaCppProvider(config)
    if config.model_provider == "openai":
        return OpenAIProvider(config)
    if config.model_provider == "gemini":
        return GeminiProvider(config)
    if config.model_provider == "xai":
        return XAIProvider(config)
    if config.model_provider == "huggingface":
        return HuggingFaceProvider(config)
    return MockProvider()


def _question_from_prompt(prompt: str) -> str:
    question_match = re.search(r"Question: (.+)", prompt)
    return question_match.group(1).strip() if question_match else "the question"


def _citation_text(evidence_blocks: list[dict[str, str]]) -> str:
    citations: list[str] = []
    seen_titles: set[str] = set()
    for block in evidence_blocks:
        if block["title"] in seen_titles:
            continue
        seen_titles.add(block["title"])
        citations.append(f"[{block['number']}] {block['title']}")
        if len(citations) == 3:
            break
    return ", ".join(citations)


def _study_tip(question: str, evidence_blocks: list[dict[str, str]]) -> str:
    terms = _content_terms(question)
    titles = " ".join(block["title"] for block in evidence_blocks)
    if "q" in terms and "Amazon Q Developer" in titles:
        return (
            "compare Amazon Q Developer for builders with Amazon Q Business for enterprise knowledge, "
            "and remember that Amazon Q is listed under CLF-C02 Machine Learning services."
        )
    if terms & {"developer", "developers", "engineer", "engineers"}:
        return (
            "map each CLF-C02 domain to engineering decisions you make: choosing core services, "
            "understanding shared responsibility, spotting cost and security tradeoffs, and knowing "
            "that CLF-C02 is a foundation before deeper role-based AWS certifications."
        )
    return (
        "connect the service or concept to its CLF-C02 domain and practice explaining which "
        "responsibilities belong to AWS and which belong to the customer."
    )


def _mock_llm_answer(question: str, prompt: str, max_chars: int) -> str:
    if not _looks_like_aws_exam_question(question):
        body = (
            "Direct answer: This question is outside CloudMentor AI's AWS Cloud Practitioner study scope.\n\n"
            "Rationale: LLM fallback mode is intended for AWS Cloud, cloud computing, and CLF-C02 exam "
            "preparation questions.\n\n"
            "LLM note: No local source citation is available for this response.\n\n"
            "Study tip: Ask about an AWS service, pricing concept, security responsibility, or CLF-C02 domain."
        )
        return body[:max_chars]

    answer_mode = _answer_mode_from_prompt(prompt)
    body = (
        f"Direct answer: Mock {answer_mode} mode received the AWS study question '{question}' and would "
        "ask the configured local LLM provider to answer from general AWS knowledge.\n\n"
        "Rationale: No retrieved local source evidence was supplied with this prompt, so the response is "
        "not source-grounded.\n\n"
        "LLM note: No local source citation is available for this response. Use an Ollama or llama.cpp "
        "provider for real model-generated answers.\n\n"
        "Study tip: Prefer RAG answers with citations for exam facts, and use LLM fallback for broader "
        "explanations or follow-up tutoring."
    )
    return body[:max_chars]


def _looks_like_aws_exam_question(question: str) -> bool:
    if re.search(r"\b(amazon|aws)\b", question, flags=re.IGNORECASE):
        return True
    terms = {
        "amazon",
        "aws",
        "ai",
        "artificial",
        "bedrock",
        "cloud",
        "compute",
        "database",
        "ec2",
        "exam",
        "foundation",
        "generative",
        "iam",
        "lambda",
        "llm",
        "machine",
        "ml",
        "model",
        "network",
        "pricing",
        "rag",
        "s3",
        "sagemaker",
        "security",
        "storage",
        "vpc",
    }
    return bool(_content_terms(question) & terms)


def _answer_mode_from_prompt(prompt: str) -> str:
    match = re.search(r"Answer mode: ([a-z_]+)", prompt)
    return match.group(1) if match else "llm"


def _evidence_blocks_from_prompt(prompt: str) -> list[dict[str, str]]:
    pattern = re.compile(
        r"\[(?P<number>\d+)\] Title: (?P<title>[^\n]+)\n"
        r"URL: (?P<url>[^\n]+)\n"
        r"Domain: (?P<domain>[^\n]+)\n"
        r"Topic: (?P<topic>[^\n]+)\n"
        r"Evidence: (?P<evidence>.*?)(?=\n\n\[\d+\] Title:|\n\nWrite the answer with:|\Z)",
        re.DOTALL,
    )
    return [
        {
            "number": match.group("number").strip(),
            "title": match.group("title").strip(),
            "evidence": _collapse_whitespace(match.group("evidence")),
        }
        for match in pattern.finditer(prompt)
    ]


def _select_evidence_sentences(question: str, evidence_blocks: list[dict[str, str]]) -> list[str]:
    query_terms = _content_terms(question)
    scored: list[tuple[int, int, str]] = []
    ordered_sentences: list[str] = []
    for block_index, block in enumerate(evidence_blocks):
        for sentence_index, sentence in enumerate(_sentences(block["evidence"])):
            ordered_sentences.append(sentence)
            overlap = len(query_terms & _content_terms(sentence))
            scored.append((overlap, -(block_index * 100 + sentence_index), sentence))
    scored.sort(reverse=True)
    selected = [sentence for overlap, _, sentence in scored if overlap > 0]
    if not selected:
        selected = [_first_sentence(evidence_blocks[0]["evidence"])]
    for sentence in ordered_sentences:
        if len(selected) >= 3:
            break
        if sentence not in selected:
            selected.append(sentence)
    return selected


def _content_terms(value: str) -> set[str]:
    stop_words = {
        "a",
        "an",
        "and",
        "amazon",
        "are",
        "aws",
        "does",
        "for",
        "how",
        "is",
        "of",
        "or",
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
        "what",
        "which",
        "with",
    }
    return {
        token
        for token in re.findall(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", value.lower())
        if token not in stop_words and (token == "q" or len(token) > 1)
    }


def _sentences(value: str) -> list[str]:
    return [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", value) if sentence.strip()]


def _first_sentence(value: str) -> str:
    sentences = _sentences(value)
    return sentences[0] if sentences else value


def _collapse_whitespace(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def _require_api_key(config: CloudMentorConfig, provider_env_name: str) -> None:
    if not config.provider_api_key:
        raise RuntimeError(
            f"{provider_env_name} or CLOUDMENTOR_PROVIDER_API_KEY is required for "
            f"CLOUDMENTOR_MODEL_PROVIDER={config.model_provider}."
        )


def _post_json(endpoint: str, payload: dict[str, object], timeout: int) -> str:
    data = _post_json_data(endpoint, payload, timeout)
    if "response" in data:
        return str(data["response"])
    if "content" in data:
        return str(data["content"])
    if "choices" in data and data["choices"]:
        return str(data["choices"][0].get("text", ""))
    return json.dumps(data)


def _post_json_data(
    endpoint: str,
    payload: dict[str, object],
    timeout: int,
    *,
    headers: dict[str, str] | None = None,
) -> dict[str, object]:
    request_headers = {"Content-Type": "application/json"}
    request_headers.update(headers or {})
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers=request_headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"Model provider request failed with HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Model provider request failed: {exc}") from exc

    if not isinstance(data, dict):
        raise RuntimeError("Model provider returned an unexpected non-object JSON response.")
    return data


def _extract_generated_text(data: object) -> str:
    if isinstance(data, dict):
        for key in ("output_text", "outputText", "text", "response", "content"):
            value = data.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        if isinstance(data.get("choices"), list):
            choice_text = _extract_text_from_choices(data["choices"])
            if choice_text:
                return choice_text
        collected: list[str] = []
        for key in ("output", "candidates", "steps"):
            value = data.get(key)
            if isinstance(value, list):
                collected.extend(_collect_text_values(value))
        if collected:
            return "\n".join(collected).strip()
    if isinstance(data, list):
        collected = _collect_text_values(data)
        if collected:
            return "\n".join(collected).strip()
    raise RuntimeError("Model provider response did not contain generated text.")


def _extract_text_from_choices(choices: list[object]) -> str:
    collected: list[str] = []
    for choice in choices:
        if not isinstance(choice, dict):
            continue
        message = choice.get("message")
        if isinstance(message, dict):
            content = message.get("content")
            if isinstance(content, str) and content.strip():
                collected.append(content.strip())
        text = choice.get("text")
        if isinstance(text, str) and text.strip():
            collected.append(text.strip())
    return "\n".join(collected).strip()


def _collect_text_values(value: object) -> list[str]:
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    if isinstance(value, list):
        collected: list[str] = []
        for item in value:
            collected.extend(_collect_text_values(item))
        return collected
    if isinstance(value, dict):
        collected = []
        for key, child in value.items():
            if key in {"text", "output_text", "outputText"} and isinstance(child, str):
                collected.append(child.strip())
            elif isinstance(child, dict | list):
                collected.extend(_collect_text_values(child))
        return [text for text in collected if text]
    return []
