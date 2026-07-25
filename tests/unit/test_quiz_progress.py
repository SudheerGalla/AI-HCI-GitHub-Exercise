from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cloudmentor.config import CloudMentorConfig
from cloudmentor.progress import ProgressStore
from cloudmentor.quiz import QuizEngine
from cloudmentor.retrieval import RetrievalEngine
from cloudmentor.retrieval.indexer import build_index


class QuizProgressTests(unittest.TestCase):
    def test_quiz_scoring_and_sqlite_progress(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path.cwd()
            env = {
                "CLOUDMENTOR_SAMPLE_DIR": str(root / "data/sample"),
                "CLOUDMENTOR_PROCESSED_DIR": str(Path(tmp) / "processed"),
                "CLOUDMENTOR_DB_PATH": str(Path(tmp) / "app.sqlite"),
                "CLOUDMENTOR_CHUNKS_PATH": str(Path(tmp) / "chunks.json"),
                "CLOUDMENTOR_VECTORS_PATH": str(Path(tmp) / "vectors.json"),
                "CLOUDMENTOR_INDEX_PATH": str(Path(tmp) / "faiss.index"),
                "CLOUDMENTOR_MODEL_PROVIDER": "mock",
            }
            with patch.dict(os.environ, env, clear=False):
                config = CloudMentorConfig.from_env(root)
            build_index(config, source_paths=[config.sample_dir / "aws_clf_c02_sample.json"], prefer_sentence_transformers=False)
            question = QuizEngine(RetrievalEngine.from_config(config, auto_build=False)).generate_question(
                domain="Billing, Pricing, and Support", difficulty="Beginner"
            )
            self.assertNotIn("correct_option", question.without_answer())
            result = QuizEngine(RetrievalEngine.from_config(config, auto_build=False)).grade(
                question, question.correct_option
            )
            self.assertTrue(result.is_correct)
            store = ProgressStore(config.db_path)
            learner_id = store.get_or_create_learner()
            store.record_quiz_result(learner_id=learner_id, question=question, result=result)
            dashboard = store.dashboard(learner_id)
            self.assertTrue(dashboard["domains"])


if __name__ == "__main__":
    unittest.main()
