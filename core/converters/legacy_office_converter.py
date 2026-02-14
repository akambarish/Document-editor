"""
Converter for legacy Office binary formats (.doc, .xls, .ppt, .rtf).

Uses LibreOffice in headless mode to convert the file to its modern
equivalent (.docx, .xlsx, .pptx), then delegates to ``MarkitdownConverter``.
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

from config.settings import LEGACY_OFFICE_EXTENSIONS
from core.converters.base import BaseConverter, ConversionResult
from core.converters.markitdown_converter import MarkitdownConverter


def _find_libreoffice() -> str | None:
    """Return the path to ``soffice`` if it is on the system PATH."""
    return shutil.which("soffice")


class LegacyOfficeConverter(BaseConverter):
    """Two-stage converter: LibreOffice -> modern format -> markitdown."""

    def __init__(self) -> None:
        self._markitdown = MarkitdownConverter()

    def convert(self, file_path: Path) -> ConversionResult:
        soffice = _find_libreoffice()
        if soffice is None:
            return ConversionResult(
                success=False,
                error_message=(
                    "LibreOffice not found -- it is required to convert "
                    f"legacy Office format '{file_path.suffix}'. "
                    "Please install LibreOffice and ensure 'soffice' is on your PATH."
                ),
            )

        ext = file_path.suffix.lower()
        target_format = LEGACY_OFFICE_EXTENSIONS.get(ext)
        if target_format is None:
            return ConversionResult(
                success=False,
                error_message=f"Unsupported legacy format: {ext}",
            )

        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                # Stage 1: LibreOffice headless conversion
                cmd = [
                    soffice,
                    "--headless",
                    "--convert-to", target_format,
                    "--outdir", tmpdir,
                    str(file_path),
                ]
                proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                if proc.returncode != 0:
                    return ConversionResult(
                        success=False,
                        error_message=(
                            f"LibreOffice conversion failed (exit {proc.returncode}): "
                            f"{proc.stderr.strip()}"
                        ),
                    )

                # Find the converted file in the temp directory
                converted_files = list(Path(tmpdir).glob(f"*.{target_format}"))
                if not converted_files:
                    return ConversionResult(
                        success=False,
                        error_message="LibreOffice produced no output file.",
                    )

                converted_path = converted_files[0]

                # Stage 2: pass modern format through markitdown
                return self._markitdown.convert(converted_path)

        except subprocess.TimeoutExpired:
            return ConversionResult(
                success=False,
                error_message="LibreOffice conversion timed out after 120 seconds.",
            )
        except Exception as exc:
            return ConversionResult(
                success=False,
                error_message=f"Legacy conversion failed: {exc}",
            )
