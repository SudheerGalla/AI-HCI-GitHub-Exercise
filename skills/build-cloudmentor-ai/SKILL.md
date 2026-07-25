---
name: build-cloudmentor-ai
description: Build or continue CloudMentor AI, a complete local AWS Certified Cloud Practitioner CLF-C02 Retrieval-Augmented Generation learning assistant. Use when a user asks to build or continue the CloudMentor AI project, create an AWS Cloud Practitioner RAG chatbot, generate the project source code, implement retrieval, ingestion, quiz, progress, feedback, SQLite, local LLM, or Gradio browser interfaces, test, debug, document, package, or prepare the project for submission, or produce the proposal, design document, results paper, presentation outline, README, test plan, AI usage statement, citations, or ZIP archive for CloudMentor AI.
---

# Build CloudMentor AI

## Purpose

Use this skill to autonomously produce a working local project named CloudMentor AI: an accessible Gradio-based RAG learning assistant for AWS Certified Cloud Practitioner CLF-C02 study. The output must be an implemented, tested, documented, locally runnable project, not a general guide.

## Load References

Load only what is needed:

- `references/project-specification.md` for required features, source policy, tests, and repository shape.
- `references/architecture-and-security.md` before implementing core code, persistence, retrieval, generation, UI, or security behavior.
- `references/academic-deliverables.md` before creating proposal, design, results, presentation, test plan, AI usage, attribution, or references.
- `references/acceptance-criteria.md` before verification, final reporting, or packaging.
- `scripts/verify_cloudmentor_project.py` after implementation to check deterministic project completeness.

## Operating Rules

Work autonomously after the user's project request. Ask only when a missing choice would materially change the project, require credentials, paid services, external publication, destructive action, unavailable hardware, or additional authorization.

Always:

- Inspect the current workspace before editing.
- Read applicable repository instructions, existing files, and current user changes.
- Preserve valid existing work and avoid overwriting unrelated changes.
- Create and maintain a concise execution plan.
- Make reasonable technical decisions independently when requirements are incomplete.
- Verify unstable technical information against primary documentation when internet access is available.
- Finish all safe local work before reporting a blocker.
- Never claim a component works unless it was tested; otherwise state exactly why it was not tested.
- Record assumptions, limitations, and unresolved external dependencies.
- Avoid paid APIs, OpenAI API keys, proprietary exam dumps, unnecessary cloud services, hard-coded secrets, and populated `.env` files.
- Never fabricate tests, evaluation scores, citations, sources, screenshots, group experiences, instructor approvals, or quantitative outcomes.

Autonomy does not permit bypassing authorization, security controls, unavailable hardware, credential requirements, or deployment approval.

## Implementation Sequence

Follow this order unless the existing repository makes a small adjustment clearly better:

1. Discover the workspace and requirements.
2. Assess Python version, hardware, and available local model providers.
3. Define acceptance criteria from `references/acceptance-criteria.md`.
4. Create or repair the repository structure.
5. Implement configuration and domain models.
6. Implement document ingestion.
7. Implement embeddings and FAISS indexing.
8. Implement retrieval.
9. Implement the model-provider abstraction.
10. Implement grounded answer generation.
11. Implement quiz features.
12. Implement SQLite persistence and progress tracking.
13. Implement the Gradio Blocks interface.
14. Add security and graceful failure handling.
15. Add automated tests.
16. Add sample data and deterministic mock mode.
17. Run verification and fix in-scope failures.
18. Create required academic and technical documentation.
19. Create a clean submission archive only when requested.
20. Provide a concise completion report.

Do not proceed to external deployment unless the user explicitly requests it.

## Core Build Requirements

Use a modular Python project. Prefer Python 3.11 or another supported compatible version, Gradio Blocks, Sentence Transformers, FAISS, SQLite, PyMuPDF, Pytest, Ruff or an equivalent lightweight quality tool, and environment-variable configuration.

Support local open-weight LLM inference. Prefer Qwen3-4B in an appropriate quantized format when the user has approved or already installed it. Support Ollama local HTTP API, llama.cpp server or Python-compatible interface, optional hosted providers such as Hugging Face, OpenAI, Google Gemini, and xAI when the user supplies API keys, and a deterministic mock provider for tests and demonstrations. Never download a multi-gigabyte model automatically, hard-code API keys, or claim hosted APIs are free without current provider documentation; detect available providers and document setup commands instead.

Keep the browser UI separated from retrieval, generation, database, security, quiz, and progress logic. The application must remain functional in sample-data and deterministic mock mode without cloud accounts or paid APIs.

## Tool Use

Prefer repository-native tools and existing dependencies. Inspect files before editing. Use patch-based edits where supported. Use primary official documentation for current technical claims. Use browser or web tools only when current external information is required. Use document, PDF, spreadsheet, presentation, or site-specific tools only when the requested deliverable requires them.

Never assume a connector, cloud account, GitHub repository, model server, deployment platform, or publication target exists. Perform read-only access checks before scheduling connector-dependent work. Request approval before publishing, externally deploying, creating remote repositories, downloading large models, or making irreversible external changes.

## Verification

After implementation, run the relevant local checks and fix failures within scope:

- Dependency install or environment sync command appropriate for the repository.
- `python -m pytest` or the repository's test command.
- Ruff or equivalent lint/format check.
- Index-building smoke test using sample data.
- Application import or Gradio smoke test.
- End-to-end test with the deterministic mock LLM.
- `python <this-skill>/scripts/verify_cloudmentor_project.py <project-root>`.

If a check cannot run because of missing dependencies, network restrictions, unsupported hardware, or absent local model server, state the exact command attempted, the failure reason, and what remains unverified.

## Completion Report

Finish with a concise report covering what was created, main technical decisions, tests and verification performed, exact commands to run the application, model setup requirements, known limitations, important file links, and any step that could not be completed with the precise reason.
