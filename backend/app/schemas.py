"""
Pydantic schemas for request/response models.
"""

from pydantic import BaseModel, Field


class ConvertResponse(BaseModel):
    """Response model for successful conversion."""
    markdown: str = Field(..., description="Converted Markdown content with base64 images")
    filename: str = Field(..., description="Generated filename for the .md file")
    original_name: str = Field(..., description="Original uploaded filename")


class ErrorResponse(BaseModel):
    """Response model for errors."""
    detail: str = Field(..., description="Error message describing what went wrong")
