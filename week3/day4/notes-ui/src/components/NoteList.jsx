function NoteList({ notes, onDelete }) {
  if (notes.length === 0) {
    return <p className="hint">No notes yet. Add one above.</p>;
  }

  return (
    <ul className="note-list">
      {notes.map((note) => (
        <li className="note" key={note.id}>
          <h3>{note.title}</h3>
          {note.content && <p>{note.content}</p>}
          <time dateTime={note.created_at}>
            {new Date(note.created_at).toLocaleString()}
          </time>
          <button
            type="button"
            className="danger"
            onClick={() => {
              if (window.confirm("Delete this note?")) {
                onDelete(note.id);
              }
            }}
          >
            Delete
          </button>
        </li>
      ))}
    </ul>
  );
}

export default NoteList;