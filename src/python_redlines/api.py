import os
import secrets
import zipfile
import io
from typing import Annotated

from dotenv import load_dotenv
from fastapi import (
    FastAPI,
    File,
    UploadFile,
    Form,
    Response,
    Depends,
    HTTPException,
    status,
    Header,
)
from fastapi.responses import StreamingResponse
from python_redlines.engines import XmlPowerToolsEngine

load_dotenv()

app = FastAPI()

engine = XmlPowerToolsEngine()

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def get_api_token():
    """
    Loads the API token from environment variables.
    """
    token = os.getenv("API_TOKEN")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API token not configured on server",
        )
    return token


async def verify_token(
    x_api_token: Annotated[str, Header()],
    api_token: str = Depends(get_api_token),
):
    """
    Verifies the API token provided in the request header.
    """
    if not secrets.compare_digest(x_api_token, api_token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API Token"
        )


@app.post("/redline/single", dependencies=[Depends(verify_token)])
async def redline_single(
    original: UploadFile = File(...),
    modified: UploadFile = File(...),
    author_tag: str = Form("Author"),
):
    """
    Accepts two .docx files and returns a single redlined .docx file.
    """
    original_content = await original.read()
    modified_content = await modified.read()

    if len(original_content) > MAX_FILE_SIZE or len(modified_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds the limit of {MAX_FILE_SIZE // (1024*1024)}MB",
        )

    redline_output, _, _ = engine.run_redline(
        author_tag, original_content, modified_content
    )

    return Response(
        content=redline_output,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": "attachment; filename=redline.docx"},
    )


@app.post("/redline/double", dependencies=[Depends(verify_token)])
async def redline_double(
    original: UploadFile = File(...),
    modified: UploadFile = File(...),
    author_tag: str = Form("Author"),
):
    """
    Accepts two .docx files and returns a zip archive with two redlined documents.
    """
    original_content = await original.read()
    modified_content = await modified.read()

    if len(original_content) > MAX_FILE_SIZE or len(modified_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds the limit of {MAX_FILE_SIZE // (1024*1024)}MB",
        )

    # Redline 1: Original -> Modified
    redline_om, _, _ = engine.run_redline(
        author_tag, original_content, modified_content
    )

    # Redline 2: Modified -> Original
    redline_mo, _, _ = engine.run_redline(
        author_tag, modified_content, original_content
    )

    # Create a zip file in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w") as zip_file:
        zip_file.writestr("redline_original_vs_modified.docx", redline_om)
        zip_file.writestr("redline_modified_vs_original.docx", redline_mo)

    zip_buffer.seek(0)

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=redlines.zip"},
    )