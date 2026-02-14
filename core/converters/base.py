"""
Abstract base class for all file-to-Markdown converters.

Every converter must subclass ``BaseConverter`` and implement the ``convert``
method.  The orchestrator uses this interface so that new format support can
be added without touching existing code.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ConversionResult:
    """Value object returned by every converter."""

    success: bool
    markdown: str = ""
    error_message: str = ""


class BaseConverter(ABC):
    """Interface that every format-specific converter must implement."""

    @abstractmethod
    def convert(self, file_path: Path) -> ConversionResult:
        """Convert *file_path* to Markdown text.

        Parameters
        ----------
        file_path:
            Absolute path to the source file.

        Returns
        -------
        ConversionResult
            Contains the Markdown string on success, or an error message on
            failure.
        """

    # Convenience ---------------------------------------------------------- #

    @staticmethod
    def _safe_read_text(file_path: Path, encoding: str = "utf-8") -> str:
        """Read a text file, trying the given encoding first, then latin-1."""
        try:
            return file_path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            return file_path.read_text(encoding="latin-1")
