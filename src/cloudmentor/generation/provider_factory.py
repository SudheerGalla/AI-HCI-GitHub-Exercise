from __future__ import annotations

from cloudmentor.config import CloudMentorConfig
from cloudmentor.generation.providers import LLMProvider, create_provider


def create_llm_provider(config: CloudMentorConfig) -> LLMProvider:
    return create_provider(config)
