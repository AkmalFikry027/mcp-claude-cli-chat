"""MCP server that exposes sample project documents."""

import json
from pathlib import Path

from docx import Document as DocxDocument
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base
from pydantic import Field
from pypdf import PdfReader

PROJECT_ROOT = Path(__file__).resolve().parent
DOCUMENTS_DIR = PROJECT_ROOT / "documents"
SUPPORTED_EXTENSIONS = {".md", ".txt", ".pdf", ".docx"}

DEFAULT_DOCS = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}


def _read_document_file(path: Path) -> str:
    """Extract text from a supported Markdown, text, PDF, or DOCX file."""
    if path.suffix.lower() in {".md", ".txt"}:
        return path.read_text(encoding="utf-8")

    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if path.suffix.lower() == ".docx":
        document = DocxDocument(str(path))
        return "\n".join(paragraph.text for paragraph in document.paragraphs)

    raise ValueError(f"Unsupported document type: {path.suffix}")


def load_documents() -> dict[str, str]:
    """Load files from documents/ and retain samples when no files are present."""
    DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
    loaded_documents = dict(DEFAULT_DOCS)

    for path in sorted(DOCUMENTS_DIR.iterdir()):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        try:
            loaded_documents[path.name] = _read_document_file(path)
        except Exception as exc:
            raise RuntimeError(f"Could not load document '{path.name}': {exc}") from exc

    return loaded_documents


mcp = FastMCP("DocumentMCP", log_level="ERROR")
docs = load_documents()

@mcp.tool(
    name="read_document",
    description="Read the contents of a document by its ID.",
)
def read_document(
    doc_id: str = Field(..., description="The ID of the document to read."),
) -> str:
    """Return a document's contents or raise an error for an unknown ID."""
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")

    return docs[doc_id]

@mcp.tool(
    name="edit_document",
    description="Replace an exact piece of text in a document.",
)
def edit_document(
    doc_id: str = Field(..., description="The ID of the document to edit."),
    old_text: str = Field(
        ...,
        description="The exact text to replace, including case and whitespace.",
    ),
    new_text: str = Field(..., description="The replacement text."),
) -> str:
    """Edit a document in memory and return its updated contents."""
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")

    if old_text not in docs[doc_id]:
        raise ValueError(f"Text was not found in document '{doc_id}'.")

    docs[doc_id] = docs[doc_id].replace(old_text, new_text)
    return docs[doc_id]


@mcp.resource("docs://documents", mime_type="application/json")
def list_documents() -> str:
    """Return the available document IDs as JSON."""
    return json.dumps(list(docs.keys()))


@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
def fetch_document(doc_id: str) -> str:
    """Return the contents of one document resource."""
    return read_document(doc_id)

@mcp.prompt(
    name="format",
    description="Rewrite a document in Markdown format.",
)
def format_document(
    doc_id: str = Field(..., description="The ID of the document to format")) -> list[base.Message]:

    prompt = f"""
You are a document formatting assistant. Your task is to rewrite the contents of the document with ID '{doc_id}' in markdown format. Please ensure that the formatting is clear and adheres to markdown conventions.

The id of the document to be formatted is '{doc_id}'. Please fetch the content of this document and rewrite it in markdown format.

Add in header, billet points, and any other formatting that would make the document more readable and structured. Ensure that the output is in valid markdown syntax.   
    """
    return [base.Message(role="user", content=prompt)]



@mcp.prompt(
    name="summarize",
    description="Summarize the contents of a document.",
)
def summarize_document(
    doc_id: str = Field(..., description="The ID of the document to summarize")) -> list[base.Message]:

    prompt = f"""
You are a document summarization assistant. Your task is to provide a concise summary of the contents of the document with ID '{doc_id}'.

The id of the document to be summarized is '{doc_id}'. Please fetch the content of this document and provide a concise summary.
    """
    return [base.Message(role="user", content=prompt)]

if __name__ == "__main__":
    mcp.run(transport="stdio")
