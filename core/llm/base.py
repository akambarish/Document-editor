"""
Abstract base class for all LLM providers.

Every provider must subclass ``BaseLLMProvider`` and implement the
``generate`` method.  The document analyzer uses this interface so
that new LLM backends can be added without touching existing code.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class LLMResponse:
    """Value object returned by every LLM provider."""

    success: bool
    content: str = ""
    error_message: str = ""


class BaseLLMProvider(ABC):
    """Interface that every LLM backend must implement."""

    def __init__(self, api_key: str = "", model: str = "", **kwargs):
        self.api_key = api_key
        self.model = model

    @abstractmethod
    def generate(self, system_prompt: str, user_message: str) -> LLMResponse:
        """Send a prompt to the LLM and return the response.

        Parameters
        ----------
        system_prompt:
            System-level instruction for the model.
        user_message:
            The user's message containing the document content and
            analysis instructions.

        Returns
        -------
        LLMResponse
            Contains the generated text on success, or an error message
            on failure.
        """

    @abstractmethod
    def validate_config(self) -> str | None:
        """Validate that the provider is correctly configured.

        Returns
        -------
        str | None
            ``None`` if the configuration is valid, otherwise an error
            message describing the problem.
        """
