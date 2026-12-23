import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from agent.tools.tool import Tool

NOTES_FILE = Path(__file__).resolve().parent.parent.parent / "notes.json"


class NotesArgs(BaseModel):
    action: Literal["add", "list", "delete"] = Field(
        description="Action to perform: 'add' a note, 'list' all notes, or 'delete' a note by its 1-based index."
    )
    text: str | None = Field(
        default=None,
        description="The note text to save (required when action is 'add').",
    )
    index: int | None = Field(
        default=None,
        ge=1,
        description="The 1-based index of the note to delete (required when action is 'delete').",
    )


def _load_notes() -> list[str]:
    if not NOTES_FILE.exists():
        return []
    return json.loads(NOTES_FILE.read_text(encoding="utf-8"))


def _save_notes(notes: list[str]) -> None:
    NOTES_FILE.write_text(json.dumps(notes, indent=2), encoding="utf-8")


def manage_notes(args: NotesArgs) -> str:
    notes = _load_notes()

    if args.action == "list":
        if not notes:
            return "You have no saved notes."
        return "\n".join(f"{i}. {note}" for i, note in enumerate(notes, start=1))

    if args.action == "add":
        if not args.text:
            return "Please provide note text to add."
        notes.append(args.text.strip())
        _save_notes(notes)
        return f"Saved note #{len(notes)}: {args.text.strip()}"

    if args.action == "delete":
        if args.index is None or args.index > len(notes):
            return f"Invalid note index. You currently have {len(notes)} note(s)."
        removed = notes.pop(args.index - 1)
        _save_notes(notes)
        return f"Deleted note #{args.index}: {removed}"

    return f"Unknown action: {args.action}"


notes_tool = Tool(
    name="manage_notes",
    description="Save, list, or delete personal notes and to-do items stored locally.",
    args=NotesArgs,
    execute=manage_notes,
)
