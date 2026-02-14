"""
Conversion orchestrator.

Builds a registry of file-extension -> converter mappings and provides a
``batch_convert`` function that walks an input directory, converts every
supported file, and writes the results to the output directory.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from config.settings import (
    CODE_EXTENSIONS,
    EMAIL_EXTENSIONS,
    IMAGE_EXTENSIONS,
    LEGACY_OFFICE_EXTENSIONS,
    MARKITDOWN_EXTENSIONS,
    SUPPORTED_EXTENSIONS,
    TEXT_EXTENSIONS,
)
from core.converters.base import BaseConverter
from core.converters.code_converter import CodeConverter
from core.converters.email_converter import EmailConverter
from core.converters.image_converter import ImageConverter
from core.converters.legacy_office_converter import LegacyOfficeConverter
from core.converters.markitdown_converter import MarkitdownConverter
from core.converters.text_converter import TextConverter
from core.failure_handler import FailureHandler

# ---------------------------------------------------------------------- #
# Registry builder
# ---------------------------------------------------------------------- #

def _build_registry() -> dict[str, BaseConverter]:
    """Create the extension -> converter mapping."""
    registry: dict[str, BaseConverter] = {}

    markitdown = MarkitdownConverter()
    legacy = LegacyOfficeConverter()
    code = CodeConverter()
    image = ImageConverter()
    email = EmailConverter()
    text = TextConverter()

    for ext in MARKITDOWN_EXTENSIONS:
        registry[ext] = markitdown
    for ext in LEGACY_OFFICE_EXTENSIONS:
        registry[ext] = legacy
    for ext in CODE_EXTENSIONS:
        # Some code extensions (.html, .css, .json, etc.) may already be in
        # MARKITDOWN_EXTENSIONS.  markitdown gives richer output for those, so
        # we only add code-converter for extensions not already registered.
        if ext not in registry:
            registry[ext] = code
    for ext in IMAGE_EXTENSIONS:
        registry[ext] = image
    for ext in EMAIL_EXTENSIONS:
        registry[ext] = email
    for ext in TEXT_EXTENSIONS:
        registry[ext] = text

    return registry


CONVERTER_REGISTRY: dict[str, BaseConverter] = _build_registry()

# ---------------------------------------------------------------------- #
# Batch conversion result
# ---------------------------------------------------------------------- #


@dataclass
class BatchResult:
    """Aggregate statistics for a batch conversion run."""

    total: int = 0
    converted: int = 0
    failed: int = 0
    skipped: int = 0
    details: list[dict] = field(default_factory=list)


# Type alias for the progress callback used by the UI layer.
# Signature: callback(current_index, total, file_path, status_message)
ProgressCallback = Callable[[int, int, Path, str], None]

# ---------------------------------------------------------------------- #
# Main entry point
# ---------------------------------------------------------------------- #


def batch_convert(
    input_dir: Path,
    output_dir: Path,
    failed_dir: Path,
    progress_cb: ProgressCallback | None = None,
) -> BatchResult:
    """Walk *input_dir* recursively, convert every supported file, and write
    ``.md`` output to *output_dir* preserving subfolder structure.

    Parameters
    ----------
    input_dir:
        Root directory to scan for files.
    output_dir:
        Where to write the generated ``.md`` files.
    failed_dir:
        Where to copy files that could not be converted and store
        ``failure_log.json``.
    progress_cb:
        Optional callback invoked after processing each file.

    Returns
    -------
    BatchResult
        Aggregate statistics.
    """
    input_dir = Path(input_dir).resolve()
    output_dir = Path(output_dir).resolve()
    failed_dir = Path(failed_dir).resolve()

    output_dir.mkdir(parents=True, exist_ok=True)
    failure_handler = FailureHandler(failed_dir)

    # Collect all files (excluding hidden dirs / files)
    all_files = sorted(
        f for f in input_dir.rglob("*")
        if f.is_file() and not any(part.startswith(".") for part in f.parts)
    )

    result = BatchResult(total=len(all_files))

    for idx, file_path in enumerate(all_files):
        ext = file_path.suffix.lower()

        # Check if the extension is supported
        converter = CONVERTER_REGISTRY.get(ext)
        if converter is None:
            result.skipped += 1
            result.details.append({
                "file": str(file_path),
                "status": "skipped",
                "message": f"Unsupported extension: {ext}",
            })
            if progress_cb:
                progress_cb(idx + 1, result.total, file_path, f"Skipped (unsupported: {ext})")
            continue

        # Attempt conversion
        if progress_cb:
            progress_cb(idx + 1, result.total, file_path, f"Converting {file_path.name}...")

        conv_result = converter.convert(file_path)

        if conv_result.success:
            # Write .md output preserving subfolder hierarchy
            try:
                rel = file_path.relative_to(input_dir)
            except ValueError:
                rel = Path(file_path.name)

            out_path = output_dir / rel.with_suffix(".md")
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(conv_result.markdown, encoding="utf-8")

            result.converted += 1
            result.details.append({
                "file": str(file_path),
                "status": "converted",
                "output": str(out_path),
            })
            if progress_cb:
                progress_cb(idx + 1, result.total, file_path, f"Converted -> {out_path.name}")
        else:
            failure_handler.record_failure(
                source_file=file_path,
                input_dir=input_dir,
                error_message=conv_result.error_message,
            )
            result.failed += 1
            result.details.append({
                "file": str(file_path),
                "status": "failed",
                "message": conv_result.error_message,
            })
            if progress_cb:
                progress_cb(idx + 1, result.total, file_path, f"FAILED: {conv_result.error_message}")

    return result
