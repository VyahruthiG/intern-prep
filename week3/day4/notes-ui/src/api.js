const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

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
  } catch {
    throw new Error(
      `Cannot reach the server at ${API_URL}. Is it running, and is this page allowed by CORS?`
    );
  }

  if (!response.ok) {
    let detail = "";
    try {
      const body = await response.json();
      detail = formatDetail(body.detail);
    } catch {
      detail = "";
    }
    throw new Error(`Server error ${response.status}${detail ? ": " + detail : ""}`);
  }

  if (response.status === 204) {
    return null;
  }
  return response.json();
}

export function getNotes() {
  return request("/notes");
}

export function createNote(title, content) {
  return request("/notes", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, content }),
  });
}

export function deleteNote(id) {
  return request(`/notes/${id}`, { method: "DELETE" });
}