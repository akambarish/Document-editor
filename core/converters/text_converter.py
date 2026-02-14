"""
Converter for plain-text files (.txt, .log, .rst, .tex, .md).

The content is included as-is (it is already readable text). A title heading
is prepended for consistency.
"""

from pathlib import Path

from core.converters.base import BaseConverter, ConversionResult


class TextConverter(BaseConverter):
    """Pass plain text through with a Markdown heading."""

    def convert(self, file_path: Path) -> ConversionResult:
        try:
            content = self._safe_read_text(file_path)
            markdown = f"# {file_path.name}\n\n{content}\n"
            return ConversionResult(success=True, markdown=markdown)
        except Exception as exc:
            return ConversionResult(
                success=False,
                error_message=f"Text conversion failed: {exc}",
            )
