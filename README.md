# Document Editor

A local tool for batch-converting files of any type to Markdown, with a Streamlit-based UI.

## Features

1. **Convert to Markdown** -- Point to a local directory and convert all files to `.md` format. Supports PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML, source code, images (OCR), emails, plain text, and legacy Office formats (.doc, .xls, .ppt, .rtf).
2. **File Type Scanner** -- Scan a directory and get a categorised breakdown of all file types present.

## Prerequisites

### Python

- Python 3.10 or higher

### Tesseract OCR (required for image-to-text conversion)

- **Windows**: Download the installer from <https://github.com/UB-Mannheim/tesseract/wiki> and add `tesseract.exe` to your PATH.
- **Linux**: `sudo apt install tesseract-ocr`
- **Mac**: `brew install tesseract`

### LibreOffice (required for legacy Office formats: .doc, .xls, .ppt, .rtf)

- **Windows**: Download from <https://www.libreoffice.org/download/> and ensure `soffice.exe` is on your PATH.
- **Linux**: `sudo apt install libreoffice`
- **Mac**: `brew install --cask libreoffice`

## Installation

```bash
# Clone the repository
git clone <repo-url>
cd Document-editor

# Create a virtual environment (recommended)
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
streamlit run app.py
```

The application will open in your default browser. Use the sidebar to navigate between features.

## Project Structure

```
Document-editor/
├── app.py                          # Streamlit entry point
├── requirements.txt
├── README.md
├── config/
│   └── settings.py                 # Supported extensions, categories, defaults
├── core/
│   ├── converter.py                # Batch conversion orchestrator
│   ├── file_scanner.py             # Directory scanner & file type detection
│   ├── failure_handler.py          # Failure logging & failed file management
│   └── converters/
│       ├── base.py                 # Abstract base converter
│       ├── markitdown_converter.py # PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML
│       ├── legacy_office_converter.py # .doc, .xls, .ppt, .rtf via LibreOffice
│       ├── code_converter.py       # Source code -> Markdown code blocks
│       ├── image_converter.py      # Images -> OCR + base64
│       ├── email_converter.py      # .eml email files
│       └── text_converter.py       # Plain text files
├── ui/
│   ├── pages/
│   │   ├── convert_page.py         # Conversion UI
│   │   └── scan_page.py            # File type scanner UI
│   └── components/
│       └── common.py               # Shared UI widgets
└── logs/
```
