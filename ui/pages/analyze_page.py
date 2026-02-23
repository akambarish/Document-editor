"""
Feature 3 – Document Analyzer page.

Provides a Streamlit UI where the user uploads a document, enters analysis
instructions (prompt), configures an LLM provider, and receives the LLM's
response rendered as Markdown with a download option.
"""

from pathlib import Path

import streamlit as st

from config.settings import LLM_PROVIDERS, SUPPORTED_EXTENSIONS, DEFAULT_SYSTEM_PROMPT
from core.document_analyzer import analyze_document
from core.llm.registry import get_provider


# ---------------------------------------------------------------------- #
# Helpers
# ---------------------------------------------------------------------- #

def _file_type_list() -> list[str]:
    """Build a sorted list of supported extensions for the file uploader."""
    return sorted(SUPPORTED_EXTENSIONS)


# ---------------------------------------------------------------------- #
# Sidebar – LLM configuration
# ---------------------------------------------------------------------- #

def _render_llm_config() -> dict:
    """Render LLM configuration widgets in the sidebar and return settings."""

    st.sidebar.markdown("### LLM Configuration")

    provider_names = list(LLM_PROVIDERS.keys())
    provider_name = st.sidebar.selectbox(
        "Provider",
        options=provider_names,
        key="analyzer_provider",
        help="Select the LLM provider to use for document analysis.",
    )

    # Model selection
    preset_models = LLM_PROVIDERS.get(provider_name, [])
    if preset_models:
        model = st.sidebar.selectbox(
            "Model",
            options=preset_models,
            key="analyzer_model",
            help="Choose a model from the provider.",
        )
    else:
        model = st.sidebar.text_input(
            "Model Name",
            value="llama3",
            key="analyzer_model_custom",
            help="Enter the Ollama model name (e.g. llama3, mistral, codellama).",
        )

    # API key (not needed for Ollama)
    api_key = ""
    ollama_host = ""

    if provider_name == "Ollama":
        ollama_host = st.sidebar.text_input(
            "Ollama Host URL",
            value="http://localhost:11434",
            key="analyzer_ollama_host",
            help="URL of the local Ollama server.",
        )
    else:
        api_key = st.sidebar.text_input(
            "API Key",
            type="password",
            key="analyzer_api_key",
            help=f"Enter your {provider_name} API key. It is stored in session only.",
        )

    # Advanced: system prompt override
    with st.sidebar.expander("Advanced Settings"):
        system_prompt = st.text_area(
            "System Prompt",
            value=DEFAULT_SYSTEM_PROMPT,
            height=120,
            key="analyzer_system_prompt",
            help="System-level instruction sent to the LLM.",
        )

    return {
        "provider_name": provider_name,
        "model": model,
        "api_key": api_key,
        "ollama_host": ollama_host,
        "system_prompt": system_prompt,
    }


# ---------------------------------------------------------------------- #
# Main page
# ---------------------------------------------------------------------- #

def render() -> None:
    """Render the Document Analyzer page."""

    st.header("Document Analyzer")
    st.markdown(
        "Upload a document, enter your analysis instructions, and let an LLM "
        "extract information, answer questions, or reformat the content. "
        "The output is displayed below and available for download as a `.md` file."
    )

    # LLM config in sidebar
    llm_config = _render_llm_config()

    st.divider()

    # ------------------------------------------------------------------ #
    # File upload
    # ------------------------------------------------------------------ #
    uploaded_file = st.file_uploader(
        "Upload a document",
        type=_file_type_list(),
        key="analyzer_file",
        help="Select a file to analyze. All formats supported by the converter are accepted.",
    )

    if uploaded_file:
        st.caption(
            f":white_check_mark: **{uploaded_file.name}** "
            f"({uploaded_file.size / 1024:.1f} KB)"
        )

    # ------------------------------------------------------------------ #
    # Prompt input
    # ------------------------------------------------------------------ #
    st.markdown("#### Analysis Instructions")
    user_prompt = st.text_area(
        "Enter your prompt",
        placeholder=(
            "Examples:\n"
            "- Extract all key dates, names, and monetary amounts from this document.\n"
            "- Summarize this document in 3 bullet points.\n"
            "- Convert this data into a Markdown table with columns: Name, Date, Amount.\n"
            "- What are the main risks mentioned in this contract?"
        ),
        height=150,
        key="analyzer_prompt",
        label_visibility="collapsed",
    )

    st.divider()

    # ------------------------------------------------------------------ #
    # Analyze button
    # ------------------------------------------------------------------ #
    can_analyze = bool(uploaded_file and user_prompt.strip())

    if not can_analyze:
        st.info("Upload a document and enter your analysis instructions to get started.")

    analyze_btn = st.button(
        "Analyze Document",
        disabled=not can_analyze,
        type="primary",
        use_container_width=True,
    )

    if analyze_btn and can_analyze:
        _run_analysis(uploaded_file, user_prompt, llm_config)


# ---------------------------------------------------------------------- #
# Analysis runner
# ---------------------------------------------------------------------- #

def _run_analysis(uploaded_file, user_prompt: str, llm_config: dict) -> None:
    """Execute the document analysis pipeline and display results."""

    # Build provider kwargs
    provider_kwargs = {}
    if llm_config["provider_name"] == "Ollama":
        provider_kwargs["host"] = llm_config["ollama_host"]

    # Validate API key early for non-Ollama providers
    if llm_config["provider_name"] != "Ollama" and not llm_config["api_key"]:
        st.error(
            f"Please enter your {llm_config['provider_name']} API key "
            "in the sidebar under **LLM Configuration**."
        )
        return

    # Instantiate provider
    try:
        provider = get_provider(
            provider_name=llm_config["provider_name"],
            api_key=llm_config["api_key"],
            model=llm_config["model"],
            **provider_kwargs,
        )
    except ValueError as exc:
        st.error(str(exc))
        return

    # Run analysis with a spinner
    with st.spinner("Analyzing document... This may take a moment."):
        result = analyze_document(
            file_name=uploaded_file.name,
            file_bytes=uploaded_file.getvalue(),
            user_prompt=user_prompt,
            provider=provider,
            system_prompt=llm_config["system_prompt"],
        )

    # ------------------------------------------------------------------ #
    # Display results
    # ------------------------------------------------------------------ #
    if not result.success:
        st.error(f"Analysis failed: {result.error_message}")
        # Still show converted markdown if available
        if result.document_markdown:
            with st.expander("Converted Document (Markdown)", expanded=False):
                st.markdown(result.document_markdown)
        return

    st.success("Analysis complete!")

    # Output tabs: rendered view and raw markdown
    tab_rendered, tab_raw = st.tabs(["Rendered Output", "Raw Markdown"])

    with tab_rendered:
        st.markdown(result.content)

    with tab_raw:
        st.text_area(
            "Raw Markdown output",
            value=result.content,
            height=400,
            key="analyzer_output_raw",
            label_visibility="collapsed",
        )

    # Download button
    output_filename = Path(uploaded_file.name).stem + "_analysis.md"
    st.download_button(
        label="Download as .md",
        data=result.content,
        file_name=output_filename,
        mime="text/markdown",
        use_container_width=True,
    )

    # Optionally show the intermediate converted document
    with st.expander("Converted Document (intermediate Markdown)", expanded=False):
        st.markdown(result.document_markdown)
