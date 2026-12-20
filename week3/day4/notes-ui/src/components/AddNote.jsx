import { useState } from "react";

function AddNote({ onAdd }) {
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();

    const cleanTitle = title.trim();
    if (cleanTitle === "") {
      setError("Please type a title.");
      return;
    }

    setSaving(true);
    setError("");
    try {
      await onAdd(cleanTitle, content.trim());
      setTitle("");
      setContent("");
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <section className="card">
      <h2>Add a note</h2>
      <form onSubmit={handleSubmit}>
        <label htmlFor="title">Title</label>
        <input
          id="title"
          type="text"
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          maxLength={100}
          placeholder="Note title"
          autoComplete="off"
        />

        <label htmlFor="content">Note</label>
        <textarea
          id="content"
          rows={4}
          value={content}
          onChange={(event) => setContent(event.target.value)}
          maxLength={5000}
          placeholder="Write your note here"
        />

        {error && (
          <p className="form-error" role="alert">
            {error}
          </p>
        )}

        <button type="submit" disabled={saving}>
          {saving ? "Saving..." : "Add"}
        </button>
      </form>
    </section>
  );
}

export default AddNote;