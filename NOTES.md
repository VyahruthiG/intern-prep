## daily notes
## Week 1, Day 1
- Did: set up Python, VS Code, Git; created repo; built temperature converter and calculator.
- Confused me: Git staging vs committing
- Want to ask: nothing yet
## Week 1, Day 2
- Did: built a number guessing game, a prime checker function and a largest/smallest finder.
- Confused me: (write something real, e.g. where return True goes in the prime function)
- Want to ask: (write a real question, or "nothing yet")
## Week 1, Day 3
- Did: built a contacts book that saves to a JSON file (add, search, delete, list) and a word-frequency counter for a text file. Learning topics (strings, list comprehensions, CSV) are still to be covered on Day 4.
- Confused me: how VS Code created a nested week1/day3 folder when I typed the full path as the file name.
- Want to ask: when should data be stored in JSON versus a CSV file or a database?
## Week 1, Day 4
- Did: turned the contacts book into a ContactBook class, added try/except for a missing or damaged JSON file and for bad input, set up a virtual environment with requirements.txt, and used a .env file (with .env.example committed) through python-dotenv.
- Confused me: why the class raises ValueError while the menu code prints the message instead of the class printing it.
- Want to ask: When a project grows, should every project always get its own virtual environment?
## Week 1, Day 5
- Did: created the feature/search branch, added search-by-phone to ContactBook, opened and merged a pull request, then created a merge conflict on purpose between two branches and resolved it. Learning topics (merge theory, README writing) still to cover.
- Confused me: what HEAD and the <<<<<<< ======= >>>>>>> markers mean in a conflict, and why branch-a merged cleanly but branch-b conflicted.
- Want to ask: in a real team, who normally merges a pull request, and when would you use squash merge instead of a normal merge?
## Week 1, Day 6
- Did: called the Open-Meteo weather API with requests and printed the result neatly, then created a free Groq account, stored the key in .env, and wrote a script that sends one question to an LLM and prints the answer.
- Confused me: how my .env.example ended up with a fake value that looked like a real key, and why the model name stopped working for many tutorials (Groq retired older models in August 2026).
- Want to ask: how do production apps keep API keys safe when many developers share a project?

## Week 1 summary
- What I can now do: write small Python programs with functions, loops, dictionaries, classes and files; use Git with branches, pull requests and merge conflicts; use a virtual environment and .env; call an API with requests; send a question to an LLM from code.
- What is still unclear: classes and self, list comprehensions and CSV files, and how teams keep API keys safe when many people share a project.



## Week 2, Day 1
- Did: installed FastAPI and uvicorn in a new virtual environment, built /hello, /add and /greet/{name}, and tried each one in the browser, in /docs and with curl. Worked on a branch and merged it with a pull request.
- Confused me: the difference between a path parameter and a query parameter, and how FastAPI produces the 422 error without me writing any checking code.
- Want to ask: why does uvicorn need to run separately from FastAPI, and what does --reload do in production?
## Week 2, Day 2
- Did: built an /items API with create, list, get one, update and delete, storing items in a Python list. Used Pydantic models for the request body and response, and sent wrong data on purpose to read the 422 errors.
- Confused me: how FastAPI knows a parameter comes from the body and not the URL.
- Want to ask: since the data is lost every time the server restarts, how do real APIs keep it safe, and is PUT or PATCH better for updating an item?
## Week 2, Day 3
- Did: used Python's sqlite3 module to create students and marks tables with a foreign key, filled them with data, wrote 10 SQL queries (filters, counts, averages, joins, LEFT JOIN, HAVING), and practised INSERT, UPDATE and DELETE.
- Confused me: nothing yet
- Want to ask: why does SQLite have foreign keys switched off by default, and when would a real project move to PostgreSQL instead?
## Week 2, Day 4
- Did: built the Notes API with SQLite and five endpoints, split into main.py, db.py, models.py and routers/notes.py. Opened one database connection per request with a dependency, and checked that notes survive a server restart.
- Confused me: how Depends(get_db) and yield work together to open and close the connection
- Want to ask: what happens if two requests write at the same time?
## Week 2, Day 5
- Did: added POST /upload that saves a file with a safe unique name and returns its name and size, added logging for every request with timing and levels, added CORS and proved it with a demo page on another port, and moved settings into .env.
- Confused me: why the browser blocked the response even though the server returned 200, and what the preflight OPTIONS request is for.
- Want to ask: where should uploaded files be stored in a real deployment, and how do I stop someone uploading a dangerous file with a harmless-looking name?
## Week 2, Day 6
- Did: wrote 19 pytest tests with FastAPI's TestClient, using a fixture that gives every test its own temporary database, and wrote a README with run steps for the Notes API. Merged everything with a pull request.
- Confused me: how fixtures, tmp_path and monkeypatch fit together, and why TestClient needs a with block for the startup code to run.
- Want to ask: how much testing is enough for a small API, and should tests run automatically on every push?

## Week 2 summary
- What I can now do: build a REST API with FastAPI, validate input with Pydantic, store data in SQLite so it survives restarts, split code into routers, upload files, log requests, handle CORS, read settings from .env, and test everything with pytest.
- What is still unclear: dependency injection with Depends and yield, middleware order, what happens when two requests write at once

## Week 3, Day 1
- Did: built a static notes page with a form and three sample notes, and a chat-style layout where the message list scrolls and the input stays at the bottom. Styled both with CSS variables, flexbox and a media query, and used DevTools to inspect the box model and test small screens.
- Confused me: how flex: 1 makes the message list fill the space between the header and the input, and why box-sizing: border-box matters.
- Want to ask: when should I use flexbox and when should I use CSS grid, and should I write CSS for phones first?
## Week 3, Day 2
- Did: built a counter and a to-do list in plain JavaScript. The list keeps tasks in an array of objects and redraws the page from that array after every change, with add, tick and remove, plus checks for empty and duplicate tasks.
- Confused me: why the page must be redrawn from the data after every change, and how the arrow functions in filter and find work.
## Week 3, Day 3
- Did: connected a plain HTML and JavaScript page to my Notes API with fetch. It lists notes on load, adds and deletes notes, and shows loading, empty and error messages. Compared a server that is off with a CORS block, and fixed CORS by adding an allowed origin in .env.
- Confused me: why fetch does not throw on a 404 or 422 so I have to check response.ok
- Want to ask: should the page redraw the whole list after every change or update only the changed note
## Week 3, Day 4
- Did: built the notes page again in React with Vite. App holds the data in state, NoteList and AddNote are components that get props, and a useEffect loads the notes from my API with loading and error states. Fixed a CORS error by allowing port 5173 in the API settings.
- Confused me: why state must be replaced with a new array instead of changed in place
- Want to ask: why does React run effects twice in development
## Week 3, Day 5
- Did: installed Docker Desktop, ran hello-world and nginx with port mapping, wrote a Dockerfile and .dockerignore for my Notes API, built the image, ran it with --env-file and called it from my browser and from my frontend pages. Saw that data is lost when a container is removed.
- Confused me: why the app must listen on 0.0.0.0 inside the container.
- Want to ask: how do I keep the database after the container is deleted
## Week 3, Day 6
- Did: wrote a multi-stage Dockerfile for the React app (build with Node, serve with nginx) and a docker-compose.yml that starts the frontend and backend together with a health check and a named volume for the database. Checked that notes survive docker compose down and up, and are removed by down -v.
- Confused me: nothing for now
- Want to ask: how do real projects handle the API address for different environments

## Week 3 summary
- What I can now do: build a static page, add behaviour with JavaScript, call my API with fetch, build a React UI with components, state and effects, package the API and the UI in Docker images, and run everything with one docker compose up with data kept in a volume.
- What is still unclear: useEffect dependencies, how CORS and ports interact in Docker, build-time versus run-time settings


## Week 4, Day 1
- Did: built a command-line chatbot with a system prompt, memory (the message list is resent every turn) and two tools, get_current_time and calculate. Watched the model choose the calculator for 234 * 17, then ran the tool in my own code and sent the result back. Wrote calculate with ast instead of eval so it cannot run arbitrary code.
- Confused me: why the API has no memory of its own
- Want to ask: how does the model decide whether to call a tool, and how many tools can I give it before it starts choosing wrongly?
## Week 4, Day 2
- Did: wrote the agent loop myself without a framework: ask the model, run the tools it requests, send the results back, and repeat until it answers or hits a step limit. Added a fake get_sensor_reading tool and logged every step with the tool, input and result. Tested the step limit, and wrote down five prompts where the agent failed.
- Confused me: nothing yet
- Want to ask: how do real agents decide when they are finished, and how do I stop a model from making up an answer when a tool fails?
## Week 4, Day 3
- Did: extracted text from a public OSHA PDF with pypdf and kept the PDF page number for every chunk. Chunked it with 3 sizes (60, 150 and 300 words, 20 percent overlap), embedded 10 sentences with all-MiniLM-L6-v2, and ranked them by cosine similarity. Ran a comparison of the chunk sizes on 6 questions but did not write up the results.
- Confused me: my curl download saved an HTML page instead of the PDF, so I had to download it in the browser.
- Want to ask: how do I choose the chunk size for a different document?
## Week 4, Day 4
- Did: stored all chunks of the OSHA PDF in a persistent Chroma collection with the page number as metadata, wrote search(question, k=3), and joined retrieval, a prompt with the chunks and the LLM into one pipeline that returns the answer with page sources. The system prompt says to answer only from the context and to say I don't know otherwise.
- Want to ask: should I add a minimum similarity score so the program says I don't know without even calling the LLM, and how do I stop the model citing a page it did not actually use?
## Week 4, Day 5
- Did: wrapped my Chroma search as a search_documents tool next to calculate, get_current_time and get_sensor_reading, and updated the system prompt so the agent searches the document first, cites pages and writes standalone queries for follow-ups. After each turn the history keeps only the questions and final answers, so document excerpts are not re-sent every time. Wrote 10 test questions (document, calculation, both, follow-ups) and ran them.
- Test result: the script passed 5 of 6, 3 skipped and 1 failed.
- Observation: for  How many degrees colder is the server room than the kitchen?
   rate limit, waiting 30 seconds (attempt 1 of 3)...
   FAIL   steps 2   tools: get_sensor_reading   pages: none
   answer: (no answer)
   - tool calculate was not used
- Confused me:why was the follow-up query bad
## Week 4, Day 6
- Did: wrapped the agent in a FastAPI service with POST /upload (checks name, size, %PDF header and text), POST /chat (answer, tools used, pages, per-session history) and GET /health. Made the vector index work for any uploaded PDF, wrote a Dockerfile with CPU-only PyTorch and the embedding model baked in.
- Want to ask: how do real services handle many users at once when the agent loop takes many seconds, and where should chat sessions be stored so they survive a restart?