"""Mock Evernote client for testing without credentials."""

import uuid
from datetime import datetime
from typing import Optional

from .client_base import EvernoteClientBase
from .models import Notebook, Note, NoteCreate
from .enml import markdown_to_enml, enml_to_text


class MockEvernoteClient(EvernoteClientBase):
    """Mock client that stores data in memory for testing."""
    
    def __init__(self):
        """Initialize with sample data."""
        self._notebooks: dict[str, Notebook] = {}
        self._notes: dict[str, Note] = {}
        self._setup_sample_data()
    
    def _setup_sample_data(self):
        """Create sample notebooks and notes for testing."""
        # Create sample notebooks
        notebooks_data = [
            ("nb-001", "Personal", True),
            ("nb-002", "Work", False),
            ("nb-003", "Projects", False),
        ]
        
        for guid, name, is_default in notebooks_data:
            self._notebooks[guid] = Notebook(
                guid=guid,
                name=name,
                note_count=0,
                created=datetime.now(),
                updated=datetime.now(),
                default_notebook=is_default
            )
        
        # Create sample notes
        notes_data = [
            ("note-001", "Welcome to Evernote", "nb-001", "This is your first note!"),
            ("note-002", "Meeting Notes", "nb-002", "# Meeting\n\n- Item 1\n- Item 2"),
            ("note-003", "Project Ideas", "nb-003", "Some **bold** ideas here."),
        ]
        
        for guid, title, nb_guid, content in notes_data:
            self._notes[guid] = Note(
                guid=guid,
                title=title,
                notebook_guid=nb_guid,
                content=markdown_to_enml(content),
                created=datetime.now(),
                updated=datetime.now(),
                tags=[]
            )
            self._notebooks[nb_guid].note_count += 1
    
    def list_notebooks(self) -> list[Notebook]:
        """List all notebooks."""
        return list(self._notebooks.values())
    
    def list_notes(
        self,
        notebook_name: Optional[str] = None,
        max_notes: int = 50
    ) -> list[Note]:
        """List notes, optionally filtered by notebook."""
        notes = list(self._notes.values())
        
        if notebook_name:
            notebook = self.get_notebook_by_name(notebook_name)
            if notebook:
                notes = [n for n in notes if n.notebook_guid == notebook.guid]
            else:
                return []
        
        # Return notes without content for listing
        result = []
        for note in notes[:max_notes]:
            result.append(Note(
                guid=note.guid,
                title=note.title,
                notebook_guid=note.notebook_guid,
                content=None,  # Don't include content in listings
                created=note.created,
                updated=note.updated,
                tags=note.tags
            ))
        return result
    
    def get_note(self, note_guid: str, include_content: bool = True) -> Note:
        """Get a specific note by GUID."""
        if note_guid not in self._notes:
            raise ValueError(f"Note not found: {note_guid}")
        
        note = self._notes[note_guid]
        if not include_content:
            return Note(
                guid=note.guid,
                title=note.title,
                notebook_guid=note.notebook_guid,
                content=None,
                created=note.created,
                updated=note.updated,
                tags=note.tags
            )
        return note
    
    def create_note(self, note_data: NoteCreate) -> Note:
        """Create a new note."""
        # Find target notebook
        if note_data.notebook_name:
            notebook = self.get_notebook_by_name(note_data.notebook_name)
            if not notebook:
                raise ValueError(f"Notebook not found: {note_data.notebook_name}")
            notebook_guid = notebook.guid
        else:
            # Use default notebook
            default = next(
                (nb for nb in self._notebooks.values() if nb.default_notebook),
                None
            )
            if not default:
                default = list(self._notebooks.values())[0]
            notebook_guid = default.guid
        
        # Create the note
        guid = f"note-{uuid.uuid4().hex[:8]}"
        enml_content = markdown_to_enml(note_data.content)
        
        note = Note(
            guid=guid,
            title=note_data.title,
            notebook_guid=notebook_guid,
            content=enml_content,
            created=datetime.now(),
            updated=datetime.now(),
            tags=note_data.tags or []
        )
        
        self._notes[guid] = note
        self._notebooks[notebook_guid].note_count += 1
        
        return note
    
    def search_notes(self, query: str, max_notes: int = 20) -> list[Note]:
        """Search notes by query string (simple text match for mock)."""
        query_lower = query.lower()
        results = []
        
        for note in self._notes.values():
            # Simple search: check title and content
            if query_lower in note.title.lower():
                results.append(note)
            elif note.content and query_lower in enml_to_text(note.content).lower():
                results.append(note)
        
        return results[:max_notes]
