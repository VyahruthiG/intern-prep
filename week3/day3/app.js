const API_URL = "http://127.0.0.1:8000";

const form = document.querySelector("#note-form");
const titleInput = document.querySelector("#title");
const contentInput = document.querySelector("#content");
const addButton = document.querySelector("#add-button");
const noteList = document.querySelector("#note-list");
const loadingMessage = document.querySelector("#loading");
const emptyMessage = document.querySelector("#empty");
const errorBanner = document.querySelector("#error-banner");
const apiStatus = document.querySelector("#api-status");

function showError(message) {
  errorBanner.textContent = message;
  errorBanner.hidden = false;
}

function clearError() {
  errorBanner.textContent = "";
  errorBanner.hidden = true;
}

function setStatus(online) {
  if (online) {
    apiStatus.textContent = "Server connected";
    apiStatus.className = "api-status ok";
  } else {
    apiStatus.textContent = "Server offline";
    apiStatus.className = "api-status offline";
  }
}

function formatDetail(detail) {
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail
      .map((item) => item.loc[item.loc.length - 1] + ": " + item.msg)
      .join("; ");
  }
  return "";
}

async function request(path, options) {
  let response;
  try {
    response = await fetch(API_URL + path, options);
  } catch (error) {
    throw new Error(
      "Cannot reach the server at " + API_URL + ". Is it running, and is this page allowed by CORS?"
    );
  }

  if (!response.ok) {
    let detail = "";
    try {
      const body = await response.json();
      detail = formatDetail(body.detail);
    } catch (parseError) {
      detail = "";
    }
    throw new Error("Server error " + response.status + (detail ? ": " + detail : ""));
  }

  if (response.status === 204) {
    return null;
  }
  return response.json();
}

function renderNotes(notes) {
  noteList.textContent = "";
  emptyMessage.hidden = notes.length > 0;

  for (const note of notes) {
    const item = document.createElement("li");
    item.className = "note";

    const heading = document.createElement("h3");
    heading.textContent = note.title;
    item.append(heading);

    if (note.content) {
      const text = document.createElement("p");
      text.textContent = note.content;
      item.append(text);
    }

    const created = document.createElement("time");
    created.dateTime = note.created_at;
    created.textContent = new Date(note.created_at).toLocaleString();
    item.append(created);

    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.className = "danger";
    deleteButton.textContent = "Delete";
    deleteButton.addEventListener("click", function () {
      deleteNote(note.id);
    });
    item.append(deleteButton);

    noteList.append(item);
  }
}

async function loadNotes() {
  loadingMessage.hidden = false;
  try {
    const notes = await request("/notes");
    clearError();
    setStatus(true);
    renderNotes(notes);
  } catch (error) {
    noteList.textContent = "";
    emptyMessage.hidden = true;
    setStatus(false);
    showError(error.message);
  } finally {
    loadingMessage.hidden = true;
  }
}

async function deleteNote(id) {
  if (!confirm("Delete this note?")) {
    return;
  }
  try {
    await request("/notes/" + id, { method: "DELETE" });
    clearError();
    await loadNotes();
  } catch (error) {
    showError(error.message);
  }
}

form.addEventListener("submit", async function (event) {
  event.preventDefault();

  const title = titleInput.value.trim();
  const content = contentInput.value.trim();
  if (title === "") {
    showError("Please type a title.");
    return;
  }

  addButton.disabled = true;
  try {
    await request("/notes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: title, content: content }),
    });
    form.reset();
    clearError();
    await loadNotes();
  } catch (error) {
    showError(error.message);
  } finally {
    addButton.disabled = false;
  }
});

loadNotes();