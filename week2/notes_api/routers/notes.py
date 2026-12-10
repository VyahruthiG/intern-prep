import sqlite3
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException

from db import get_db
from models import Note, NoteCreate

router = APIRouter(prefix="/notes", tags=["notes"])


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_note_or_404(db, note_id):
    row = db.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Note {note_id} not found")
    return row


@router.post("", response_model=Note, status_code=201)
def create_note(data: NoteCreate, db: sqlite3.Connection = Depends(get_db)):
    timestamp = now()
    cursor = db.execute(
        "INSERT INTO notes (title, content, created_at, updated_at) VALUES (?, ?, ?, ?)",
        (data.title, data.content, timestamp, timestamp),
    )
    db.commit()
    return dict(get_note_or_404(db, cursor.lastrowid))


@router.get("", response_model=list[Note])
def list_notes(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute("SELECT * FROM notes ORDER BY id").fetchall()
    return [dict(row) for row in rows]


@router.get("/{note_id}", response_model=Note)
def get_note(note_id: int, db: sqlite3.Connection = Depends(get_db)):
    return dict(get_note_or_404(db, note_id))


@router.put("/{note_id}", response_model=Note)
def update_note(note_id: int, data: NoteCreate, db: sqlite3.Connection = Depends(get_db)):
    get_note_or_404(db, note_id)
    db.execute(
        "UPDATE notes SET title = ?, content = ?, updated_at = ? WHERE id = ?",
        (data.title, data.content, now(), note_id),
    )
    db.commit()
    return dict(get_note_or_404(db, note_id))


@router.delete("/{note_id}", status_code=204)
def delete_note(note_id: int, db: sqlite3.Connection = Depends(get_db)):
    get_note_or_404(db, note_id)
    db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    db.commit()