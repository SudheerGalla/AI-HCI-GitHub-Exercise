from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from cloudmentor.config import CloudMentorConfig
from cloudmentor.generation import AnswerService
from cloudmentor.models import QuizQuestion
from cloudmentor.progress import ProgressStore
from cloudmentor.quiz import QuizEngine


@dataclass(slots=True)
class CloudMentorApplication:
    config: CloudMentorConfig
    answer_service: AnswerService = field(init=False)
    quiz_engine: QuizEngine = field(init=False)
    progress_store: ProgressStore = field(init=False)
    learner_id: int = field(init=False)
    session_id: int = field(init=False)
    current_question: QuizQuestion | None = None

    def __post_init__(self) -> None:
        self.config.ensure_directories()
        self.progress_store = ProgressStore(self.config.db_path)
        self.learner_id = self.progress_store.get_or_create_learner()
        self.session_id = self.progress_store.create_session(self.learner_id)
        self.answer_service = AnswerService(self.config)
        self.quiz_engine = QuizEngine(self.answer_service.retriever)

    def ask(
        self,
        question: str,
        *,
        mode: str = "Ask AWS questions",
        domain: str = "All Domains",
        difficulty: str = "Beginner",
        explanation_length: str = "Concise",
    ) -> dict[str, Any]:
        self.progress_store.add_message(session_id=self.session_id, role="user", content=question)
        result = self.answer_service.answer(
            question,
            mode=mode,
            domain=domain,
            difficulty=difficulty,
            explanation_length=explanation_length,
        )
        message_id = self.progress_store.add_message(
            session_id=self.session_id,
            role="assistant",
            content=result.answer,
            sources=result.citations,
        )
        return {
            "answer": result.answer,
            "citations": result.citations,
            "retrieval_details": result.retrieval_details,
            "insufficient_evidence": result.insufficient_evidence,
            "message_id": message_id,
        }

    def create_quiz(
        self,
        *,
        domain: str = "All Domains",
        difficulty: str = "Beginner",
        topic_hint: str = "",
    ) -> dict[str, Any]:
        self.current_question = self.quiz_engine.generate_question(
            domain=domain, difficulty=difficulty, topic_hint=topic_hint
        )
        return self.current_question.without_answer()

    def submit_quiz_answer(self, selected_option: str) -> dict[str, Any]:
        if self.current_question is None:
            return {"error": "No active quiz question. Generate a practice question first."}
        result = self.quiz_engine.grade(self.current_question, selected_option)
        attempt_id = self.progress_store.record_quiz_result(
            learner_id=self.learner_id,
            question=self.current_question,
            result=result,
        )
        return {
            "attempt_id": attempt_id,
            "is_correct": result.is_correct,
            "selected_option": result.selected_option,
            "correct_option": result.correct_option,
            "explanation": result.explanation,
            "domain": result.domain,
            "topic": result.topic,
        }

    def record_feedback(self, rating: str, comment: str = "", message_id: int | None = None) -> dict[str, Any]:
        feedback_id = self.progress_store.record_feedback(
            learner_id=self.learner_id, rating=rating, comment=comment, message_id=message_id
        )
        return {"feedback_id": feedback_id, "status": "Feedback saved locally."}

    def progress_dashboard(self) -> dict[str, Any]:
        return self.progress_store.dashboard(self.learner_id)

    def clear_conversation(self) -> dict[str, str]:
        self.session_id = self.progress_store.create_session(self.learner_id)
        self.answer_service.conversation_context.clear()
        return {"status": "Started a new local conversation session."}
