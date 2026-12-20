import { useEffect, useState } from "react";
import { createNote, deleteNote, getNotes } from "./api";
import AddNote from "./components/AddNote";
import NoteList from "./components/NoteList";
import "./App.css";

function App() {
  const [notes, setNotes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const data = await getNotes();
        if (!cancelled) {
          setNotes(data);
          setError("");
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    load();

    return () => {
      cancelled = true;
    };
  }, [reloadKey]);

  function retry() {
    setLoading(true);
    setReloadKey((key) => key + 1);
  }

  async function handleAdd(title, content) {
    const created = await createNote(title, content);
    setNotes((current) => [...current, created]);
    setError("");
  }

  async function handleDelete(id) {
    try {
      await deleteNote(id);
      setNotes((current) => current.filter((note) => note.id !== id));
      setError("");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>My Notes</h1>
        <span className="badge">React</span>
      </header>

      <main className="container">
        <AddNote onAdd={handleAdd} />

        <section>
          <h2>Your notes</h2>

          {loading && <p className="hint">Loading notes...</p>}

          {error && (
            <div className="banner error" role="alert">
              <span>{error}</span>
              <button type="button" onClick={retry}>
                Try again
              </button>
            </div>
          )}

          {!loading && (notes.length > 0 || !error) && (
            <NoteList notes={notes} onDelete={handleDelete} />
          )}
        </section>
      </main>
    </div>
  );
}

export default App;