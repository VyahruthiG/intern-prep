# Week 3: Frontend and Docker

A web UI for the Notes API from Week 2, built first in plain HTML and JavaScript and then in React, with the whole app running in Docker.

## What is in this folder

| Folder | What I built |
|---|---|
| day1 | A static notes page and a chat-style layout (HTML and CSS) |
| day2 | A counter and a to-do list in plain JavaScript |
| day3 | A page connected to the Notes API with fetch (list, add, delete, error messages) |
| day4 | The notes UI rebuilt in React with Vite (`notes-ui`) |
| day5 | Notes about Docker commands, and a Dockerfile for the API (in `week2/notes_api`) |
| day6 | `docker-compose.yml` that runs the frontend and backend together |

## Run the whole app with Docker

Requirements: Docker Desktop (running).

```bash
cd week3/day6
docker compose up --build -d
```

Then open:

- The app: http://localhost:8080
- The API documentation: http://localhost:8000/docs

Useful commands (run them in `week3/day6`):

```bash
docker compose ps              # see the services and their health
docker compose logs -f backend # follow the API log
docker compose down            # stop and remove the containers, KEEP the notes
docker compose up -d           # start again, the notes are still there
docker compose down -v         # stop and also DELETE the notes (clean start)
```

## How it works

- **backend** is the FastAPI Notes API from `week2/notes_api`, built from its Dockerfile. It stores its SQLite database and uploads in `/data`, which is a named volume (`notes_data`), so they survive `docker compose down`.
- **frontend** is the React app in `day4/notes-ui`. A multi-stage Dockerfile builds it with Node and serves the files with nginx.
- The frontend starts only after the backend passes its health check.
- The browser calls the API directly at `http://localhost:8000`. That address is built into the frontend at build time (`VITE_API_URL`), so changing it needs `docker compose up --build`.
- CORS allows the frontend's address through the backend's `ALLOWED_ORIGINS` setting.

## Run without Docker (development)

```bash
# terminal 1: the API
cd week2/notes_api
source venv/Scripts/activate        # Windows (Git Bash)
uvicorn main:app --reload

# terminal 2: the React app
cd week3/day4/notes-ui
npm install
npm run dev
```

Open http://localhost:5173. The API's `ALLOWED_ORIGINS` setting (in `week2/notes_api/.env`) must include `http://localhost:5173`.



## Known limitations

- There is no login, so anyone who can reach the app can read and change every note.
- SQLite in a single container is fine for learning, but not for many users writing at once.
- The API address is fixed at build time, so each environment needs its own build.