#!/usr/bin/env python3
"""Deterministic structure and safety checks for a CloudMentor AI project."""

from __future__ import annotations

import argparse
import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path

REQUIRED_FILES = [
    "app.py",
    "pyproject.toml",
    "requirements.txt",
    "README.md",
    "LICENSE",
    ".gitignore",
    ".env.example",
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
]

REQUIRED_DIRS = [
    "data/raw",
    "data/processed",
    "data/sample",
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

DOC_KEYWORDS = {
    "README.md": ["installation", "ollama", "llama.cpp", "sample", "test", "attribution"],
    "docs/DESIGN_DOCUMENT.md": ["architecture", "database", "security", "mermaid"],
    "docs/TEST_PLAN.md": ["pytest", "retrieval", "quiz", "evaluation"],
    "docs/AI_USAGE_STATEMENT.md": ["ai", "attribution", "official aws exam"],
}

CODE_KEYWORDS = {
    "src/cloudmentor/config.py": ["os.environ", "Config"],
    "src/cloudmentor/retrieval": ["faiss", "SentenceTransformer"],
    "src/cloudmentor/generation": ["mock", "ollama", "llama"],
    "src/cloudmentor/progress": ["sqlite", "connect"],
    "src/cloudmentor/ui": ["gradio", "Blocks"],
}

SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"aws_secret_access_key\\s*=\\s*['\\\"][^'\\\"]+", re.IGNORECASE),
    re.compile(r"OPENAI_API_KEY\\s*=\\s*['\\\"][^'\\\"]+", re.IGNORECASE),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


@dataclass
class CheckResult:
    ok: bool
    message: str


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def check_required_paths(root: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    for rel in REQUIRED_FILES:
        path = root / rel
        results.append(CheckResult(path.is_file(), f"required file: {rel}"))
    for rel in REQUIRED_DIRS:
        path = root / rel
        results.append(CheckResult(path.is_dir(), f"required directory: {rel}"))
    return results


def check_docs(root: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    for rel, keywords in DOC_KEYWORDS.items():
        text = read_text(root / rel).lower()
        for keyword in keywords:
            results.append(CheckResult(keyword.lower() in text, f"{rel} mentions {keyword}"))
    return results


def iter_text_files(root: Path) -> list[Path]:
    ignored = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache"}
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in ignored]
        for filename in filenames:
            path = Path(dirpath) / filename
            if path.suffix.lower() in {".py", ".md", ".txt", ".toml", ".yaml", ".yml", ".json", ".example", ""}:
                files.append(path)
    return files


def check_no_secrets(root: Path) -> list[CheckResult]:
    results = [CheckResult(not (root / ".env").exists(), "no populated .env file")]
    for path in iter_text_files(root):
        text = read_text(path)
        rel = path.relative_to(root)
        for pattern in SECRET_PATTERNS:
            results.append(CheckResult(pattern.search(text) is None, f"no apparent secret in {rel}"))
    return results


def combined_text_for_path(path: Path) -> str:
    if path.is_file():
        return read_text(path)
    if path.is_dir():
        return "\n".join(read_text(file) for file in path.rglob("*.py"))
    return ""


def check_code_keywords(root: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    for rel, keywords in CODE_KEYWORDS.items():
        text = combined_text_for_path(root / rel).lower()
        for keyword in keywords:
            results.append(CheckResult(keyword.lower() in text, f"{rel} includes {keyword}"))
    return results


def check_tests(root: Path) -> list[CheckResult]:
    test_files = list((root / "tests").rglob("test_*.py")) if (root / "tests").exists() else []
    all_test_text = "\n".join(read_text(path).lower() for path in test_files)
    expectations = [
        ("at least one pytest file", bool(test_files)),
        ("tests cover retrieval", "retrieval" in all_test_text),
        ("tests cover quiz", "quiz" in all_test_text),
        ("tests cover database or sqlite", "sqlite" in all_test_text or "database" in all_test_text),
        ("tests cover insufficient evidence", "insufficient" in all_test_text),
        ("tests cover mock model provider", "mock" in all_test_text),
    ]
    return [CheckResult(ok, message) for message, ok in expectations]


def run_checks(root: Path) -> list[CheckResult]:
    return [
        *check_required_paths(root),
        *check_docs(root),
        *check_code_keywords(root),
        *check_tests(root),
        *check_no_secrets(root),
    ]


def print_report(results: list[CheckResult]) -> None:
    for result in results:
        prefix = "PASS" if result.ok else "FAIL"
        print(f"{prefix}: {result.message}")


def create_minimal_project(root: Path) -> None:
    for rel in REQUIRED_DIRS:
        (root / rel).mkdir(parents=True, exist_ok=True)
    for rel in REQUIRED_FILES:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("placeholder\n", encoding="utf-8")
    (root / "README.md").write_text("Installation Ollama llama.cpp sample test attribution\n", encoding="utf-8")
    (root / "docs/DESIGN_DOCUMENT.md").write_text("Architecture database security\n```mermaid\ngraph TD\nA-->B\n```\n", encoding="utf-8")
    (root / "docs/TEST_PLAN.md").write_text("pytest retrieval quiz evaluation\n", encoding="utf-8")
    (root / "docs/AI_USAGE_STATEMENT.md").write_text("AI attribution official AWS exam\n", encoding="utf-8")
    (root / "src/cloudmentor/config.py").write_text("import os\nclass Config:\n    value = os.environ.get('X', '')\n", encoding="utf-8")
    (root / "src/cloudmentor/retrieval/index.py").write_text("import faiss\nfrom sentence_transformers import SentenceTransformer\n", encoding="utf-8")
    (root / "src/cloudmentor/generation/providers.py").write_text("mock ollama llama\n", encoding="utf-8")
    (root / "src/cloudmentor/progress/store.py").write_text("import sqlite3 as sqlite\nsqlite.connect(':memory:')\n", encoding="utf-8")
    (root / "src/cloudmentor/ui/app.py").write_text("import gradio as gr\nwith gr.Blocks():\n    pass\n", encoding="utf-8")
    (root / "tests/unit/test_core.py").write_text("def test_retrieval_quiz_sqlite_database_insufficient_mock():\n    assert True\n", encoding="utf-8")


def self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "cloudmentor-ai"
        create_minimal_project(root)
        results = run_checks(root)
        failed = [result for result in results if not result.ok]
        if failed:
            print_report(results)
            return 1
    print("Self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate deterministic CloudMentor AI project structure and safety checks.")
    parser.add_argument("project_root", nargs="?", help="Path to the CloudMentor AI project root.")
    parser.add_argument("--self-test", action="store_true", help="Run a built-in smoke test for this script.")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.project_root:
        parser.error("project_root is required unless --self-test is used")

    root = Path(args.project_root).resolve()
    if not root.exists():
        print(f"FAIL: project root does not exist: {root}")
        return 2
    results = run_checks(root)
    print_report(results)
    failed = [result for result in results if not result.ok]
    if failed:
        print(f"\n{len(failed)} check(s) failed.")
        return 1
    print("\nAll CloudMentor AI deterministic checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
