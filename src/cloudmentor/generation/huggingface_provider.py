from __future__ import annotations

from dataclasses import dataclass

from cloudmentor.config import CloudMentorConfig


@dataclass(slots=True)
class HuggingFaceProvider:
    config: CloudMentorConfig
    name: str = "huggingface"

    def generate(self, prompt: str, *, max_chars: int) -> str:
        if not self.config.provider_api_key:
            raise RuntimeError(
                "HF_TOKEN or CLOUDMENTOR_PROVIDER_API_KEY is required for "
                "CLOUDMENTOR_MODEL_PROVIDER=huggingface."
            )
        try:
            from huggingface_hub import InferenceClient
        except ImportError as exc:
            raise RuntimeError(
                "huggingface-hub is required for CLOUDMENTOR_MODEL_PROVIDER=huggingface. "
                "Install it with `python -m pip install huggingface-hub`."
            ) from exc

        client = InferenceClient(
            model=self.config.model_name,
            api_key=self.config.provider_api_key,
            timeout=self.config.provider_timeout_seconds,
        )
        response = client.chat_completion(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=self.config.generation_max_tokens,
            temperature=self.config.generation_temperature,
        )
        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("The Hugging Face model returned an empty response.")
        return content.strip()[:max_chars]
