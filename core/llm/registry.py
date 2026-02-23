"""
LLM provider registry and factory.

Maps provider names to their implementation classes and available models.
Provides a single ``get_provider`` entry point used by the document analyzer.
"""

from core.llm.base import BaseLLMProvider

# ---------------------------------------------------------------------------
# Provider name -> (class, default models)
# ---------------------------------------------------------------------------

_PROVIDER_MAP: dict[str, tuple[type[BaseLLMProvider], list[str]]] = {}


def _register_providers() -> None:
    """Lazily import and register all built-in providers."""
    from core.llm.openai_provider import OpenAIProvider
    from core.llm.anthropic_provider import AnthropicProvider
    from core.llm.google_provider import GoogleProvider
    from core.llm.ollama_provider import OllamaProvider

    _PROVIDER_MAP.update(
        {
            "OpenAI": (
                OpenAIProvider,
                ["gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"],
            ),
            "Anthropic": (
                AnthropicProvider,
                ["claude-sonnet-4-20250514", "claude-3-5-haiku-20241022"],
            ),
            "Google Gemini": (
                GoogleProvider,
                ["gemini-1.5-pro", "gemini-1.5-flash"],
            ),
            "Ollama": (
                OllamaProvider,
                [],  # user enters model name manually
            ),
        }
    )


def _ensure_registry() -> None:
    if not _PROVIDER_MAP:
        _register_providers()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def list_providers() -> list[str]:
    """Return the names of all registered LLM providers."""
    _ensure_registry()
    return list(_PROVIDER_MAP.keys())


def list_models(provider_name: str) -> list[str]:
    """Return the pre-defined model list for *provider_name*.

    Returns an empty list for providers that accept free-form model names
    (e.g. Ollama).
    """
    _ensure_registry()
    entry = _PROVIDER_MAP.get(provider_name)
    return entry[1] if entry else []


def get_provider(
    provider_name: str,
    api_key: str = "",
    model: str = "",
    **kwargs,
) -> BaseLLMProvider:
    """Instantiate and return the provider identified by *provider_name*.

    Parameters
    ----------
    provider_name:
        One of the names returned by ``list_providers()``.
    api_key:
        API key (ignored for Ollama).
    model:
        Model identifier.
    **kwargs:
        Extra keyword arguments forwarded to the provider constructor
        (e.g. ``host`` for Ollama).

    Raises
    ------
    ValueError
        If *provider_name* is not registered.
    """
    _ensure_registry()
    entry = _PROVIDER_MAP.get(provider_name)
    if entry is None:
        raise ValueError(
            f"Unknown LLM provider: '{provider_name}'. "
            f"Available: {', '.join(_PROVIDER_MAP)}"
        )
    cls = entry[0]
    return cls(api_key=api_key, model=model, **kwargs)
