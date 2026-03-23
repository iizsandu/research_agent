import io
import requests
from typing import List, Dict
from research_agent.models import Paper
from research_agent import config


def fetch_and_chunk(paper: Paper) -> Dict:
    """Download PDF and split into text chunks."""
    text = _download_and_parse(paper.url)
    if not text:
        # Fall back to abstract
        text = paper.abstract

    chunks = _chunk_text(text, config.CHUNK_SIZE)
    return {"paper_id": paper.paper_id, "chunks": chunks}


def _download_and_parse(url: str) -> str:
    if not url or not url.startswith("http"):
        return ""
    try:
        resp = requests.get(url, timeout=20, headers={"User-Agent": "ResearchAgent/2.0"})
        if "pdf" not in resp.headers.get("Content-Type", ""):
            return ""
        return _parse_with_pymupdf(resp.content) or _parse_with_pdfplumber(resp.content)
    except Exception as e:
        print(f"[PDFProcessor] Download failed for {url}: {e}")
        return ""


def _parse_with_pymupdf(content: bytes) -> str:
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(stream=content, filetype="pdf")
        return "\n".join(page.get_text() for page in doc)
    except Exception as e:
        print(f"[PDFProcessor] PyMuPDF failed: {e}")
        return ""


def _parse_with_pdfplumber(content: bytes) -> str:
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            return "\n".join(p.extract_text() or "" for p in pdf.pages)
    except Exception as e:
        print(f"[PDFProcessor] pdfplumber failed: {e}")
        return ""


def _chunk_text(text: str, chunk_size: int) -> List[str]:
    words = text.split()
    return [
        " ".join(words[i:i + chunk_size])
        for i in range(0, len(words), chunk_size)
    ]
