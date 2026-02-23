"""
Google Gemini LLM provider.

Supports Gemini 1.5 Pro, Gemini 1.5 Flash, and other Google generative models.
"""

from core.llm.base import BaseLLMProvider, LLMResponse


class GoogleProvider(BaseLLMProvider):
    """LLM provider backed by the Google Generative AI (Gemini) API."""

    def __init__(self, api_key: str = "", model: str = "gemini-1.5-pro", **kwargs):
        super().__init__(api_key=api_key, model=model, **kwargs)

    def validate_config(self) -> str | None:
        if not self.api_key:
            return "Google API key is required."
        if not self.model:
            return "Model name is required."
        return None

    def generate(self, system_prompt: str, user_message: str) -> LLMResponse:
        try:
            import google.generativeai as genai

            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(
                model_name=self.model,
                system_instruction=system_prompt,
            )

            response = model.generate_content(
                user_message,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                ),
            )

            content = response.text or ""
            return LLMResponse(success=True, content=content)

        except ImportError:
            return LLMResponse(
                success=False,
                error_message="The 'google-generativeai' package is not installed. "
                "Run: pip install google-generativeai",
            )
        except Exception as exc:
            return LLMResponse(
                success=False, error_message=f"Google Gemini API error: {exc}"
            )
