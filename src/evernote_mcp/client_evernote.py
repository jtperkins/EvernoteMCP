"""Real Evernote client using the official SDK."""

import os
from datetime import datetime
from typing import Optional

from .client_base import EvernoteClientBase
from .models import Notebook, Note, NoteCreate
from .enml import markdown_to_enml


class EvernoteClient(EvernoteClientBase):
    """Client for the Evernote Cloud API using OAuth."""
    
    def __init__(
        self,
        access_token: Optional[str] = None,
        sandbox: bool = False
    ):
        """Initialize the Evernote client.
        
        Args:
            access_token: OAuth access token. If None, reads from EVERNOTE_ACCESS_TOKEN env var.
            sandbox: If True, use sandbox environment instead of production.
        """
        self.access_token = access_token or os.environ.get("EVERNOTE_ACCESS_TOKEN")
        self.sandbox = sandbox
        
        if not self.access_token:
            raise ValueError(
                "Evernote access token required. Set EVERNOTE_ACCESS_TOKEN environment variable "
                "or pass access_token parameter."
            )
        
        self._client = None
        self._note_store = None
        self._user_store = None
    
    def _get_client(self):
        """Lazy initialization of Evernote client."""
        if self._client is None:
            try:
                from evernote.api.client import EvernoteClient as SDKClient
            except ImportError:
                raise ImportError(
                    "evernote3 package not installed. Install with: pip install evernote3"
                )
            
            self._client = SDKClient(
                token=self.access_token,
                sandbox=self.sandbox
            )
        return self._client
    
    def _get_note_store(self):
        """Get the NoteStore for API operations."""
        if self._note_store is None:
            client = self._get_client()
            self._note_store = client.get_note_store()
        return self._note_store
    
    def _timestamp_to_datetime(self, ts: Optional[int]) -> Optional[datetime]:
        """Convert Evernote timestamp (ms since epoch) to datetime."""
        if ts is None:
            return None
        return datetime.fromtimestamp(ts / 1000)
    
    def list_notebooks(self) -> list[Notebook]:
        """List all notebooks in the account."""
        note_store = self._get_note_store()
        sdk_notebooks = note_store.listNotebooks()
        
        notebooks = []
        for nb in sdk_notebooks:
            # Get note count via search
            from evernote.edam.notestore.ttypes import NoteFilter, NotesMetadataResultSpec
            
            note_filter = NoteFilter(notebookGuid=nb.guid)
            result_spec = NotesMetadataResultSpec(includeTitle=False)
            
            try:
                metadata = note_store.findNotesMetadata(note_filter, 0, 1, result_spec)
                note_count = metadata.totalNotes
            except Exception:
                note_count = 0
            
            notebooks.append(Notebook(
                guid=nb.guid,
                name=nb.name,
                note_count=note_count,
                created=self._timestamp_to_datetime(nb.serviceCreated),
                updated=self._timestamp_to_datetime(nb.serviceUpdated),
                default_notebook=nb.defaultNotebook or False
            ))
        
        return notebooks
    
    def list_notes(
        self,
        notebook_name: Optional[str] = None,
        max_notes: int = 50
    ) -> list[Note]:
        """List notes, optionally filtered by notebook."""
        from evernote.edam.notestore.ttypes import NoteFilter, NotesMetadataResultSpec
        
        note_store = self._get_note_store()
        
        note_filter = NoteFilter()
        if notebook_name:
            notebook = self.get_notebook_by_name(notebook_name)
            if not notebook:
                return []
            note_filter.notebookGuid = notebook.guid
        
        result_spec = NotesMetadataResultSpec(
            includeTitle=True,
            includeCreated=True,
            includeUpdated=True,
            includeTagGuids=True
        )
        
        metadata = note_store.findNotesMetadata(note_filter, 0, max_notes, result_spec)
        
        notes = []
        for nm in metadata.notes:
            notes.append(Note(
                guid=nm.guid,
                title=nm.title,
                notebook_guid=nm.notebookGuid,
                content=None,
                created=self._timestamp_to_datetime(nm.created),
                updated=self._timestamp_to_datetime(nm.updated),
                tags=[]  # Would need to resolve tag GUIDs to names
            ))
        
        return notes
    
    def get_note(self, note_guid: str, include_content: bool = True) -> Note:
        """Get a specific note by GUID."""
        note_store = self._get_note_store()
        
        try:
            sdk_note = note_store.getNote(
                note_guid,
                include_content,  # withContent
                False,  # withResourcesData
                False,  # withResourcesRecognition
                False   # withResourcesAlternateData
            )
        except Exception as e:
            raise ValueError(f"Note not found: {note_guid}") from e
        
        return Note(
            guid=sdk_note.guid,
            title=sdk_note.title,
            notebook_guid=sdk_note.notebookGuid,
            content=sdk_note.content if include_content else None,
            created=self._timestamp_to_datetime(sdk_note.created),
            updated=self._timestamp_to_datetime(sdk_note.updated),
            tags=[]  # Would need tag resolution
        )
    
    def create_note(self, note_data: NoteCreate) -> Note:
        """Create a new note."""
        from evernote.edam.type.ttypes import Note as SDKNote
        
        note_store = self._get_note_store()
        
        # Find target notebook
        if note_data.notebook_name:
            notebook = self.get_notebook_by_name(note_data.notebook_name)
            if not notebook:
                raise ValueError(f"Notebook not found: {note_data.notebook_name}")
            notebook_guid = notebook.guid
        else:
            notebook_guid = None  # Use default
        
        # Convert content to ENML
        enml_content = markdown_to_enml(note_data.content)
        
        # Create the note
        sdk_note = SDKNote()
        sdk_note.title = note_data.title
        sdk_note.content = enml_content
        if notebook_guid:
            sdk_note.notebookGuid = notebook_guid
        
        # TODO: Handle tags if provided
        
        created_note = note_store.createNote(sdk_note)
        
        return Note(
            guid=created_note.guid,
            title=created_note.title,
            notebook_guid=created_note.notebookGuid,
            content=created_note.content,
            created=self._timestamp_to_datetime(created_note.created),
            updated=self._timestamp_to_datetime(created_note.updated),
            tags=[]
        )
    
    def search_notes(self, query: str, max_notes: int = 20) -> list[Note]:
        """Search notes using Evernote search grammar."""
        from evernote.edam.notestore.ttypes import NoteFilter, NotesMetadataResultSpec
        
        note_store = self._get_note_store()
        
        note_filter = NoteFilter(words=query)
        result_spec = NotesMetadataResultSpec(
            includeTitle=True,
            includeCreated=True,
            includeUpdated=True
        )
        
        metadata = note_store.findNotesMetadata(note_filter, 0, max_notes, result_spec)
        
        notes = []
        for nm in metadata.notes:
            notes.append(Note(
                guid=nm.guid,
                title=nm.title,
                notebook_guid=nm.notebookGuid,
                content=None,
                created=self._timestamp_to_datetime(nm.created),
                updated=self._timestamp_to_datetime(nm.updated),
                tags=[]
            ))
        
        return notes
