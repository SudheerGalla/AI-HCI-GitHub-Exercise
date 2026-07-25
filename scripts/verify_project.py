from __future__ import annotations

import os
import re
from pathlib import Path

REQUIRED = [
    "app.py",
    "pyproject.toml",
    "requirements.txt",
    "README.md",
    "LICENSE",
    ".gitignore",
    ".env.example",
    "data/raw",
    "data/processed",
    "data/sample",
    "docs/PROJECT_PROPOSAL.md",
    "docs/DESIGN_DOCUMENT.md",
    "docs/RESULTS_REPORT.md",
    "docs/PRESENTATION_OUTLINE.md",
    "docs/TEST_PLAN.md",
    "docs/AI_USAGE_STATEMENT.md",
    "scripts/build_index.py",
    "scripts/seed_sample_data.py",
    "scripts/evaluate.py",
    "scripts/verify_project.py",
    "src/cloudmentor/config.py",
    "src/cloudmentor/models.py",
    "src/cloudmentor/ingestion",
    "src/cloudmentor/retrieval",
    "src/cloudmentor/generation",
    "src/cloudmentor/quiz",
    "src/cloudmentor/progress",
    "src/cloudmentor/security",
    "src/cloudmentor/evaluation",
    "src/cloudmentor/ui",
    "tests/unit",
    "tests/integration",
    "tests/fixtures",
]

SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)aws_secret_access_key\s*=\s*['\"]?[^'\"\s]+"),
    re.compile(r"(?i)OPENAI_API_KEY\s*=\s*['\"]?[^'\"\s]+"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


def main() -> int:
    root = Path.cwd()
    failures: list[str] = []
    for rel in REQUIRED:
        if not (root / rel).exists():
            failures.append(f"missing required path: {rel}")
    if (root / ".env").exists():
        failures.append("populated .env file must not be committed or required")
    for path in _text_files(root):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                failures.append(f"possible secret detected: {path.relative_to(root)}")
    for rel, terms in {
        "README.md": ["installation", "ollama", "llama.cpp", "sample-data", "attribution"],
        "docs/DESIGN_DOCUMENT.md": ["architecture", "database", "security", "mermaid"],
        "docs/TEST_PLAN.md": ["retrieval", "quiz", "sqlite", "mock"],
    }.items():
        text = (root / rel).read_text(encoding="utf-8", errors="ignore").lower()
        for term in terms:
            if term not in text:
                failures.append(f"{rel} does not mention {term}")
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    print("Project verification passed.")
    return 0


def _text_files(root: Path) -> list[Path]:
    ignored = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", "skills"}
    results: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in ignored]
        for filename in filenames:
            path = Path(dirpath) / filename
            if path.suffix.lower() in {".py", ".md", ".txt", ".toml", ".json", ".example", ""}:
                results.append(path)
    return results


if __name__ == "__main__":
    raise SystemExit(main())
