"""
Anthropic LLM provider.

Supports Claude 3.5 Sonnet, Claude 3 Haiku, and other Anthropic models.
"""

from core.llm.base import BaseLLMProvider, LLMResponse


class AnthropicProvider(BaseLLMProvider):
    """LLM provider backed by the Anthropic Messages API."""

    def __init__(self, api_key: str = "", model: str = "claude-sonnet-4-20250514", **kwargs):
        super().__init__(api_key=api_key, model=model, **kwargs)

    def validate_config(self) -> str | None:
        if not self.api_key:
            return "Anthropic API key is required."
        if not self.model:
            return "Model name is required."
        return None

    def generate(self, system_prompt: str, user_message: str) -> LLMResponse:
        try:
            import anthropic

            client = anthropic.Anthropic(api_key=self.api_key)
            response = client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_message},
                ],
                temperature=0.3,
            )

            # Extract text from the response content blocks
            content = "".join(
                block.text for block in response.content if block.type == "text"
            )
            return LLMResponse(success=True, content=content)

        except ImportError:
            return LLMResponse(
                success=False,
                error_message="The 'anthropic' package is not installed. "
                "Run: pip install anthropic",
            )
        except Exception as exc:
            return LLMResponse(
                success=False, error_message=f"Anthropic API error: {exc}"
            )
