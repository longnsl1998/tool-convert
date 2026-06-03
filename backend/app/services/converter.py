"""
Document-to-Markdown conversion service.

Pipeline:
  .docx  → python-docx → HTML (with base64 images) → markdownify → Markdown
  .pdf   → pdfminer.six → HTML → markdownify → Markdown
  .doc   → LibreOffice → .docx → (same as docx above)

Images embedded in .docx are extracted and inlined as base64 data URIs.
"""

import base64
import os
import re
import shutil
import subprocess
import tempfile
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET

from docx import Document as DocxDocument
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from markdownify import markdownify as md
from pdfminer.high_level import extract_text as pdf_extract_text
from pdfminer.layout import LAParams

# ── Constants ────────────────────────────────────────────────────────────────

SUPPORTED_EXTENSIONS = {".doc", ".docx", ".pdf"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

_MIME_MAP = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".bmp": "image/bmp",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
    ".tiff": "image/tiff",
    ".tif": "image/tiff",
    ".emf": "image/emf",
    ".wmf": "image/x-wmf",
}


# ── .doc → .docx (LibreOffice) ──────────────────────────────────────────────

def _convert_doc_to_docx(doc_path: str, tmp_dir: str) -> str:
    """Convert legacy .doc to .docx using LibreOffice headless."""
    try:
        result = subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "docx", "--outdir", tmp_dir, doc_path],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if result.returncode != 0:
            raise RuntimeError(f"LibreOffice conversion failed: {result.stderr}")

        docx_path = os.path.join(tmp_dir, Path(doc_path).stem + ".docx")
        if not os.path.exists(docx_path):
            raise RuntimeError("Converted .docx file not found after LibreOffice conversion")
        return docx_path

    except FileNotFoundError:
        raise RuntimeError(
            "LibreOffice is not installed. Cannot convert .doc files. "
            "Install it with: sudo apt install libreoffice"
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError("LibreOffice conversion timed out (>60s)")


# ── .docx → HTML (with base64 images) ───────────────────────────────────────

def _extract_docx_images(doc: DocxDocument) -> dict[str, str]:
    """
    Extract all images from a .docx document and return a mapping
    from relationship ID → base64 data URI.
    """
    image_map: dict[str, str] = {}

    for rel in doc.part.rels.values():
        if "image" in rel.reltype:
            try:
                blob = rel.target_part.blob
                ext = Path(rel.target_part.partname).suffix.lower()
                mime = _MIME_MAP.get(ext, "application/octet-stream")
                b64 = base64.b64encode(blob).decode("utf-8")
                image_map[rel.rId] = f"data:{mime};base64,{b64}"
            except Exception:
                continue

    return image_map


def _docx_element_to_html(element: ET.Element, image_map: dict[str, str]) -> str:
    """Recursively convert a docx XML element to HTML string."""
    tag = element.tag.split("}")[-1] if "}" in element.tag else element.tag
    nsmap = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
             "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
             "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
             "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
             "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture"}

    # ── Paragraph ────────────────────────────────────────────────────────
    if tag == "p":
        # Check heading level via pPr/pStyle
        heading_level = 0
        ppr = element.find("w:pPr", nsmap)
        if ppr is not None:
            pstyle = ppr.find("w:pStyle", nsmap)
            if pstyle is not None:
                val = pstyle.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val", "")
                if val.startswith("Heading"):
                    try:
                        heading_level = int(val.replace("Heading", "").strip())
                    except ValueError:
                        heading_level = 1
                elif val == "Title":
                    heading_level = 1

        # Check for list items
        is_list_item = False
        list_tag = "ul"
        if ppr is not None:
            numpr = ppr.find("w:numPr", nsmap)
            if numpr is not None:
                is_list_item = True
                ilvl = numpr.find("w:ilvl", nsmap)
                numid = numpr.find("w:numId", nsmap)
                # Simple heuristic: odd numId → ordered, even → unordered
                if numid is not None:
                    nid = numid.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val", "0")
                    list_tag = "ol" if int(nid) % 2 == 1 else "ul"

        inner = "".join(_docx_element_to_html(child, image_map) for child in element)

        if heading_level > 0:
            level = min(heading_level, 6)
            return f"<h{level}>{inner}</h{level}>"
        elif is_list_item:
            return f"<li>{inner}</li>"
        else:
            return f"<p>{inner}</p>"

    # ── Run (inline text) ────────────────────────────────────────────────
    elif tag == "r":
        rpr = element.find("w:rPr", nsmap)
        text_el = element.find("w:t", nsmap)
        drawing_el = element.find("w:drawing", nsmap)

        # Handle embedded images
        if drawing_el is not None:
            return _drawing_to_html(drawing_el, image_map, nsmap)

        if text_el is None or text_el.text is None:
            return ""

        text = text_el.text

        # Apply formatting
        if rpr is not None:
            if rpr.find("w:b", nsmap) is not None:
                text = f"<strong>{text}</strong>"
            if rpr.find("w:i", nsmap) is not None:
                text = f"<em>{text}</em>"
            if rpr.find("w:u", nsmap) is not None:
                text = f"<u>{text}</u>"
            strike = rpr.find("w:strike", nsmap)
            if strike is not None:
                text = f"<del>{text}</del>"
            # Hyperlink
            rlink = rpr.find("w:rStyle", nsmap)
            if rlink is not None:
                val = rlink.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val", "")
                if val == "Hyperlink":
                    pass  # Handled at hyperlink element level

        return text

    # ── Hyperlink ────────────────────────────────────────────────────────
    elif tag == "hyperlink":
        rid = element.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        inner = "".join(_docx_element_to_html(child, image_map) for child in element)
        # We don't have easy access to the rel target here, so just return inner text
        # The markdownify step will handle it if we wrap it properly
        return inner

    # ── Table ────────────────────────────────────────────────────────────
    elif tag == "tbl":
        rows_html = []
        for tr in element.findall("w:tr", nsmap):
            cells_html = []
            for tc in tr.findall("w:tc", nsmap):
                cell_inner = "".join(_docx_element_to_html(child, image_map) for child in tc)
                cells_html.append(f"<td>{cell_inner}</td>")
            rows_html.append(f"<tr>{''.join(cells_html)}</tr>")
        return f"<table>{''.join(rows_html)}</table>"

    # ── Default: recurse into children ───────────────────────────────────
    else:
        return "".join(_docx_element_to_html(child, image_map) for child in element)


def _drawing_to_html(drawing: ET.Element, image_map: dict[str, str], nsmap: dict) -> str:
    """Extract image from a w:drawing element and return an <img> tag with base64 src."""
    # Navigate: drawing → wp:inline → a:graphic → a:graphicData → pic:pic → pic:blipFill → a:blip
    for blip in drawing.iter():
        tag = blip.tag.split("}")[-1] if "}" in blip.tag else blip.tag
        if tag == "blip":
            rid = blip.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
            if rid and rid in image_map:
                return f'<img src="{image_map[rid]}" alt="image" />'
    return ""


def _docx_to_html(file_path: str) -> str:
    """
    Read a .docx file and convert its content to HTML.
    Images are embedded as base64 data URIs.
    """
    doc = DocxDocument(file_path)
    image_map = _extract_docx_images(doc)

    # Access the document body XML directly
    body = doc.element.body
    html_parts = [_docx_element_to_html(child, image_map) for child in body]

    html = "".join(html_parts)

    # Wrap list items in proper lists (post-processing)
    html = _wrap_list_items(html)

    return html


def _wrap_list_items(html: str) -> str:
    """Wrap consecutive <li> elements in <ul> or <ol> tags."""
    # Simple approach: wrap consecutive <li> in <ul>
    result = re.sub(
        r"(<li>.*?</li>)(?=\s*<li>|$)",
        r"\1",
        html,
        flags=re.DOTALL,
    )
    # Wrap groups of <li> in <ul>
    result = re.sub(
        r"((?:<li>.*?</li>\s*)+)",
        r"<ul>\1</ul>",
        result,
        flags=re.DOTALL,
    )
    return result


# ── .pdf → HTML ──────────────────────────────────────────────────────────────

def _pdf_to_html(file_path: str) -> str:
    """
    Extract text from a PDF and convert to simple HTML.
    Uses pdfminer.six with layout analysis for better structure.
    """
    laparams = LAParams(
        line_margin=0.5,
        word_margin=0.1,
        char_margin=2.0,
        detect_vertical=True,
    )

    text = pdf_extract_text(file_path, laparams=laparams)

    if not text or not text.strip():
        raise RuntimeError("PDF contains no extractable text (may be scanned/image-based)")

    # Convert extracted text to HTML paragraphs
    paragraphs = text.split("\n\n")
    html_parts = []
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        # Preserve line breaks within paragraphs
        para_html = para.replace("\n", "<br/>")
        html_parts.append(f"<p>{para_html}</p>")

    return "".join(html_parts)


# ── Public API ───────────────────────────────────────────────────────────────

def convert_file_to_markdown(file_content: bytes, filename: str) -> str:
    """
    Convert a document file to Markdown with base64-embedded images.

    Args:
        file_content: Raw bytes of the uploaded file
        filename: Original filename (used to determine file type)

    Returns:
        Markdown string with images embedded as base64

    Raises:
        ValueError: If file type is not supported
        RuntimeError: If conversion fails
    """
    ext = Path(filename).suffix.lower()

    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type: '{ext}'. "
            f"Supported types: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    tmp_dir = tempfile.mkdtemp(prefix="converter_")

    try:
        input_path = os.path.join(tmp_dir, filename)
        with open(input_path, "wb") as f:
            f.write(file_content)

        # ── .doc → .docx via LibreOffice ─────────────────────────────────
        if ext == ".doc":
            input_path = _convert_doc_to_docx(input_path, tmp_dir)

        # ── Convert to HTML ──────────────────────────────────────────────
        if ext in (".doc", ".docx"):
            html = _docx_to_html(input_path)
        else:  # .pdf
            html = _pdf_to_html(input_path)

        if not html or not html.strip():
            raise RuntimeError("Conversion produced empty HTML output")

        # ── HTML → Markdown via markdownify ──────────────────────────────
        # markdownify convert <img src="data:..."> thành ![alt](data:image/...;base64,...)
        # đúng chuẩn markdown. Frontend dùng marked để render, giữ nguyên data URIs.
        markdown_content = md(
            html,
            heading_style="ATX",
            bullets="-",
            strip=["span"],
        )

        if not markdown_content or not markdown_content.strip():
            raise RuntimeError("Conversion produced empty markdown output")

        # Clean up excessive blank lines
        markdown_content = re.sub(r"\n{3,}", "\n\n", markdown_content)

        return markdown_content.strip()

    except ValueError:
        raise
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(f"Failed to convert file: {str(e)}") from e
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def validate_file_size(size: int) -> None:
    """Raise ValueError if file exceeds max size."""
    if size > MAX_FILE_SIZE:
        raise ValueError(
            f"File too large: {size / (1024 * 1024):.1f}MB. "
            f"Maximum allowed: {MAX_FILE_SIZE / (1024 * 1024):.0f}MB"
        )


def generate_markdown_filename(original_name: str) -> str:
    """Generate a .md filename from the original filename."""
    return f"{Path(original_name).stem}.md"
