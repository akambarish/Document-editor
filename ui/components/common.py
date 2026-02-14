"""
Shared Streamlit UI widgets used across multiple pages.
"""

from pathlib import Path

import streamlit as st


def path_input(label: str, key: str, help_text: str = "") -> str:
    """Render a text input for a directory path and return the value.

    Also displays a small validation indicator beneath the input.
    """
    value = st.text_input(label, key=key, help=help_text)
    if value:
        p = Path(value)
        if p.exists() and p.is_dir():
            st.caption(f":white_check_mark: Directory exists ({_count_files(p)} files)")
        elif p.exists():
            st.caption(":warning: Path exists but is not a directory.")
        else:
            st.caption(":information_source: Directory does not exist yet (will be created).")
    return value.strip() if value else ""


def output_path_input(label: str, key: str, help_text: str = "") -> str:
    """Render a text input for an output directory path.

    Unlike ``path_input``, this does not warn if the directory doesn't exist
    because it will be created automatically.
    """
    value = st.text_input(label, key=key, help=help_text)
    if value:
        p = Path(value)
        if p.exists() and p.is_dir():
            st.caption(":white_check_mark: Directory exists")
        elif p.exists():
            st.caption(":warning: Path exists but is not a directory.")
        else:
            st.caption(":file_folder: Directory will be created automatically.")
    return value.strip() if value else ""


def display_failure_log(entries: list[dict]) -> None:
    """Render the failure log inside an expandable section."""
    if not entries:
        st.info("No failures recorded.")
        return

    with st.expander(f"Failure Log ({len(entries)} entries)", expanded=False):
        for i, entry in enumerate(entries, 1):
            st.markdown(f"**{i}. {entry.get('source_file', 'N/A')}**")
            st.markdown(f"- Type: `{entry.get('file_type', '?')}`")
            st.markdown(f"- Error: {entry.get('error_message', 'Unknown')}")
            st.markdown(f"- Copied to: `{entry.get('copied_to', 'N/A')}`")
            st.markdown(f"- Time: {entry.get('timestamp', 'N/A')}")
            st.divider()


def _count_files(directory: Path) -> int:
    """Quick count of files in a directory (non-recursive, for preview)."""
    try:
        return sum(1 for f in directory.rglob("*") if f.is_file())
    except PermissionError:
        return -1
