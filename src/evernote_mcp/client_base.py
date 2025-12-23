"""Base client interface for Evernote operations."""

from abc import ABC, abstractmethod
from typing import Optional

from .models import Notebook, Note, NoteCreate


class EvernoteClientBase(ABC):
    """Abstract base class for Evernote clients."""
    
    @abstractmethod
    def list_notebooks(self) -> list[Notebook]:
        """List all notebooks in the account.
        
        Returns:
            List of Notebook objects
        """
        pass
    
    @abstractmethod
    def list_notes(
        self,
        notebook_name: Optional[str] = None,
        max_notes: int = 50
    ) -> list[Note]:
        """List notes, optionally filtered by notebook.
        
        Args:
            notebook_name: Filter to specific notebook (None for all)
            max_notes: Maximum number of notes to return
            
        Returns:
            List of Note objects (without content)
        """
        pass
    
    @abstractmethod
    def get_note(self, note_guid: str, include_content: bool = True) -> Note:
        """Get a specific note by GUID.
        
        Args:
            note_guid: The unique identifier of the note
            include_content: Whether to fetch the note content
            
        Returns:
            Note object
            
        Raises:
            ValueError: If note not found
        """
        pass
    
    @abstractmethod
    def create_note(self, note_data: NoteCreate) -> Note:
        """Create a new note.
        
        Args:
            note_data: Note creation data
            
        Returns:
            Created Note object with GUID
            
        Raises:
            ValueError: If notebook not found or content invalid
        """
        pass
    
    @abstractmethod
    def search_notes(self, query: str, max_notes: int = 20) -> list[Note]:
        """Search notes by query string.
        
        Args:
            query: Search query (Evernote search grammar)
            max_notes: Maximum number of results
            
        Returns:
            List of matching Note objects
        """
        pass
    
    def get_notebook_by_name(self, name: str) -> Optional[Notebook]:
        """Find a notebook by name.
        
        Args:
            name: Notebook name (case-insensitive)
            
        Returns:
            Notebook if found, None otherwise
        """
        notebooks = self.list_notebooks()
        name_lower = name.lower()
        for nb in notebooks:
            if nb.name.lower() == name_lower:
                return nb
        return None
