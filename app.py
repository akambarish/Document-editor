"""
MD File Converter – FastAPI application entry point.

Run with:
    uvicorn main:app --reload
"""

import shutil
import tempfile
import uuid
import zipfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from config.settings import APP_TITLE, EXTENSION_CATEGORIES, SUPPORTED_EXTENSIONS
from core.converter import batch_convert

app = FastAPI(title=APP_TITLE)

STATIC_DIR = Path(__file__).resolve().parent / "static"
JOBS_DIR = Path(tempfile.gettempdir()) / "md_converter_jobs"
JOBS_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
async def index():
    index_file = STATIC_DIR / "index.html"
    return HTMLResponse(index_file.read_text(encoding="utf-8"))


@app.get("/api/formats")
async def supported_formats():
    grouped: dict[str, list[str]] = {}
    for ext in sorted(SUPPORTED_EXTENSIONS):
        cat = EXTENSION_CATEGORIES.get(ext, "Other")
        grouped.setdefault(cat, []).append(ext)
    return {"extensions": sorted(SUPPORTED_EXTENSIONS), "categories": grouped}


@app.post("/api/convert")
async def convert(files: list[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded.")

    job_id = uuid.uuid4().hex
    job_path = JOBS_DIR / job_id
    input_dir = job_path / "input"
    output_dir = job_path / "output"
    failed_dir = job_path / "failed"
    input_dir.mkdir(parents=True, exist_ok=True)

    for uploaded in files:
        dest = input_dir / uploaded.filename
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("wb") as f:
            shutil.copyfileobj(uploaded.file, f)

    result = batch_convert(
        input_dir=input_dir,
        output_dir=output_dir,
        failed_dir=failed_dir,
    )

    zip_path = job_path / "result.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for md_file in output_dir.rglob("*.md"):
            zf.write(md_file, md_file.relative_to(output_dir))

    # Strip server-side temp paths from details so only filenames are exposed
    clean_details = []
    for d in result.details:
        clean = {
            "file": Path(d["file"]).name,
            "status": d["status"],
        }
        if "message" in d:
            clean["message"] = d["message"]
        if "output" in d:
            clean["output"] = Path(d["output"]).name
        clean_details.append(clean)

    return {
        "job_id": job_id,
        "total": result.total,
        "converted": result.converted,
        "failed": result.failed,
        "skipped": result.skipped,
        "details": clean_details,
    }


@app.get("/api/download/{job_id}")
async def download(job_id: str):
    # Validate job_id is a hex string to prevent path traversal
    if not job_id.isalnum():
        raise HTTPException(status_code=400, detail="Invalid job ID.")

    zip_path = JOBS_DIR / job_id / "result.zip"
    if not zip_path.exists():
        raise HTTPException(status_code=404, detail="Download not found. It may have expired.")

    return FileResponse(
        path=str(zip_path),
        media_type="application/zip",
        filename="converted_markdown.zip",
    )
