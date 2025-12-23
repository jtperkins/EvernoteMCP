"""MCP Server for Evernote integration."""

import os
from typing import Optional

from mcp.server.fastmcp import FastMCP

from .client_base import EvernoteClientBase
from .client_mock import MockEvernoteClient
from .models import NoteCreate
from .enml import enml_to_text


# Initialize FastMCP server
mcp = FastMCP("evernote")

# Global client instance (initialized lazily)
_client: Optional[EvernoteClientBase] = None


def get_client() -> EvernoteClientBase:
    """Get or create the Evernote client based on configuration."""
    global _client
    
    if _client is not None:
        return _client
    
    use_mock = os.environ.get("EVERNOTE_USE_MOCK", "false").lower() == "true"
    
    if use_mock:
        _client = MockEvernoteClient()
    else:
        from .client_evernote import EvernoteClient
        sandbox = os.environ.get("EVERNOTE_ENVIRONMENT", "sandbox").lower() == "sandbox"
        _client = EvernoteClient(sandbox=sandbox)
    
    return _client


@mcp.tool()
def list_notebooks() -> list[dict]:
    """List all notebooks in your Evernote account.
    
    Returns a list of notebooks with their name, GUID, and note count.
    """
    client = get_client()
    notebooks = client.list_notebooks()
    
    return [
        {
            "name": nb.name,
            "guid": nb.guid,
            "note_count": nb.note_count,
            "is_default": nb.default_notebook
        }
        for nb in notebooks
    ]


@mcp.tool()
def list_notes(notebook_name: Optional[str] = None, max_notes: int = 50) -> list[dict]:
    """List notes in your Evernote account.
    
    Args:
        notebook_name: Filter to a specific notebook by name. If not provided, lists notes from all notebooks.
        max_notes: Maximum number of notes to return (default 50).
    
    Returns a list of notes with their title, GUID, and dates.
    """
    client = get_client()
    notes = client.list_notes(notebook_name=notebook_name, max_notes=max_notes)
    
    return [
        {
            "title": note.title,
            "guid": note.guid,
            "notebook_guid": note.notebook_guid,
            "created": note.created.isoformat() if note.created else None,
            "updated": note.updated.isoformat() if note.updated else None
        }
        for note in notes
    ]


@mcp.tool()
def get_note(note_guid: str) -> dict:
    """Get a specific note by its GUID.
    
    Args:
        note_guid: The unique identifier of the note.
    
    Returns the note with its title, content (as plain text), and metadata.
    """
    client = get_client()
    
    try:
        note = client.get_note(note_guid, include_content=True)
    except ValueError as e:
        return {"error": str(e)}
    
    # Convert ENML content to plain text for readability
    plain_content = None
    if note.content:
        plain_content = enml_to_text(note.content)
    
    return {
        "title": note.title,
        "guid": note.guid,
        "notebook_guid": note.notebook_guid,
        "content": plain_content,
        "created": note.created.isoformat() if note.created else None,
        "updated": note.updated.isoformat() if note.updated else None,
        "tags": note.tags
    }


@mcp.tool()
def create_note(
    title: str,
    content: str,
    notebook_name: Optional[str] = None,
    tags: Optional[list[str]] = None
) -> dict:
    """Create a new note in Evernote.
    
    Args:
        title: The title of the note.
        content: The note content. Can be plain text or Markdown - it will be converted to Evernote's format.
        notebook_name: The name of the notebook to create the note in. Uses default notebook if not specified.
        tags: Optional list of tag names to apply to the note.
    
    Returns the created note's details including its GUID.
    """
    client = get_client()
    
    note_data = NoteCreate(
        title=title,
        content=content,
        notebook_name=notebook_name,
        tags=tags
    )
    
    try:
        note = client.create_note(note_data)
    except ValueError as e:
        return {"error": str(e)}
    
    return {
        "success": True,
        "guid": note.guid,
        "title": note.title,
        "notebook_guid": note.notebook_guid,
        "message": f"Note '{title}' created successfully"
    }


@mcp.tool()
def search_notes(query: str, max_notes: int = 20) -> list[dict]:
    """Search for notes matching a query.
    
    Args:
        query: Search query string. For the real Evernote API, this supports Evernote search grammar.
        max_notes: Maximum number of results to return (default 20).
    
    Returns a list of matching notes with their title, GUID, and dates.
    """
    client = get_client()
    notes = client.search_notes(query=query, max_notes=max_notes)
    
    return [
        {
            "title": note.title,
            "guid": note.guid,
            "notebook_guid": note.notebook_guid,
            "created": note.created.isoformat() if note.created else None,
            "updated": note.updated.isoformat() if note.updated else None
        }
        for note in notes
    ]


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
