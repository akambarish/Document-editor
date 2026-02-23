"""
OpenAI LLM provider.

Supports GPT-4o, GPT-4-turbo, GPT-3.5-turbo, and other OpenAI chat models.
"""

from core.llm.base import BaseLLMProvider, LLMResponse


class OpenAIProvider(BaseLLMProvider):
    """LLM provider backed by the OpenAI Chat Completions API."""

    def __init__(self, api_key: str = "", model: str = "gpt-4o", **kwargs):
        super().__init__(api_key=api_key, model=model, **kwargs)

    def validate_config(self) -> str | None:
        if not self.api_key:
            return "OpenAI API key is required."
        if not self.model:
            return "Model name is required."
        return None

    def generate(self, system_prompt: str, user_message: str) -> LLMResponse:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.3,
            )

            content = response.choices[0].message.content or ""
            return LLMResponse(success=True, content=content)

        except ImportError:
            return LLMResponse(
                success=False,
                error_message="The 'openai' package is not installed. "
                "Run: pip install openai",
            )
        except Exception as exc:
            return LLMResponse(success=False, error_message=f"OpenAI API error: {exc}")
