# CloudMentor AI Project Proposal

## Problem

Learners preparing for AWS Certified Cloud Practitioner CLF-C02 often need to connect broad AWS concepts, exam domains, service categories, billing topics, and security responsibilities. General chatbots may answer without citing current AWS documentation, and static study notes do not adapt to learner progress.

## Goal

CloudMentor AI aims to provide a local, source-grounded learning assistant that answers AWS Cloud Practitioner questions, cites retrieved evidence, generates original practice questions, explains answers, and tracks local progress by CLF-C02 domain.

## RAG Approach

The project uses Retrieval-Augmented Generation. Approved AWS learning records are ingested, normalized, chunked, embedded, and indexed locally. At runtime, a learner question is embedded and matched against indexed chunks. The answer generator receives only the question, selected learning mode, and retrieved evidence. If evidence is weak, the system returns an insufficient-evidence state instead of unsupported claims.

## Technologies

- Python 3.11-compatible modular application code.
- Gradio Blocks for the preferred browser interface.
- Standard-library fallback web server for dependency-limited local demonstrations.
- Sentence Transformers for embeddings when installed.
- FAISS for vector retrieval when installed.
- SQLite for local progress, quiz, conversation, feedback, and setting persistence.
- PyMuPDF for approved PDF ingestion.
- Beautiful Soup for approved HTML ingestion when needed.
- Ollama or llama.cpp for local open-weight model inference.
- Deterministic mock model provider for tests and demonstrations.

## Development Plan

1. Build the modular project structure.
2. Add sample AWS source records and ingestion validation.
3. Implement chunking, embeddings, index persistence, and retrieval.
4. Implement prompt construction and model-provider abstraction.
5. Implement quiz generation, scoring, and SQLite progress tracking.
6. Build the accessible browser UI.
7. Add automated tests and local evaluation scripts.
8. Document installation, operation, testing, limitations, and attribution.

## Expected Outcome

The expected outcome is a locally runnable prototype that can answer sample AWS Cloud Practitioner questions with source-linked retrieval details, return insufficient-evidence responses for unsupported questions, generate original practice quizzes, and persist learner progress.

## References

Amazon Web Services. (n.d.). *AWS Certified Cloud Practitioner (CLF-C02)*. AWS Documentation. https://docs.aws.amazon.com/aws-certification/latest/cloud-practitioner-02/cloud-practitioner-02.html

Amazon Web Services. (n.d.). *Shared Responsibility Model*. https://aws.amazon.com/compliance/shared-responsibility-model/

Amazon Web Services. (2026, June 2). *Overview of Amazon Web Services*. AWS Documentation. https://docs.aws.amazon.com/whitepapers/latest/aws-overview/introduction.html
