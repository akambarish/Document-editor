"""
Converter for source-code files.

Wraps the file content in a fenced Markdown code block with the appropriate
language tag so that syntax highlighting is preserved.
"""

from pathlib import Path

from config.settings import EXTENSION_LANGUAGE_MAP
from core.converters.base import BaseConverter, ConversionResult


class CodeConverter(BaseConverter):
    """Convert source code files into Markdown with fenced code blocks."""

    def convert(self, file_path: Path) -> ConversionResult:
        try:
            content = self._safe_read_text(file_path)
            lang = EXTENSION_LANGUAGE_MAP.get(file_path.suffix.lower(), "")
            filename = file_path.name

            markdown_parts = [
                f"# {filename}\n",
                f"```{lang}",
                content,
                "```\n",
            ]
            return ConversionResult(success=True, markdown="\n".join(markdown_parts))
        except Exception as exc:
            return ConversionResult(
                success=False,
                error_message=f"Code conversion failed: {exc}",
            )
