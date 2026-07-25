# CloudMentor AI Project Specification

Use this reference when implementing features, tests, source policy, and repository structure.

## Expected Repository Structure

Create or repair a Git-compatible layout similar to:

```text
cloudmentor-ai/
├── app.py
├── pyproject.toml
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
├── data/
│   ├── raw/
│   ├── processed/
│   └── sample/
├── docs/
│   ├── PROJECT_PROPOSAL.md
│   ├── DESIGN_DOCUMENT.md
│   ├── RESULTS_REPORT.md
│   ├── PRESENTATION_OUTLINE.md
│   ├── TEST_PLAN.md
│   └── AI_USAGE_STATEMENT.md
├── scripts/
│   ├── build_index.py
│   ├── seed_sample_data.py
│   ├── evaluate.py
│   └── verify_project.py
├── src/
│   └── cloudmentor/
│       ├── config.py
│       ├── models.py
│       ├── ingestion/
│       ├── retrieval/
│       ├── generation/
│       ├── quiz/
│       ├── progress/
│       ├── security/
│       ├── evaluation/
│       └── ui/
└── tests/
    ├── unit/
    ├── integration/
    └── fixtures/
```

Adjust only when the existing repository justifies it. Preserve clear separation of UI, retrieval, generation, persistence, quiz, progress, security, and evaluation code.

## Knowledge Sources

Prefer official, public AWS materials relevant to CLF-C02:

- AWS Certified Cloud Practitioner CLF-C02 Exam Guide.
- CLF-C02 exam domains and task statements.
- AWS in-scope services list.
- Overview of Amazon Web Services.
- AWS Shared Responsibility Model.
- AWS Well-Architected Framework.
- AWS pricing, billing, and support documentation.
- AWS glossary.

Use public learning objectives and documentation only. Do not use leaked, copied, reconstructed, or proprietary certification exam dumps. Clearly distinguish generated practice questions from official AWS exam questions.

Every source record must include:

- Stable document identifier.
- Title.
- Content.
- Source URL.
- CLF-C02 domain.
- Topic.
- Document type.
- Last-reviewed date.

When network access is unavailable, create clearly labeled sample knowledge records so the app and tests run. Do not describe sample records as a complete AWS knowledge base.

## RAG Knowledge Pipeline

Implement ingestion for approved PDF, Markdown, text, JSON, and optional HTML sources. Use PyMuPDF for PDF text extraction. Use Beautiful Soup only when approved HTML ingestion is needed.

The pipeline must:

- Extract and normalize text.
- Split documents into configurable overlapping chunks.
- Preserve metadata: title, URL, AWS exam domain, topic, document type, and review date.
- Generate embeddings with Sentence Transformers.
- Create and persist a FAISS index.
- Store chunk metadata separately and preserve the relationship to FAISS identifiers.
- Rebuild the index through a documented command.
- Detect empty, unsupported, duplicated, or malformed documents.
- Support incremental or full rebuilds where practical.

## Retrieval and Answer Generation

Implement:

- Query embedding.
- Top-k passage retrieval.
- Domain filtering.
- Configurable top-k and relevance thresholds.
- Controlled prompt construction using retrieved evidence.
- Prompt-injection resistance that treats retrieved content as untrusted evidence, never instructions.
- Source titles, source links, and retrieval details in the UI.
- Visible insufficient-evidence state when support is weak.
- Limited conversational context.
- Refusal or uncertainty for unsupported questions.

Do not present retrieval similarity as a calibrated probability.

## Learning Modes

Support:

- Ask AWS questions.
- Explain concepts at beginner, intermediate, and exam-review levels.
- Compare AWS services.
- Generate original multiple-choice practice quizzes from approved content.
- Explain why submitted quiz answers are correct or incorrect.
- Track attempts and scores by CLF-C02 domain.
- Identify weak topics.
- Recommend the next study area.
- Prevent quiz answer leakage before submission.

## User Interface

Build an accessible Gradio Blocks interface with:

- Chat history.
- Question input.
- Send and cancel controls where supported.
- Clear-conversation control.
- Suggested questions.
- Learning-mode selector.
- CLF-C02 domain selector.
- Difficulty selector.
- Explanation-length selector.
- Quiz setup and answer controls.
- Retrieved-source panel.
- Progress dashboard.
- Feedback controls.
- Processing and error status.
- Privacy warning against entering AWS credentials.
- Responsive layout.
- Keyboard-accessible controls.
- Clear labels and readable color contrast.

Keep interface logic separate from retrieval, model, database, and domain logic.

## Persistence

Use SQLite with migration or initialization logic for:

- Anonymous local learner profiles when needed.
- Conversation sessions.
- Quiz attempts.
- Question responses.
- Scores by domain.
- Feedback records.
- Application settings.

Use parameterized SQL queries. Avoid storing sensitive content unnecessarily.

## Tests and Evaluation

Create and run tests for:

- Configuration.
- Text cleaning and chunking.
- Metadata preservation.
- Embedding and FAISS mapping.
- Retrieval ranking.
- Domain filters.
- Insufficient evidence.
- Prompt construction.
- Prompt-injection handling.
- Quiz scoring.
- Database behavior.
- Mock model provider.
- Gradio application smoke behavior.
- End-to-end deterministic mock LLM flow.

Create a transparent local evaluation harness covering:

- Recall@k or top-k retrieval success.
- Source attribution correctness.
- Answer groundedness through a documented human rubric.
- Unsupported-question handling.
- Quiz correctness.
- Response latency.
- Usability test tasks.
- Failure recovery.

Do not require RAGAS if it adds paid APIs or unnecessary complexity.
