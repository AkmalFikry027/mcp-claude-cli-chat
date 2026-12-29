from mcp.server.fastmcp import FastMCP

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

# TODO: Write a tool to read a doc
# TODO: Write a tool to edit a doc
# TODO: Write a resource to return all doc id's
# TODO: Write a resource to return the contents of a particular doc
# TODO: Write a prompt to rewrite a doc in markdown format
# TODO: Write a prompt to summarize a doc

from pydantic import Field
from mcp.server.fastmap.prompt import base


@mcp.tool(
    name="read_document",
    description="Read the contents of a document by and return it as a string",

)

def read_document(
    doc_id: str = Field(..., description="The ID of the document to read")):
    return docs.get(doc_id, "Document not found"
                    
):
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")

    return docs[doc_id]

@mcp.tool(
    name = "edit_document",
    descrioption = "Edit the contents of a document and return the updated content",
)
def edit_document(
    doc_id: str = Field(description="The ID of the document to edit"),
    old_str: str = Field(description="The text to be replaced in the document," \
    " the text replaced must match exactly, including case and punctuation and whitespace"),

    new_content: str = Field(description="The new content for the document")
):
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")

    if old_str not in docs[doc_id]:
        raise ValueError(f"Text '{old_str}' not found in document '{doc_id}'.")

    docs[doc_id] = docs[doc_id].replace(old_str, new_content)
    return docs[doc_id]


@mcp.resource("docs://documents", mime_type="application/json")
def list_documents():
    return list(docs.keys())


@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
def fetch_document(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    return docs[doc_id]

@mcp.prompt(
    name="format document",
    description="Rewrite a document in markdown format"
)
def format_document(
    doc_id: str = Field(..., description="The ID of the document to format")) -> list[base.Message]:

    prompt = f"""
You are a document formatting assistant. Your task is to rewrite the contents of the document with ID '{doc_id}' in markdown format. Please ensure that the formatting is clear and adheres to markdown conventions.

The id of the document to be formatted is '{doc_id}'. Please fetch the content of this document and rewrite it in markdown format.

Add in header, billet points, and any other formatting that would make the document more readable and structured. Ensure that the output is in valid markdown syntax.   
    """
    return [base.Message(role="system", content=prompt)]



@mcp.prompt(
    name="summarize document",
    description="Summarize the contents of a document"
)
def summarize_document(
    doc_id: str = Field(..., description="The ID of the document to summarize")) -> list[base.Message]:

    prompt = f"""
You are a document summarization assistant. Your task is to provide a concise summary of the contents of the document with ID '{doc_id}'.

The id of the document to be summarized is '{doc_id}'. Please fetch the content of this document and provide a concise summary.
    """
    return [base.Message(role="system", content=prompt)]

if __name__ == "__main__":
    mcp.run(transport="stdio")
