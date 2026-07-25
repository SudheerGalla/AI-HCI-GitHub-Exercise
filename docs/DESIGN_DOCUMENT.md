# CloudMentor AI Design Document

## Problem Context

Cloud Practitioner learners need an interface that combines question answering, source review, quiz practice, and progress tracking without exposing credentials or depending on paid APIs.

## Functional Requirements

- Ingest approved AWS learning records.
- Build a local retrieval index.
- Answer learner questions with citations.
- Decline unsupported questions when evidence is insufficient in local RAG modes.
- Provide a `rag_extractive` mode that assembles answers directly from retrieved passages and includes a recommended learning URL in the chat answer.
- Optionally use `llm_fallback` or `llm_only` answer modes for uncited no-token local LLM tutoring.
- Generate original multiple-choice practice questions.
- Explain correct and incorrect quiz answers after submission.
- Track attempts and scores by CLF-C02 domain.
- Collect local feedback.
- Provide a browser UI.

## Nonfunctional Requirements

- Run locally in deterministic mock mode.
- Avoid hard-coded secrets and cloud credentials.
- Keep UI, retrieval, model, quiz, and persistence logic separated.
- Provide clear errors for missing model, database, or index dependencies.
- Preserve readable color contrast and keyboard-accessible controls.

## Inputs and Outputs

Inputs include source records, learner questions, UI selector values, answer-mode configuration, quiz answers, and feedback. Outputs include grounded answers, optional uncited LLM fallback answers, citations, retrieval details, quiz results, progress summaries, and local evaluation reports.

## Architecture

```mermaid
flowchart TD
    A[Approved AWS records] --> B[Loaders and validators]
    B --> C[Text normalization]
    C --> D[Overlapping chunks]
    D --> E[Embedding backend]
    E --> F[FAISS or JSON vector index]
    F --> G[RetrievalEngine]
    H[Browser UI] --> I[CloudMentorApplication]
    I --> G
    I --> J[AnswerService]
    I --> K[QuizEngine]
    I --> L[(SQLite ProgressStore)]
    G --> J
    J --> M[Optional model provider]
    J --> N[Extractive answer builder]
```

## Offline Indexing Flow

```mermaid
sequenceDiagram
    participant CLI as build_index.py
    participant Loader as Ingestion loaders
    participant Chunker as Chunker
    participant Embed as Embedding backend
    participant Store as Processed files
    CLI->>Loader: Load approved sources
    Loader->>Chunker: Validated records
    Chunker->>Embed: Chunk text
    Embed->>Store: Persist vectors and chunk metadata
```

## Runtime RAG Flow

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant App
    participant Retriever
    participant LLM as Optional provider
    participant Extract as Extractive builder
    participant DB as SQLite
    User->>UI: Ask question
    UI->>App: Question and controls
    App->>Retriever: Search local index
    Retriever-->>App: Ranked evidence
    App->>Extract: Assemble answer from evidence in rag_extractive mode
    App->>LLM: Controlled prompt with evidence in model-backed modes
    Extract-->>App: Source-faithful answer and learning link
    LLM-->>App: Draft answer
    App->>DB: Store message and citations
    App-->>UI: Answer, sources, status
```

## Answer Modes

- `rag_extractive`: Search the local index and answer directly from retrieved evidence without calling a model provider. This is the default recommended mode for exam-prep facts and includes a recommended learning URL in the chat answer.
- `rag`: Search the local index, build a controlled evidence prompt, and ask the configured model provider to generate a cited answer.
- `llm_fallback`: Search the local index first; if retrieval has no hits, ask the configured local LLM and label the response as uncited.
- `llm_only`: Skip retrieval and ask the configured local LLM directly. This mode does not return local source citations.

`CLOUDMENTOR_MODEL_PROVIDER=local` is a no-token alias for local Ollama. `CLOUDMENTOR_MODEL_PROVIDER=llama_cpp` targets a local llama.cpp-compatible server. Hosted providers remain optional and require provider-specific API keys.

## Interface Design

The interface contains chat history, question input, send/cancel/clear controls, suggested questions, selectors for learning mode, domain, difficulty, explanation length, quiz controls, source details, progress dashboard, feedback controls, status text, and a privacy warning.

## HCI Principles

- Keep core tasks visible on one page.
- Use explicit labels for keyboard and screen-reader navigation.
- Provide immediate processing and error status.
- Avoid answer leakage by hiding quiz answers before submission.
- Show sources next to answers so learners can inspect evidence.

## Database Design

SQLite tables support learner profiles, conversation sessions, messages, quiz attempts, question responses, domain scores, feedback, and application settings. Queries are parameterized through `sqlite3` placeholders.

## Security

The app validates configuration, limits input length, detects credential-like values, redacts secret-like text, treats retrieved content as untrusted evidence, avoids hard-coded secrets, and does not require AWS credentials.

## Limitations

The sample knowledge base includes summary-level coverage of the official CLF-C02 in-scope service names but is not comprehensive AWS documentation. Full semantic retrieval quality depends on installing Sentence Transformers and FAISS. Local model quality depends on the user's installed model and hardware.

## References

Amazon Web Services. (n.d.). *AWS Certified Cloud Practitioner (CLF-C02)*. AWS Documentation. https://docs.aws.amazon.com/aws-certification/latest/cloud-practitioner-02/cloud-practitioner-02.html

Amazon Web Services. (n.d.). *AWS Glossary*. AWS Documentation. https://docs.aws.amazon.com/glossary/latest/reference/glos-chap.html

Amazon Web Services. (2024, November 6). *AWS Well-Architected Framework*. AWS Documentation. https://docs.aws.amazon.com/wellarchitected/2025-02-25/framework/welcome.html
