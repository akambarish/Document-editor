"""
Application configuration: supported file extensions, category mappings, and defaults.
"""

# ---------------------------------------------------------------------------
# File-type categories (used by both the converter registry and the scanner)
# ---------------------------------------------------------------------------

CATEGORY_DOCUMENTS = "Documents"
CATEGORY_SPREADSHEETS = "Spreadsheets"
CATEGORY_PRESENTATIONS = "Presentations"
CATEGORY_IMAGES = "Images"
CATEGORY_CODE = "Code"
CATEGORY_DATA = "Data"
CATEGORY_EMAIL = "Email"
CATEGORY_TEXT = "Text"
CATEGORY_WEB = "Web"
CATEGORY_ARCHIVE = "Archive"
CATEGORY_OTHER = "Other"

# ---------------------------------------------------------------------------
# Extension -> Category mapping  (used by the file-type scanner)
# ---------------------------------------------------------------------------

EXTENSION_CATEGORIES: dict[str, str] = {
    # Documents
    ".pdf": CATEGORY_DOCUMENTS,
    ".docx": CATEGORY_DOCUMENTS,
    ".doc": CATEGORY_DOCUMENTS,
    ".rtf": CATEGORY_DOCUMENTS,
    ".odt": CATEGORY_DOCUMENTS,
    # Spreadsheets
    ".xlsx": CATEGORY_SPREADSHEETS,
    ".xls": CATEGORY_SPREADSHEETS,
    ".csv": CATEGORY_SPREADSHEETS,
    ".ods": CATEGORY_SPREADSHEETS,
    ".tsv": CATEGORY_SPREADSHEETS,
    # Presentations
    ".pptx": CATEGORY_PRESENTATIONS,
    ".ppt": CATEGORY_PRESENTATIONS,
    ".odp": CATEGORY_PRESENTATIONS,
    # Images
    ".png": CATEGORY_IMAGES,
    ".jpg": CATEGORY_IMAGES,
    ".jpeg": CATEGORY_IMAGES,
    ".gif": CATEGORY_IMAGES,
    ".bmp": CATEGORY_IMAGES,
    ".tiff": CATEGORY_IMAGES,
    ".tif": CATEGORY_IMAGES,
    ".webp": CATEGORY_IMAGES,
    ".svg": CATEGORY_IMAGES,
    ".ico": CATEGORY_IMAGES,
    # Code
    ".py": CATEGORY_CODE,
    ".js": CATEGORY_CODE,
    ".ts": CATEGORY_CODE,
    ".jsx": CATEGORY_CODE,
    ".tsx": CATEGORY_CODE,
    ".java": CATEGORY_CODE,
    ".c": CATEGORY_CODE,
    ".cpp": CATEGORY_CODE,
    ".h": CATEGORY_CODE,
    ".hpp": CATEGORY_CODE,
    ".cs": CATEGORY_CODE,
    ".go": CATEGORY_CODE,
    ".rs": CATEGORY_CODE,
    ".rb": CATEGORY_CODE,
    ".php": CATEGORY_CODE,
    ".swift": CATEGORY_CODE,
    ".kt": CATEGORY_CODE,
    ".scala": CATEGORY_CODE,
    ".r": CATEGORY_CODE,
    ".m": CATEGORY_CODE,
    ".sh": CATEGORY_CODE,
    ".bash": CATEGORY_CODE,
    ".ps1": CATEGORY_CODE,
    ".bat": CATEGORY_CODE,
    ".cmd": CATEGORY_CODE,
    ".sql": CATEGORY_CODE,
    ".pl": CATEGORY_CODE,
    ".lua": CATEGORY_CODE,
    ".dart": CATEGORY_CODE,
    ".zig": CATEGORY_CODE,
    ".v": CATEGORY_CODE,
    ".nim": CATEGORY_CODE,
    ".ex": CATEGORY_CODE,
    ".exs": CATEGORY_CODE,
    ".erl": CATEGORY_CODE,
    ".hs": CATEGORY_CODE,
    ".ml": CATEGORY_CODE,
    ".clj": CATEGORY_CODE,
    ".groovy": CATEGORY_CODE,
    ".vb": CATEGORY_CODE,
    # Data / config
    ".json": CATEGORY_DATA,
    ".xml": CATEGORY_DATA,
    ".yaml": CATEGORY_DATA,
    ".yml": CATEGORY_DATA,
    ".toml": CATEGORY_DATA,
    ".ini": CATEGORY_DATA,
    ".cfg": CATEGORY_DATA,
    ".conf": CATEGORY_DATA,
    ".properties": CATEGORY_DATA,
    # Web
    ".html": CATEGORY_WEB,
    ".htm": CATEGORY_WEB,
    ".css": CATEGORY_WEB,
    ".scss": CATEGORY_WEB,
    ".less": CATEGORY_WEB,
    # Email
    ".eml": CATEGORY_EMAIL,
    ".msg": CATEGORY_EMAIL,
    # Text
    ".txt": CATEGORY_TEXT,
    ".md": CATEGORY_TEXT,
    ".rst": CATEGORY_TEXT,
    ".log": CATEGORY_TEXT,
    ".tex": CATEGORY_TEXT,
    # Archives
    ".zip": CATEGORY_ARCHIVE,
    ".tar": CATEGORY_ARCHIVE,
    ".gz": CATEGORY_ARCHIVE,
    ".rar": CATEGORY_ARCHIVE,
    ".7z": CATEGORY_ARCHIVE,
}

# ---------------------------------------------------------------------------
# Extension -> Markdown language tag  (used by CodeConverter)
# ---------------------------------------------------------------------------

EXTENSION_LANGUAGE_MAP: dict[str, str] = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".jsx": "jsx",
    ".tsx": "tsx",
    ".java": "java",
    ".c": "c",
    ".cpp": "cpp",
    ".h": "c",
    ".hpp": "cpp",
    ".cs": "csharp",
    ".go": "go",
    ".rs": "rust",
    ".rb": "ruby",
    ".php": "php",
    ".swift": "swift",
    ".kt": "kotlin",
    ".scala": "scala",
    ".r": "r",
    ".m": "objectivec",
    ".sh": "bash",
    ".bash": "bash",
    ".ps1": "powershell",
    ".bat": "batch",
    ".cmd": "batch",
    ".sql": "sql",
    ".pl": "perl",
    ".lua": "lua",
    ".dart": "dart",
    ".zig": "zig",
    ".v": "v",
    ".nim": "nim",
    ".ex": "elixir",
    ".exs": "elixir",
    ".erl": "erlang",
    ".hs": "haskell",
    ".ml": "ocaml",
    ".clj": "clojure",
    ".groovy": "groovy",
    ".vb": "vb",
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".scss": "scss",
    ".less": "less",
    ".json": "json",
    ".xml": "xml",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".toml": "toml",
    ".ini": "ini",
    ".cfg": "ini",
    ".conf": "conf",
}

# ---------------------------------------------------------------------------
# Legacy Office formats that need LibreOffice pre-processing
# ---------------------------------------------------------------------------

LEGACY_OFFICE_EXTENSIONS: dict[str, str] = {
    ".doc": "docx",
    ".xls": "xlsx",
    ".ppt": "pptx",
    ".rtf": "docx",
}

# ---------------------------------------------------------------------------
# Extensions handled by markitdown directly
# ---------------------------------------------------------------------------

MARKITDOWN_EXTENSIONS: set[str] = {
    ".pdf", ".docx", ".pptx", ".xlsx",
    ".html", ".htm",
    ".csv", ".json", ".xml",
    ".zip",
}

# ---------------------------------------------------------------------------
# Image extensions (for OCR converter)
# ---------------------------------------------------------------------------

IMAGE_EXTENSIONS: set[str] = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp",
    ".tiff", ".tif", ".webp",
}

# ---------------------------------------------------------------------------
# Code extensions (for code converter)
# ---------------------------------------------------------------------------

CODE_EXTENSIONS: set[str] = set(EXTENSION_LANGUAGE_MAP.keys())

# ---------------------------------------------------------------------------
# Text extensions (simple passthrough)
# ---------------------------------------------------------------------------

TEXT_EXTENSIONS: set[str] = {
    ".txt", ".md", ".rst", ".log", ".tex",
}

# ---------------------------------------------------------------------------
# Email extensions
# ---------------------------------------------------------------------------

EMAIL_EXTENSIONS: set[str] = {
    ".eml",
}

# ---------------------------------------------------------------------------
# All supported extensions (union of everything above)
# ---------------------------------------------------------------------------

SUPPORTED_EXTENSIONS: set[str] = (
    MARKITDOWN_EXTENSIONS
    | set(LEGACY_OFFICE_EXTENSIONS.keys())
    | IMAGE_EXTENSIONS
    | CODE_EXTENSIONS
    | TEXT_EXTENSIONS
    | EMAIL_EXTENSIONS
)

# ---------------------------------------------------------------------------
# App defaults
# ---------------------------------------------------------------------------

APP_TITLE = "Document Editor"
FAILURE_LOG_FILENAME = "failure_log.json"

# ---------------------------------------------------------------------------
# LLM provider configuration  (used by the Document Analyzer feature)
# ---------------------------------------------------------------------------

LLM_PROVIDERS: dict[str, list[str]] = {
    "OpenAI": ["gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"],
    "Anthropic": ["claude-sonnet-4-20250514", "claude-3-5-haiku-20241022"],
    "Google Gemini": ["gemini-1.5-pro", "gemini-1.5-flash"],
    "Ollama": [],  # user enters model name manually
}

DEFAULT_SYSTEM_PROMPT = (
    "You are a document analysis assistant. The user will provide the content "
    "of a document along with instructions on what to extract, analyze, or "
    "answer. Follow the user's instructions precisely. Produce your output in "
    "well-structured Markdown format unless the user specifies otherwise."
)
