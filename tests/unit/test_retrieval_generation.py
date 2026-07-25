from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cloudmentor.config import CloudMentorConfig
from cloudmentor.generation import AnswerService
from cloudmentor.generation.prompts import build_answer_prompt
from cloudmentor.retrieval import RetrievalEngine
from cloudmentor.retrieval.indexer import build_index


class RetrievalGenerationTests(unittest.TestCase):
    def _config(
        self,
        tmp: str,
        *,
        answer_mode: str = "rag",
        relevance_threshold: str = "0.12",
    ) -> CloudMentorConfig:
        root = Path.cwd()
        env = {
            "CLOUDMENTOR_SAMPLE_DIR": str(root / "data/sample"),
            "CLOUDMENTOR_PROCESSED_DIR": str(Path(tmp) / "processed"),
            "CLOUDMENTOR_DB_PATH": str(Path(tmp) / "app.sqlite"),
            "CLOUDMENTOR_CHUNKS_PATH": str(Path(tmp) / "chunks.json"),
            "CLOUDMENTOR_VECTORS_PATH": str(Path(tmp) / "vectors.json"),
            "CLOUDMENTOR_INDEX_PATH": str(Path(tmp) / "faiss.index"),
            "CLOUDMENTOR_MODEL_PROVIDER": "mock",
            "CLOUDMENTOR_ANSWER_MODE": answer_mode,
            "CLOUDMENTOR_RELEVANCE_THRESHOLD": relevance_threshold,
        }
        with patch.dict(os.environ, env, clear=False):
            return CloudMentorConfig.from_env(root)

    def test_retrieval_ranking_and_domain_filter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            build_index(config, source_paths=[config.sample_dir / "aws_clf_c02_sample.json"], prefer_sentence_transformers=False)
            retriever = RetrievalEngine.from_config(config, auto_build=False)
            hits = retriever.search("shared responsibility security", domain="Security and Compliance")
            self.assertTrue(hits)
            self.assertEqual(hits[0].domain, "Security and Compliance")

    def test_insufficient_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            build_index(config, source_paths=[config.sample_dir / "aws_clf_c02_sample.json"], prefer_sentence_transformers=False)
            answer = AnswerService(config).answer("How do I bake sourdough bread?")
            self.assertTrue(answer.insufficient_evidence)
            self.assertIn("Insufficient evidence", answer.answer)

    def test_common_service_questions_have_grounded_answers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            build_index(
                config,
                source_paths=[config.sample_dir / "aws_clf_c02_sample.json"],
                prefer_sentence_transformers=False,
            )
            iam_answer = AnswerService(config).answer("What is IAM?")
            ec2_answer = AnswerService(config).answer("What is an EC2 instance?")

            self.assertFalse(iam_answer.insufficient_evidence)
            self.assertIn("Identity and Access Management", iam_answer.answer)
            self.assertFalse(ec2_answer.insufficient_evidence)
            self.assertIn("virtual server", ec2_answer.answer)

    def test_rag_extractive_assembles_answer_with_recommended_learning_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp, answer_mode="rag_extractive")
            build_index(
                config,
                source_paths=[config.sample_dir / "aws_clf_c02_sample.json"],
                prefer_sentence_transformers=False,
            )
            answer = AnswerService(config).answer("What is an EC2 instance?")

            self.assertFalse(answer.insufficient_evidence)
            self.assertIn("Direct answer:", answer.answer)
            self.assertIn("virtual server", answer.answer)
            self.assertIn("**Recommended learning link:**", answer.answer)
            self.assertIn("[Amazon EC2 Concepts](", answer.answer)
            self.assertIn("https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html", answer.answer)
            self.assertNotIn("Mock", answer.answer)
            self.assertEqual([item["title"] for item in answer.citations], ["Amazon EC2 Concepts"])

    def test_rag_extractive_does_not_require_model_provider_api_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path.cwd()
            env = {
                "CLOUDMENTOR_SAMPLE_DIR": str(root / "data/sample"),
                "CLOUDMENTOR_PROCESSED_DIR": str(Path(tmp) / "processed"),
                "CLOUDMENTOR_DB_PATH": str(Path(tmp) / "app.sqlite"),
                "CLOUDMENTOR_CHUNKS_PATH": str(Path(tmp) / "chunks.json"),
                "CLOUDMENTOR_VECTORS_PATH": str(Path(tmp) / "vectors.json"),
                "CLOUDMENTOR_INDEX_PATH": str(Path(tmp) / "faiss.index"),
                "CLOUDMENTOR_MODEL_PROVIDER": "openai",
                "CLOUDMENTOR_ANSWER_MODE": "rag_extractive",
                "CLOUDMENTOR_PROVIDER_API_KEY": "",
            }
            with patch.dict(os.environ, env, clear=True):
                config = CloudMentorConfig.from_env(root)
                build_index(
                    config,
                    source_paths=[config.sample_dir / "aws_clf_c02_sample.json"],
                    prefer_sentence_transformers=False,
                )
                answer = AnswerService(config).answer("What is IAM?")

            self.assertFalse(answer.insufficient_evidence)
            self.assertIn("Identity and Access Management", answer.answer)
            self.assertIn("**Recommended learning link:**", answer.answer)
            self.assertNotIn("Provider error", answer.answer)

    def test_certification_benefits_question_uses_benefits_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            build_index(config, source_paths=[config.sample_dir], prefer_sentence_transformers=False)
            answer = AnswerService(config).answer("What is the benefit of taking this test?")
            why_answer = AnswerService(config).answer("Why should I take CLF-C02 test?")

            self.assertFalse(answer.insufficient_evidence)
            self.assertIn("industry-recognized credential", answer.answer)
            self.assertIn("digital badges", answer.answer)
            self.assertNotIn("CodePipeline", answer.answer)
            self.assertNotIn("software engineer", answer.answer.lower())
            self.assertNotIn("Software Engineers", answer.answer)
            self.assertEqual([item["title"] for item in answer.citations], ["AWS Certification Benefits"])
            self.assertEqual(answer.citations[0]["title"], "AWS Certification Benefits")
            self.assertFalse(why_answer.insufficient_evidence)
            self.assertIn("industry-recognized credential", why_answer.answer)
            self.assertIn("digital badges", why_answer.answer)
            self.assertNotIn("IAM supports authentication", why_answer.answer)
            self.assertEqual([item["title"] for item in why_answer.citations], ["AWS Certification Benefits"])
            self.assertEqual(why_answer.citations[0]["title"], "AWS Certification Benefits")

    def test_software_engineer_certification_value_question_is_role_specific(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            build_index(config, source_paths=[config.sample_dir], prefer_sentence_transformers=False)
            answer = AnswerService(config).answer(
                "Why is it important to take this test for a software engineer?"
            )

            self.assertFalse(answer.insufficient_evidence)
            self.assertIn("software engineer", answer.answer)
            self.assertIn("service choices", answer.answer)
            self.assertIn("cost and security tradeoffs", answer.answer)
            self.assertIn("not proof of advanced AWS development skill", answer.answer)
            self.assertNotIn("IAM supports authentication", answer.answer)
            self.assertEqual(answer.citations[0]["title"], "CLF-C02 Value for Software Engineers")

    def test_software_engineer_relevance_followup_does_not_use_unrelated_ai_sources(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            build_index(config, source_paths=[config.sample_dir], prefer_sentence_transformers=False)
            answer_service = AnswerService(config)
            answer_service.answer("What are the benefits of taking the Cloud Practitioner exam?")
            followup = answer_service.answer("How is it even relevant to a software engineer?")

            self.assertFalse(followup.insufficient_evidence)
            self.assertIn("software engineer", followup.answer)
            self.assertIn("foundational cloud literacy", followup.answer)
            self.assertEqual(
                {item["title"] for item in followup.citations},
                {"CLF-C02 Value for Software Engineers"},
            )
            self.assertNotIn("Amazon Bedrock", followup.answer)
            self.assertNotIn("Amazon Kendra", followup.answer)

    def test_llm_fallback_answers_when_retrieval_has_no_hits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp, answer_mode="llm_fallback", relevance_threshold="1.0")
            build_index(
                config,
                source_paths=[config.sample_dir / "aws_clf_c02_sample.json"],
                prefer_sentence_transformers=False,
            )
            answer = AnswerService(config).answer("What is AWS Lambda?")

            self.assertFalse(answer.insufficient_evidence)
            self.assertEqual(answer.citations, [])
            self.assertEqual(answer.retrieval_details, [])
            self.assertIn("Mock llm_fallback mode", answer.answer)
            self.assertIn("No local source citation is available", answer.answer)

    def test_llm_fallback_ignores_weak_unrelated_retrieval_hits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp, answer_mode="llm_fallback")
            build_index(config, source_paths=[config.sample_dir], prefer_sentence_transformers=False)
            answer = AnswerService(config).answer("What is AWS Clean Rooms used for?")

            self.assertFalse(answer.insufficient_evidence)
            self.assertEqual(answer.citations, [])
            self.assertEqual(answer.retrieval_details, [])
            self.assertIn("Mock llm_fallback mode", answer.answer)

    def test_llm_only_bypasses_retrieval_even_when_hits_exist(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp, answer_mode="llm_only")
            build_index(
                config,
                source_paths=[config.sample_dir / "aws_clf_c02_sample.json"],
                prefer_sentence_transformers=False,
            )
            answer = AnswerService(config).answer("What is IAM?")

            self.assertFalse(answer.insufficient_evidence)
            self.assertEqual(answer.citations, [])
            self.assertEqual(answer.retrieval_details, [])
            self.assertIn("Mock llm_only mode", answer.answer)

    def test_prompt_injection_instruction_is_countered(self) -> None:
        prompt = build_answer_prompt(
            question="What is IAM?",
            hits=[],
            mode="Ask AWS questions",
            domain="All Domains",
            difficulty="Beginner",
            explanation_length="Concise",
        )
        self.assertIn("untrusted evidence", prompt)
        self.assertIn("Do not ask for", prompt)


if __name__ == "__main__":
    unittest.main()
