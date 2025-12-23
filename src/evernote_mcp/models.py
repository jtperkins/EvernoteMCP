"""Data models for Evernote MCP server."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Notebook:
    """Represents an Evernote notebook."""
    guid: str
    name: str
    note_count: int = 0
    created: Optional[datetime] = None
    updated: Optional[datetime] = None
    default_notebook: bool = False


@dataclass
class Note:
    """Represents an Evernote note."""
    guid: str
    title: str
    notebook_guid: str
    content: Optional[str] = None
    created: Optional[datetime] = None
    updated: Optional[datetime] = None
    tags: list[str] = field(default_factory=list)


@dataclass
class NoteCreate:
    """Data for creating a new note."""
    title: str
    content: str
    notebook_name: Optional[str] = None
    tags: Optional[list[str]] = None
