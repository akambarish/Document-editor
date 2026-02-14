"""
Converter for formats handled natively by Microsoft's *markitdown* library:
PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML, ZIP.
"""

from pathlib import Path

from markitdown import MarkItDown

from core.converters.base import BaseConverter, ConversionResult


class MarkitdownConverter(BaseConverter):
    """Delegates conversion to the ``markitdown`` library."""

    def __init__(self) -> None:
        self._md = MarkItDown()

    def convert(self, file_path: Path) -> ConversionResult:
        try:
            result = self._md.convert(str(file_path))
            markdown = result.text_content.strip() if result.text_content else ""
            if not markdown:
                return ConversionResult(
                    success=False,
                    error_message=f"markitdown returned empty content for {file_path.name}",
                )
            return ConversionResult(success=True, markdown=markdown)
        except Exception as exc:
            return ConversionResult(
                success=False,
                error_message=f"markitdown conversion failed: {exc}",
            )
