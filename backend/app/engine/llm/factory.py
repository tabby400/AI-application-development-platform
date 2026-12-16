import os


def get_llm_provider():
    """
    Returns the configured LLM provider.

    V1 RULE:
    - One provider for entire Build Engine pipeline
    - No per-agent model routing
    """

    provider = os.getenv("LLM_PROVIDER", "mock").lower()

    if provider == "mock":
        from .providers.mock_provider import MockProvider
        return MockProvider()

    if provider == "claude":
        from .providers.claude import ClaudeProvider
        return ClaudeProvider()

    if provider == "gemini":
        from .providers.gemini import GeminiProvider
        return GeminiProvider()

    if provider == "gpt":
        from .providers.gpt_provider import GPTProvider
        return GPTProvider()

    raise ValueError(f"Unsupported LLM provider: {provider}")