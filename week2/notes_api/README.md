# Notes API

A small REST API for notes, built with FastAPI and SQLite. It supports creating, listing, reading, updating and deleting notes, uploading a file, request logging, and CORS for a web page on another port.

## Features

- CRUD endpoints for notes, stored in SQLite (data survives a server restart)
- Input validation with Pydantic (invalid data returns 422)
- `POST /upload` saves a file with a safe unique name and returns its name and size
- Every request is logged with its status code and duration
- CORS with allowed origins set in `.env`
- Automated tests with pytest

## Requirements

- Python 3.11 or newer
- Git

## Setup

From the repository root:

```bash
cd week2/notes_api
python -m venv venv
source venv/Scripts/activate     # Windows (Git Bash). On Mac or Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Run the API

```bash
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs to try every endpoint in the browser. Stop the server with `Ctrl + C`.

The database file `notes.db` is created automatically on first start.

## Endpoints

| Method | URL | What it does | Success code |
|---|---|---|---|
| POST | `/notes` | Create a note | 201 |
| GET | `/notes` | List all notes | 200 |
| GET | `/notes/{id}` | Get one note | 200 |
| PUT | `/notes/{id}` | Replace a note | 200 |
| DELETE | `/notes/{id}` | Delete a note | 204 |
| POST | `/upload` | Upload a file (form field `file`) | 201 |
| GET | `/` | Health message | 200 |

Errors: invalid data returns 422, a missing note returns 404, and a file over the size limit returns 413.

### Example

```bash
curl -X POST http://127.0.0.1:8000/notes -H "Content-Type: application/json" -d '{"title": "Shopping list", "content": "milk, bread"}'
curl http://127.0.0.1:8000/notes
```

A note looks like this:

```json
{
  "id": 1,
  "title": "Shopping list",
  "content": "milk, bread",
  "created_at": "2026-12-12T09:30:00+00:00",
  "updated_at": "2026-12-12T09:30:00+00:00"
}
```

Rules: `title` is required (1 to 100 characters, spaces at the ends are trimmed), and `content` is optional (up to 5000 characters).

## Settings

Settings are read from a `.env` file (copy `.env.example` to create it). Restart the server after changing it.

| Setting | Default | Meaning |
|---|---|---|
| `UPLOAD_DIR` | `uploads` | Folder where uploaded files are saved |
| `MAX_UPLOAD_MB` | `5` | Largest allowed upload, in megabytes |
| `ALLOWED_ORIGINS` | `http://localhost:5500` | Web page origins allowed by CORS, comma separated |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |

Logs go to the console and to `app.log`.

## Run the tests

```bash
pytest -v
```

The tests use a temporary database and a temporary upload folder, so they never touch your real notes or files.

## CORS demo

To see CORS working, start the API, then serve the demo page on port 5500 from a second terminal:

```bash
cd cors_demo
python -m http.server 5500
```

Open http://127.0.0.1:5500 and click the buttons. A page on any port that is not listed in `ALLOWED_ORIGINS` will be blocked by the browser.

## Project structure

```
notes_api/
├── main.py            app setup, logging middleware, CORS, routers
├── config.py          settings read from .env
├── db.py              database connection and table creation
├── models.py          Pydantic models
├── logging_config.py  logging setup
├── routers/
│   ├── notes.py       the /notes endpoints
│   └── uploads.py     the /upload endpoint
├── tests/             pytest tests
├── cors_demo/         small web page used to test CORS
├── requirements.txt
└── .env.example
```


## Known limitations

- SQLite is meant for small projects, so it is not suited to many users writing at once.
- There is no login: anyone who can reach the API can read and change every note.
- Uploaded files are only checked for size, not for type.