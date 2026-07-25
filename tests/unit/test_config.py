from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cloudmentor.config import CloudMentorConfig


class ConfigTests(unittest.TestCase):
    def test_config_loads_from_environment(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ,
            {
                "CLOUDMENTOR_MODEL_PROVIDER": "mock",
                "CLOUDMENTOR_ANSWER_MODE": "llm_fallback",
                "CLOUDMENTOR_RETRIEVAL_TOP_K": "3",
                "CLOUDMENTOR_RELEVANCE_THRESHOLD": "0.1",
            },
            clear=False,
        ):
            config = CloudMentorConfig.from_env(Path(tmp))
        self.assertEqual(config.model_provider, "mock")
        self.assertEqual(config.answer_mode, "llm_fallback")
        self.assertEqual(config.retrieval_top_k, 3)

    def test_default_answer_mode_is_rag_extractive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
            config = CloudMentorConfig.from_env(Path(tmp))

        self.assertEqual(config.answer_mode, "rag_extractive")

    def test_answer_mode_aliases_are_normalized(self) -> None:
        aliases = ["extractive", "rag-extractive", "rag_extract"]
        for alias in aliases:
            with self.subTest(alias=alias), tempfile.TemporaryDirectory() as tmp, patch.dict(
                os.environ,
                {"CLOUDMENTOR_ANSWER_MODE": alias},
                clear=True,
            ):
                config = CloudMentorConfig.from_env(Path(tmp))
                self.assertEqual(config.answer_mode, "rag_extractive")

    def test_invalid_provider_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ, {"CLOUDMENTOR_MODEL_PROVIDER": "remote-paid-api"}, clear=False
        ), self.assertRaises(ValueError):
            CloudMentorConfig.from_env(Path(tmp))

    def test_external_provider_defaults_are_selected(self) -> None:
        cases = {
            "openai": ("gpt-5.6", "https://api.openai.com/v1/responses"),
            "gemini": ("gemini-3.6-flash", "https://generativelanguage.googleapis.com/v1beta/interactions"),
            "huggingface": ("Qwen/Qwen3-4B-Instruct-2507", "http://localhost:11434"),
            "xai": ("grok-4.5", "https://api.x.ai/v1/responses"),
        }
        for provider, (model_name, provider_url) in cases.items():
            with self.subTest(provider=provider), tempfile.TemporaryDirectory() as tmp, patch.dict(
                os.environ,
                {
                    "CLOUDMENTOR_MODEL_PROVIDER": provider,
                    "CLOUDMENTOR_PROVIDER_API_KEY": "",
                },
                clear=True,
            ):
                config = CloudMentorConfig.from_env(Path(tmp))
                self.assertEqual(config.model_name, model_name)
                self.assertEqual(config.provider_url, provider_url)

    def test_local_provider_alias_uses_ollama_without_api_key(self) -> None:
        aliases = ["local", "local_llm", "local-llm", "local_ollama"]
        for alias in aliases:
            with self.subTest(alias=alias), tempfile.TemporaryDirectory() as tmp, patch.dict(
                os.environ,
                {"CLOUDMENTOR_MODEL_PROVIDER": alias},
                clear=True,
            ):
                config = CloudMentorConfig.from_env(Path(tmp))
                self.assertEqual(config.model_provider, "ollama")
                self.assertEqual(config.model_name, "qwen3:4b")
                self.assertEqual(config.provider_url, "http://localhost:11434")
                self.assertEqual(config.provider_api_key, "")

    def test_llama_cpp_provider_aliases_are_normalized(self) -> None:
        aliases = ["llama.cpp", "llamacpp", "llama-cpp"]
        for alias in aliases:
            with self.subTest(alias=alias), tempfile.TemporaryDirectory() as tmp, patch.dict(
                os.environ,
                {"CLOUDMENTOR_MODEL_PROVIDER": alias},
                clear=True,
            ):
                config = CloudMentorConfig.from_env(Path(tmp))
                self.assertEqual(config.model_provider, "llama_cpp")

    def test_llm_aliases_configure_huggingface_provider(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "huggingface",
                "LLM_MODEL": "Qwen/Qwen3-4B-Instruct-2507",
                "HF_TOKEN": "hf_test_token",
                "LLM_MAX_TOKENS": "321",
                "LLM_TEMPERATURE": "0.4",
            },
            clear=True,
        ):
            config = CloudMentorConfig.from_env(Path(tmp))
            self.assertEqual(config.model_provider, "huggingface")
            self.assertEqual(config.model_name, "Qwen/Qwen3-4B-Instruct-2507")
            self.assertEqual(config.provider_api_key, "hf_test_token")
            self.assertEqual(config.generation_max_tokens, 321)
            self.assertEqual(config.generation_temperature, 0.4)

    def test_quoted_empty_provider_api_key_is_treated_as_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ,
            {
                "CLOUDMENTOR_MODEL_PROVIDER": "openai",
                "CLOUDMENTOR_PROVIDER_API_KEY": '""',
            },
            clear=True,
        ):
            config = CloudMentorConfig.from_env(Path(tmp))
            self.assertEqual(config.provider_api_key, "")

    def test_invalid_answer_mode_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ, {"CLOUDMENTOR_ANSWER_MODE": "unbounded"}, clear=False
        ), self.assertRaises(ValueError):
            CloudMentorConfig.from_env(Path(tmp))


if __name__ == "__main__":
    unittest.main()
