"""
Document Analyzer – orchestrates the upload -> convert -> LLM pipeline.

1. Saves an uploaded file to a temporary location.
2. Converts it to Markdown using the existing converter registry.
3. Builds a prompt combining the document content and user instructions.
4. Sends the prompt to the selected LLM provider.
5. Returns the LLM response.
"""

import tempfile
from dataclasses import dataclass
from pathlib import Path

from core.converter import CONVERTER_REGISTRY
from core.llm.base import BaseLLMProvider, LLMResponse


DEFAULT_SYSTEM_PROMPT = (
    "You are a document analysis assistant. The user will provide the content "
    "of a document along with instructions on what to extract, analyze, or "
    "answer. Follow the user's instructions precisely. Produce your output in "
    "well-structured Markdown format unless the user specifies otherwise."
)


@dataclass
class AnalysisResult:
    """Result of a document analysis run."""

    success: bool
    content: str = ""
    error_message: str = ""
    document_markdown: str = ""  # intermediate converted text


def analyze_document(
    file_name: str,
    file_bytes: bytes,
    user_prompt: str,
    provider: BaseLLMProvider,
    system_prompt: str = DEFAULT_SYSTEM_PROMPT,
) -> AnalysisResult:
    """Run the full analysis pipeline.

    Parameters
    ----------
    file_name:
        Original name of the uploaded file (used to determine extension).
    file_bytes:
        Raw bytes of the uploaded file.
    user_prompt:
        The user's instructions / questions about the document.
    provider:
        A configured ``BaseLLMProvider`` instance.
    system_prompt:
        System-level instruction for the LLM.

    Returns
    -------
    AnalysisResult
        The LLM's response text, or an error message if something failed.
    """

    # ------------------------------------------------------------------ #
    # Step 1 – Validate provider configuration
    # ------------------------------------------------------------------ #
    config_err = provider.validate_config()
    if config_err:
        return AnalysisResult(success=False, error_message=config_err)

    # ------------------------------------------------------------------ #
    # Step 2 – Save uploaded file to a temp directory
    # ------------------------------------------------------------------ #
    suffix = Path(file_name).suffix.lower()
    converter = CONVERTER_REGISTRY.get(suffix)

    if converter is None:
        return AnalysisResult(
            success=False,
            error_message=(
                f"Unsupported file type: '{suffix}'. "
                "The file cannot be converted to Markdown for analysis."
            ),
        )

    try:
        tmp_dir = tempfile.mkdtemp(prefix="doc_analyzer_")
        tmp_path = Path(tmp_dir) / file_name
        tmp_path.write_bytes(file_bytes)
    except Exception as exc:
        return AnalysisResult(
            success=False,
            error_message=f"Failed to save uploaded file: {exc}",
        )

    # ------------------------------------------------------------------ #
    # Step 3 – Convert to Markdown
    # ------------------------------------------------------------------ #
    try:
        conv_result = converter.convert(tmp_path)
    except Exception as exc:
        _cleanup(tmp_path)
        return AnalysisResult(
            success=False,
            error_message=f"Document conversion failed: {exc}",
        )

    if not conv_result.success:
        _cleanup(tmp_path)
        return AnalysisResult(
            success=False,
            error_message=f"Document conversion failed: {conv_result.error_message}",
        )

    document_markdown = conv_result.markdown
    _cleanup(tmp_path)

    # ------------------------------------------------------------------ #
    # Step 4 – Build the user message and call the LLM
    # ------------------------------------------------------------------ #
    user_message = (
        f"## Document Content\n\n{document_markdown}\n\n"
        f"---\n\n"
        f"## User Instructions\n\n{user_prompt}"
    )

    llm_response: LLMResponse = provider.generate(system_prompt, user_message)

    if not llm_response.success:
        return AnalysisResult(
            success=False,
            error_message=llm_response.error_message,
            document_markdown=document_markdown,
        )

    return AnalysisResult(
        success=True,
        content=llm_response.content,
        document_markdown=document_markdown,
    )


# ---------------------------------------------------------------------- #
# Helpers
# ---------------------------------------------------------------------- #


def _cleanup(tmp_path: Path) -> None:
    """Best-effort removal of the temporary file and its parent directory."""
    try:
        tmp_path.unlink(missing_ok=True)
        tmp_path.parent.rmdir()
    except OSError:
        pass
