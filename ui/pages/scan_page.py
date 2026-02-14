"""
Feature 2 – File Type Scanner page.

Provides a Streamlit UI where the user enters a directory path, scans it,
and sees a categorised breakdown of all file types present.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from core.file_scanner import ScanResult, format_size, scan_directory
from ui.components.common import path_input


def render() -> None:
    """Render the File Type Scanner page."""

    st.header("File Type Scanner")
    st.markdown(
        "Enter a directory path to recursively scan and identify all file "
        "types present."
    )

    scan_dir = path_input(
        "Directory to Scan",
        key="scan_dir_input",
        help_text="Absolute path to the folder you want to analyse.",
    )

    st.divider()

    can_scan = bool(scan_dir)
    scan_btn = st.button(
        "Scan Directory",
        disabled=not can_scan,
        type="primary",
        use_container_width=True,
    )

    if scan_btn and can_scan:
        dir_path = Path(scan_dir)
        if not dir_path.exists() or not dir_path.is_dir():
            st.error(f"Directory does not exist: {scan_dir}")
            return

        with st.spinner("Scanning directory..."):
            result = scan_directory(dir_path)

        _display_results(result)


# ---------------------------------------------------------------------- #
# Display helpers
# ---------------------------------------------------------------------- #


def _display_results(result: ScanResult) -> None:
    """Render scan results with metrics, tables, and a chart."""

    # ------------------------------------------------------------------ #
    # Summary metrics
    # ------------------------------------------------------------------ #
    st.divider()
    st.subheader("Summary")

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Files", f"{result.total_files:,}")
    col2.metric("Unique Extensions", result.total_extensions)
    col3.metric("Total Size", format_size(result.total_size))

    if not result.total_files:
        st.info("No files found in the directory.")
        return

    # ------------------------------------------------------------------ #
    # Category distribution chart
    # ------------------------------------------------------------------ #
    st.subheader("Distribution by Category")

    chart_data: dict[str, int] = {}
    for cat, stats_list in sorted(result.by_category.items()):
        chart_data[cat] = sum(s.count for s in stats_list)

    df_chart = pd.DataFrame(
        {"Category": list(chart_data.keys()), "Files": list(chart_data.values())}
    )
    df_chart = df_chart.set_index("Category")
    st.bar_chart(df_chart)

    # ------------------------------------------------------------------ #
    # Per-category tables
    # ------------------------------------------------------------------ #
    st.subheader("Details by Category")

    for cat in sorted(result.by_category.keys()):
        stats_list = result.by_category[cat]
        total_in_cat = sum(s.count for s in stats_list)

        with st.expander(f"{cat} ({total_in_cat} files)", expanded=False):
            rows = []
            for s in stats_list:
                rows.append({
                    "Extension": s.extension,
                    "Count": s.count,
                    "Total Size": format_size(s.total_size),
                    "Examples": ", ".join(s.examples),
                })
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)
