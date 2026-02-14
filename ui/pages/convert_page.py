"""
Feature 1 – Convert to Markdown page.

Provides a Streamlit UI where the user enters input / output / failed
directory paths and kicks off a batch conversion.
"""

import json
from pathlib import Path

import streamlit as st

from config.settings import FAILURE_LOG_FILENAME, SUPPORTED_EXTENSIONS
from core.converter import batch_convert
from ui.components.common import (
    display_failure_log,
    output_path_input,
    path_input,
)


def render() -> None:
    """Render the Convert to Markdown page."""

    st.header("Convert to Markdown")
    st.markdown(
        "Point to a local directory and convert **all supported files** to "
        "`.md` format.  Subfolder structure is preserved in the output."
    )

    # Supported formats info
    with st.expander("Supported file formats"):
        exts = sorted(SUPPORTED_EXTENSIONS)
        # display in a nice wrapped layout
        st.code("  ".join(exts), language=None)

    st.divider()

    # ------------------------------------------------------------------ #
    # Path inputs
    # ------------------------------------------------------------------ #
    col1, col2, col3 = st.columns(3)
    with col1:
        input_dir = path_input(
            "Input Directory",
            key="convert_input_dir",
            help_text="Path to the folder containing files to convert.",
        )
    with col2:
        output_dir = output_path_input(
            "Output Directory",
            key="convert_output_dir",
            help_text="Where the generated .md files will be saved.",
        )
    with col3:
        failed_dir = output_path_input(
            "Failed Directory",
            key="convert_failed_dir",
            help_text="Where failed files and failure_log.json will be stored.",
        )

    st.divider()

    # ------------------------------------------------------------------ #
    # Conversion trigger
    # ------------------------------------------------------------------ #
    can_start = bool(input_dir and output_dir and failed_dir)

    if not can_start:
        st.info("Please fill in all three directory paths above to start.")

    start = st.button(
        "Start Conversion",
        disabled=not can_start,
        type="primary",
        use_container_width=True,
    )

    if start and can_start:
        input_path = Path(input_dir)
        if not input_path.exists() or not input_path.is_dir():
            st.error(f"Input directory does not exist: {input_dir}")
            return

        _run_conversion(input_path, Path(output_dir), Path(failed_dir))


# ---------------------------------------------------------------------- #
# Conversion runner (separated for clarity)
# ---------------------------------------------------------------------- #


def _run_conversion(input_path: Path, output_path: Path, failed_path: Path) -> None:
    """Execute the batch conversion with live progress updates."""

    progress_bar = st.progress(0, text="Starting conversion...")
    status_area = st.empty()
    log_lines: list[str] = []

    def _progress_cb(current: int, total: int, file_path: Path, message: str) -> None:
        pct = current / total if total else 1.0
        progress_bar.progress(pct, text=f"[{current}/{total}] {message}")
        log_lines.append(f"[{current}/{total}] {file_path.name} — {message}")

    # Run conversion
    result = batch_convert(
        input_dir=input_path,
        output_dir=output_path,
        failed_dir=failed_path,
        progress_cb=_progress_cb,
    )

    progress_bar.progress(1.0, text="Conversion complete!")

    # ------------------------------------------------------------------ #
    # Summary
    # ------------------------------------------------------------------ #
    st.divider()
    st.subheader("Results")

    col_a, col_b, col_c, col_d = st.columns(4)
    col_a.metric("Total Files", result.total)
    col_b.metric("Converted", result.converted)
    col_c.metric("Failed", result.failed)
    col_d.metric("Skipped", result.skipped)

    # Detailed log
    with st.expander("Conversion Log", expanded=False):
        st.text("\n".join(log_lines) if log_lines else "No files processed.")

    # Failure log
    failure_log_path = failed_path / FAILURE_LOG_FILENAME
    if failure_log_path.exists():
        try:
            entries = json.loads(failure_log_path.read_text(encoding="utf-8"))
        except Exception:
            entries = []
        display_failure_log(entries)

    # Per-file detail table
    if result.details:
        with st.expander("Per-File Details", expanded=False):
            for d in result.details:
                icon = {"converted": ":white_check_mark:", "failed": ":x:", "skipped": ":fast_forward:"}.get(
                    d["status"], ""
                )
                msg = d.get("message", d.get("output", ""))
                st.markdown(f"{icon} **{Path(d['file']).name}** — {d['status']}: {msg}")
