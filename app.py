"""
Document Editor – Streamlit application entry point.

Run with:
    streamlit run app.py
"""

import streamlit as st

from config.settings import APP_TITLE

# Page configuration (must be the first Streamlit call)
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=":page_facing_up:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------ #
# Sidebar navigation
# ------------------------------------------------------------------ #

st.sidebar.title(APP_TITLE)
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    options=[
        "Convert to Markdown",
        "File Type Scanner",
        "Document Analyzer",
    ],
    index=0,
    label_visibility="collapsed",
)

st.sidebar.markdown("---")
st.sidebar.caption("Document Editor v0.1.0")

# ------------------------------------------------------------------ #
# Page routing
# ------------------------------------------------------------------ #

if page == "Convert to Markdown":
    from ui.pages.convert_page import render as render_convert
    render_convert()
elif page == "File Type Scanner":
    from ui.pages.scan_page import render as render_scan
    render_scan()
elif page == "Document Analyzer":
    from ui.pages.analyze_page import render as render_analyze
    render_analyze()
