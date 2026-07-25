from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cloudmentor.app_core import CloudMentorApplication
from cloudmentor.config import CloudMentorConfig
from cloudmentor.ui.app import create_app


class AppSmokeTests(unittest.TestCase):
    def test_end_to_end_mock_flow(self) -> None:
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
                app = CloudMentorApplication(config)
                answer = app.ask("What is AWS shared responsibility?", domain="Security and Compliance")
                quiz = app.create_quiz(domain="Security and Compliance", difficulty="Beginner")
                result = app.submit_quiz_answer("C")
                ui = create_app(config)
            self.assertIn("answer", answer)
            self.assertIn("question", quiz)
            self.assertIn("is_correct", result)
            self.assertTrue(hasattr(ui, "launch"))


if __name__ == "__main__":
    unittest.main()
