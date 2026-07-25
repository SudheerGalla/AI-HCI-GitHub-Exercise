from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from cloudmentor.models import QuizQuestion, QuizResult, utc_now_iso

SCHEMA = """
CREATE TABLE IF NOT EXISTS learner_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    display_name TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS conversation_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    learner_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS conversation_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    sources_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS quiz_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    learner_id INTEGER NOT NULL,
    domain TEXT NOT NULL,
    topic TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    score INTEGER NOT NULL,
    total INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS question_responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    attempt_id INTEGER NOT NULL,
    question_id TEXT NOT NULL,
    selected_option TEXT NOT NULL,
    correct_option TEXT NOT NULL,
    is_correct INTEGER NOT NULL,
    explanation TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS domain_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    learner_id INTEGER NOT NULL,
    domain TEXT NOT NULL,
    attempts INTEGER NOT NULL,
    correct INTEGER NOT NULL,
    total INTEGER NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(learner_id, domain)
);
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    learner_id INTEGER NOT NULL,
    message_id INTEGER,
    rating TEXT NOT NULL,
    comment TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


@dataclass(slots=True)
class ProgressStore:
    path: Path

    def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as conn:
            conn.executescript(SCHEMA)
            conn.commit()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def get_or_create_learner(self, display_name: str = "Local Learner") -> int:
        self.initialize()
        with self.connect() as conn:
            row = conn.execute(
                "SELECT id FROM learner_profiles WHERE display_name = ? ORDER BY id LIMIT 1",
                (display_name,),
            ).fetchone()
            if row:
                return int(row["id"])
            cursor = conn.execute(
                "INSERT INTO learner_profiles(display_name, created_at) VALUES (?, ?)",
                (display_name, utc_now_iso()),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def create_session(self, learner_id: int, title: str = "CloudMentor AI session") -> int:
        self.initialize()
        now = utc_now_iso()
        with self.connect() as conn:
            cursor = conn.execute(
                "INSERT INTO conversation_sessions(learner_id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (learner_id, title, now, now),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def add_message(
        self,
        *,
        session_id: int,
        role: str,
        content: str,
        sources: list[dict[str, Any]] | None = None,
    ) -> int:
        self.initialize()
        with self.connect() as conn:
            cursor = conn.execute(
                "INSERT INTO conversation_messages(session_id, role, content, sources_json, created_at) VALUES (?, ?, ?, ?, ?)",
                (session_id, role, content, json.dumps(sources or []), utc_now_iso()),
            )
            conn.execute(
                "UPDATE conversation_sessions SET updated_at = ? WHERE id = ?",
                (utc_now_iso(), session_id),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def record_quiz_result(
        self,
        *,
        learner_id: int,
        question: QuizQuestion,
        result: QuizResult,
    ) -> int:
        self.initialize()
        score = 1 if result.is_correct else 0
        with self.connect() as conn:
            cursor = conn.execute(
                "INSERT INTO quiz_attempts(learner_id, domain, topic, difficulty, score, total, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (learner_id, question.domain, question.topic, question.difficulty, score, 1, utc_now_iso()),
            )
            attempt_id = int(cursor.lastrowid)
            conn.execute(
                "INSERT INTO question_responses(attempt_id, question_id, selected_option, correct_option, is_correct, explanation, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    attempt_id,
                    result.question_id,
                    result.selected_option,
                    result.correct_option,
                    int(result.is_correct),
                    result.explanation,
                    utc_now_iso(),
                ),
            )
            existing = conn.execute(
                "SELECT attempts, correct, total FROM domain_scores WHERE learner_id = ? AND domain = ?",
                (learner_id, question.domain),
            ).fetchone()
            if existing:
                conn.execute(
                    "UPDATE domain_scores SET attempts = ?, correct = ?, total = ?, updated_at = ? WHERE learner_id = ? AND domain = ?",
                    (
                        int(existing["attempts"]) + 1,
                        int(existing["correct"]) + score,
                        int(existing["total"]) + 1,
                        utc_now_iso(),
                        learner_id,
                        question.domain,
                    ),
                )
            else:
                conn.execute(
                    "INSERT INTO domain_scores(learner_id, domain, attempts, correct, total, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (learner_id, question.domain, 1, score, 1, utc_now_iso()),
                )
            conn.commit()
            return attempt_id

    def record_feedback(
        self,
        *,
        learner_id: int,
        rating: str,
        comment: str = "",
        message_id: int | None = None,
    ) -> int:
        self.initialize()
        with self.connect() as conn:
            cursor = conn.execute(
                "INSERT INTO feedback(learner_id, message_id, rating, comment, created_at) VALUES (?, ?, ?, ?, ?)",
                (learner_id, message_id, rating, comment, utc_now_iso()),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def dashboard(self, learner_id: int) -> dict[str, Any]:
        self.initialize()
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT domain, attempts, correct, total FROM domain_scores WHERE learner_id = ? ORDER BY domain",
                (learner_id,),
            ).fetchall()
        domains: list[dict[str, Any]] = []
        for row in rows:
            total = int(row["total"])
            correct = int(row["correct"])
            domains.append(
                {
                    "domain": row["domain"],
                    "attempts": int(row["attempts"]),
                    "correct": correct,
                    "total": total,
                    "accuracy": round(correct / total, 2) if total else 0.0,
                }
            )
        weak = sorted(domains, key=lambda item: (item["accuracy"], item["total"]))[:2]
        next_area = weak[0]["domain"] if weak else "Cloud Concepts"
        return {"domains": domains, "weak_topics": weak, "next_study_area": next_area}
