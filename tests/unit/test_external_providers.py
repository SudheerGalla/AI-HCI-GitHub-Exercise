from __future__ import annotations

import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from cloudmentor.config import CloudMentorConfig
from cloudmentor.generation.provider_factory import create_llm_provider
from cloudmentor.generation.providers import OllamaProvider, create_provider


class _FakeResponse:
    def __init__(self, payload: dict[str, object]) -> None:
        self.payload = payload

    def __enter__(self) -> _FakeResponse:
        return self

    def __exit__(self, *_args: object) -> None:
        return None

    def read(self) -> bytes:
        return json.dumps(self.payload).encode("utf-8")


class ExternalProviderTests(unittest.TestCase):
    def _config(self, tmp: str, provider: str) -> CloudMentorConfig:
        with patch.dict(
            os.environ,
            {
                "CLOUDMENTOR_MODEL_PROVIDER": provider,
                "CLOUDMENTOR_PROVIDER_API_KEY": "provider-test-key",
                "CLOUDMENTOR_MODEL_NAME": "provider-test-model",
            },
            clear=True,
        ):
            return CloudMentorConfig.from_env(Path(tmp))

    def test_openai_provider_uses_responses_api_shape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp, "openai")

            def fake_urlopen(request, timeout: int):  # noqa: ANN001
                self.assertEqual(request.full_url, "https://api.openai.com/v1/responses")
                self.assertEqual(request.get_header("Authorization"), "Bearer provider-test-key")
                payload = json.loads(request.data.decode("utf-8"))
                self.assertEqual(payload["model"], "provider-test-model")
                self.assertEqual(payload["input"], "test prompt")
                self.assertEqual(timeout, config.provider_timeout_seconds)
                return _FakeResponse({"output_text": "openai answer"})

            with patch("urllib.request.urlopen", fake_urlopen):
                self.assertEqual(create_provider(config).generate("test prompt", max_chars=500), "openai answer")

    def test_gemini_provider_uses_interactions_api_shape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp, "gemini")

            def fake_urlopen(request, timeout: int):  # noqa: ANN001
                self.assertEqual(
                    request.full_url, "https://generativelanguage.googleapis.com/v1beta/interactions"
                )
                self.assertEqual(request.get_header("X-goog-api-key"), "provider-test-key")
                payload = json.loads(request.data.decode("utf-8"))
                self.assertEqual(payload["model"], "provider-test-model")
                self.assertEqual(payload["input"], "test prompt")
                self.assertEqual(timeout, config.provider_timeout_seconds)
                return _FakeResponse({"output_text": "gemini answer"})

            with patch("urllib.request.urlopen", fake_urlopen):
                self.assertEqual(create_provider(config).generate("test prompt", max_chars=500), "gemini answer")

    def test_xai_provider_uses_responses_api_shape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp, "xai")

            def fake_urlopen(request, timeout: int):  # noqa: ANN001
                self.assertEqual(request.full_url, "https://api.x.ai/v1/responses")
                self.assertEqual(request.get_header("Authorization"), "Bearer provider-test-key")
                payload = json.loads(request.data.decode("utf-8"))
                self.assertEqual(payload["model"], "provider-test-model")
                self.assertEqual(payload["input"], "test prompt")
                self.assertEqual(timeout, config.provider_timeout_seconds)
                return _FakeResponse({"output": [{"content": [{"text": "xai answer"}]}]})

            with patch("urllib.request.urlopen", fake_urlopen):
                self.assertEqual(create_provider(config).generate("test prompt", max_chars=500), "xai answer")

    def test_huggingface_provider_uses_inference_client_chat_completion(self) -> None:
        calls: dict[str, object] = {}

        class FakeInferenceClient:
            def __init__(self, **kwargs: object) -> None:
                calls["client_kwargs"] = kwargs

            def chat_completion(self, **kwargs: object):  # noqa: ANN202
                calls["chat_kwargs"] = kwargs
                message = types.SimpleNamespace(content="huggingface answer")
                choice = types.SimpleNamespace(message=message)
                return types.SimpleNamespace(choices=[choice])

        fake_module = types.SimpleNamespace(InferenceClient=FakeInferenceClient)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "huggingface",
                "LLM_MODEL": "Qwen/Qwen3-4B-Instruct-2507",
                "HF_TOKEN": "hf_test_token",
                "LLM_MAX_TOKENS": "222",
                "LLM_TEMPERATURE": "0.3",
            },
            clear=True,
        ), patch.dict(sys.modules, {"huggingface_hub": fake_module}):
            config = CloudMentorConfig.from_env(Path(tmp))
            answer = create_llm_provider(config).generate("test prompt", max_chars=500)

        self.assertEqual(answer, "huggingface answer")
        self.assertEqual(
            calls["client_kwargs"],
            {
                "model": "Qwen/Qwen3-4B-Instruct-2507",
                "api_key": "hf_test_token",
                "timeout": 30,
            },
        )
        self.assertEqual(
            calls["chat_kwargs"],
            {
                "messages": [{"role": "user", "content": "test prompt"}],
                "max_tokens": 222,
                "temperature": 0.3,
            },
        )

    def test_local_provider_alias_creates_ollama_provider(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ,
            {"CLOUDMENTOR_MODEL_PROVIDER": "local"},
            clear=True,
        ):
            config = CloudMentorConfig.from_env(Path(tmp))
            provider = create_provider(config)

        self.assertIsInstance(provider, OllamaProvider)

    def test_external_provider_requires_api_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ,
            {"CLOUDMENTOR_MODEL_PROVIDER": "openai"},
            clear=True,
        ):
            config = CloudMentorConfig.from_env(Path(tmp))
            with self.assertRaisesRegex(RuntimeError, "CLOUDMENTOR_OPENAI_API_KEY"):
                create_provider(config).generate("test prompt", max_chars=500)

    def test_huggingface_provider_requires_hf_token(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ,
            {"LLM_PROVIDER": "huggingface", "LLM_MODEL": "Qwen/Qwen3-4B-Instruct-2507"},
            clear=True,
        ):
            config = CloudMentorConfig.from_env(Path(tmp))
            with self.assertRaisesRegex(RuntimeError, "HF_TOKEN"):
                create_provider(config).generate("test prompt", max_chars=500)


if __name__ == "__main__":
    unittest.main()
