# CloudMentor AI Acceptance Criteria

Use this reference for planning, verification, final reports, and packaging decisions.

## Definition of Done

CloudMentor AI is complete only when:

- A fresh local installation is documented.
- The application can start in deterministic mock mode or local-model mode.
- Sample questions produce source-linked answers.
- Weak retrieval produces a visible insufficient-evidence response.
- Quiz scoring works.
- Progress persists in SQLite.
- Tests pass except for clearly documented environment-dependent exclusions.
- No secrets are committed or written into source files.
- Required academic documents exist.
- Source and model attributions are present.
- README contains reproducible commands.
- The project verification script passes.
- Remaining limitations are explicitly documented.

## Required Verification Commands

Adapt to the repository, but run equivalents of:

```bash
python -m pytest
python -m ruff check .
python scripts/seed_sample_data.py
python scripts/build_index.py --sample
python -c "from cloudmentor.ui.app import create_app; create_app()"
python scripts/evaluate.py --sample --mock
python scripts/verify_project.py
```

Also run this skill's bundled validator against the generated project:

```bash
python /path/to/build-cloudmentor-ai/scripts/verify_cloudmentor_project.py /path/to/cloudmentor-ai
```

If commands fail because dependencies are missing, network access is blocked, or no local model server is running, document the exact failures and leave deterministic mock-mode checks passing.

## Packaging

Create a clean ZIP or archive only when requested. Exclude:

- `.git/`.
- `.venv/` and virtual environments.
- `__pycache__/`.
- `.pytest_cache/`.
- `.ruff_cache/`.
- Populated `.env`.
- Large model files.
- Generated FAISS indexes if the submission instructions require source-only archives.
- Personal information or credentials.

Include sample data, documentation, source, tests, and reproducible commands.
