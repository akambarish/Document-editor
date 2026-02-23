"""
Ollama LLM provider.

Supports any model available in a local Ollama instance (Llama, Mistral, etc.).
No API key required -- connects to a local Ollama server.
"""

from core.llm.base import BaseLLMProvider, LLMResponse

DEFAULT_OLLAMA_HOST = "http://localhost:11434"


class OllamaProvider(BaseLLMProvider):
    """LLM provider backed by a local Ollama server."""

    def __init__(
        self,
        api_key: str = "",
        model: str = "llama3",
        host: str = DEFAULT_OLLAMA_HOST,
        **kwargs,
    ):
        super().__init__(api_key=api_key, model=model, **kwargs)
        self.host = host or DEFAULT_OLLAMA_HOST

    def validate_config(self) -> str | None:
        if not self.model:
            return "Model name is required (e.g. llama3, mistral, codellama)."
        return None

    def generate(self, system_prompt: str, user_message: str) -> LLMResponse:
        try:
            from ollama import Client

            client = Client(host=self.host)
            response = client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                options={"temperature": 0.3},
            )

            content = response["message"]["content"] or ""
            return LLMResponse(success=True, content=content)

        except ImportError:
            return LLMResponse(
                success=False,
                error_message="The 'ollama' package is not installed. "
                "Run: pip install ollama",
            )
        except Exception as exc:
            return LLMResponse(
                success=False, error_message=f"Ollama error: {exc}"
            )
