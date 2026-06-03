"""
Conversion API router.

Provides the POST /convert endpoint for file upload and conversion.
"""

from fastapi import APIRouter, File, UploadFile, HTTPException

from app.schemas import ConvertResponse, ErrorResponse
from app.services.converter import (
    convert_file_to_markdown,
    generate_markdown_filename,
    validate_file_size,
)

router = APIRouter(prefix="/api", tags=["convert"])


@router.post(
    "/convert",
    response_model=ConvertResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid file or unsupported format"},
        413: {"model": ErrorResponse, "description": "File too large"},
        500: {"model": ErrorResponse, "description": "Conversion failed"},
    },
    summary="Convert document to Markdown",
    description="Upload a .doc, .docx, or .pdf file and get back Markdown with base64-embedded images.",
)
async def convert_document(file: UploadFile = File(..., description="Document to convert")):
    """
    Convert an uploaded document to Markdown.

    - **file**: Must be .doc, .docx, or .pdf (max 10MB)
    - Returns JSON with markdown content, suggested filename, and original name
    - Images in the document are embedded as base64 data URIs
    """

    # Validate file extension before reading content
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    # Read file content
    try:
        content = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read uploaded file: {str(e)}")

    # Validate file size
    try:
        validate_file_size(len(content))
    except ValueError as e:
        raise HTTPException(status_code=413, detail=str(e))

    # Convert to markdown
    try:
        markdown = convert_file_to_markdown(content, file.filename)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Build response
    md_filename = generate_markdown_filename(file.filename)

    return ConvertResponse(
        markdown=markdown,
        filename=md_filename,
        original_name=file.filename,
    )
