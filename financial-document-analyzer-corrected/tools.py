from __future__ import annotations
import os
from typing import Optional
from dotenv import load_dotenv
load_dotenv()
from PyPDF2 import PdfReader
try:
    from crewai import tool
except Exception:
    # Fallback noop decorator when crewai is not installed.
    def tool(name: str):
        def decorator(f):
            # annotate function with tool name for debugging
            try:
                f._tool_name = name
            except Exception:
                pass
            return f
        return decorator

try:
    from crewai_tools import SerperDevTool  # optional
except Exception:
    SerperDevTool = None  # type: ignore

def _read_pdf_text(path: str) -> str:
    if not os.path.isfile(path):
        raise FileNotFoundError(f"PDF not found at path: {path}")
    reader = PdfReader(path)
    parts = []
    for page in reader.pages:
        try:
            parts.append(page.extract_text() or "")
        except Exception:
            parts.append("")
    return " ".join("\n".join(parts).split())

@tool("Read Financial PDF")
def read_financial_pdf(path: str) -> str:
    """Read and return plain text content from a PDF file at `path`."""
    return _read_pdf_text(path)

def build_search_tool() -> Optional[object]:
    api_key = os.getenv("SERPER_API_KEY")
    if api_key and SerperDevTool is not None:
        try:
            return SerperDevTool()
        except Exception:
            return None
    return None
