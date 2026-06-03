"""
DOC-to-Markdown Converter — FastAPI Application

Provides a REST API to convert .doc, .docx, and .pdf files to Markdown
with base64-embedded images for seamless preview.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.convert import router as convert_router

# ── Application ──────────────────────────────────────────────────────────────

app = FastAPI(
    title="DOC-to-Markdown Converter",
    description=(
        "Upload .doc, .docx, or .pdf files and get high-quality Markdown output "
        "with images embedded as base64 for instant preview."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ─────────────────────────────────────────────────────────────────────

# Allow the Vite dev server (localhost:5173) and any other origins you need.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──────────────────────────────────────────────────────────────────

app.include_router(convert_router)


# ── Health check ─────────────────────────────────────────────────────────────

@app.get("/", tags=["health"])
async def root():
    """Health check endpoint."""
    return {"status": "ok", "service": "doc-to-markdown-converter"}


@app.get("/health", tags=["health"])
async def health():
    """Detailed health check."""
    return {"status": "healthy", "version": "1.0.0"}
