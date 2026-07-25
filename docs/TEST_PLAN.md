# CloudMentor AI Test Plan

## Scope

Testing covers local mock-mode operation, ingestion, retrieval, generation prompting, quizzes, SQLite persistence, UI smoke behavior, evaluation, and verification.

## Automated Tests

- Configuration validation.
- Answer-mode validation for `rag_extractive`, `rag`, `llm_fallback`, and `llm_only`.
- Text cleaning and chunking.
- Metadata preservation.
- Embedding and FAISS identifier mapping through persisted chunk/vector files.
- Retrieval ranking.
- Official in-scope service catalog coverage.
- Domain filters.
- Insufficient-evidence handling.
- Prompt construction.
- Extractive RAG answer formatting and recommended learning links.
- Prompt-injection handling.
- Quiz scoring and answer leakage prevention.
- SQLite database initialization and progress persistence.
- Deterministic mock model behavior.
- Gradio or fallback UI creation.
- End-to-end deterministic mock flow.

## Commands

Preferred:

```bash
PYTHONPATH=src python -m pytest
PYTHONPATH=src python -m ruff check .
PYTHONPATH=src python scripts/build_index.py --sample --no-sentence-transformers
PYTHONPATH=src python scripts/evaluate.py --sample --mock
PYTHONPATH=src python scripts/verify_project.py
python skills/build-cloudmentor-ai/scripts/verify_cloudmentor_project.py .
```

Fallback when Pytest is unavailable:

```bash
PYTHONPATH=src python -m unittest discover tests
```

## Evaluation Tasks

- Query shared responsibility and verify the top results include the AWS Shared Responsibility Model sample.
- Query billing tools and verify AWS Billing and Cost Management appears.
- Query representative in-scope services such as Amazon Kendra, AWS WAF, AWS Step Functions, Amazon EBS, AWS Snow Family, and Amazon Route 53.
- Enable `rag_extractive` and verify answers are assembled from retrieved evidence with clickable recommended learning links.
- Ask an unsupported cooking question and verify the insufficient-evidence state.
- Enable `llm_fallback` and verify unsupported retrieval can produce an uncited local LLM fallback answer.
- Enable `llm_only` and verify retrieval details and citations are empty.
- Generate a quiz, submit an answer, and verify SQLite progress updates.
- Open the browser UI, send a question, review sources, submit feedback, and refresh progress.

## Metrics

- Recall@k on deterministic evaluation queries.
- Source attribution correctness by manual review.
- Groundedness using a human rubric: answer claims must be supported by cited evidence.
- Unsupported-question pass/fail.
- Quiz scoring pass/fail.
- Response latency from the local evaluation script.
- Failure recovery when model provider or index is unavailable.

## Environment-Dependent Exclusions

Full Gradio, Sentence Transformers, FAISS, PyMuPDF, Beautiful Soup, Ollama, and llama.cpp checks require those packages or services to be installed locally. Mock-mode and fallback UI tests should remain runnable without external services.
