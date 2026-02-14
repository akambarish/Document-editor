"""
Converter for image files.

Performs OCR via *pytesseract* to extract text and embeds the original image
as a base64 data URI in the Markdown output.
"""

import base64
import mimetypes
from pathlib import Path

from core.converters.base import BaseConverter, ConversionResult


class ImageConverter(BaseConverter):
    """Convert images to Markdown with OCR text and base64-embedded image."""

    def convert(self, file_path: Path) -> ConversionResult:
        try:
            # Read raw bytes for base64 encoding
            image_bytes = file_path.read_bytes()

            # Determine MIME type
            mime_type, _ = mimetypes.guess_type(str(file_path))
            if mime_type is None:
                mime_type = "image/png"

            # Base64-encode the image
            b64 = base64.b64encode(image_bytes).decode("ascii")
            data_uri = f"data:{mime_type};base64,{b64}"

            # Attempt OCR
            ocr_text = self._try_ocr(file_path)

            # Build Markdown
            lines = [
                f"# {file_path.name}\n",
                f"![{file_path.name}]({data_uri})\n",
            ]
            if ocr_text:
                lines.append("## Extracted Text (OCR)\n")
                lines.append(ocr_text)
                lines.append("")

            return ConversionResult(success=True, markdown="\n".join(lines))
        except Exception as exc:
            return ConversionResult(
                success=False,
                error_message=f"Image conversion failed: {exc}",
            )

    # ------------------------------------------------------------------ #

    @staticmethod
    def _try_ocr(file_path: Path) -> str:
        """Return OCR text for the image, or empty string on failure."""
        try:
            import pytesseract
            from PIL import Image

            img = Image.open(file_path)
            text: str = pytesseract.image_to_string(img)
            return text.strip()
        except ImportError:
            # pytesseract or Pillow not installed – skip OCR silently
            return ""
        except Exception:
            # Tesseract binary not found, corrupt image, etc.
            return ""
